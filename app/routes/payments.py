"""付款相關路由:建立綠界訂單、S2S 通知、瀏覽器導回、狀態查詢。"""
from __future__ import annotations

import json
import logging
from datetime import datetime

from flask import Blueprint, current_app, redirect, request

from app import db
from app.models import Payment, Registration
from app.services import ecpay
from app.utils.responses import error, success

logger = logging.getLogger(__name__)

bp = Blueprint("payments", __name__)


# ─────────────────────── 建立付款訂單 ───────────────────────

@bp.post("/payments/create")
def create_payment():
    """前端在 registration 建立後呼叫:產出 Payment 紀錄並回傳 ECPay 表單欄位。

    Body: {"registrationId": int, "method": "CREDIT" | "ATM" | "ALL"}
    Returns: {action, params, paymentId, merchantTradeNo}
    """
    payload = request.get_json(silent=True) or {}
    registration_id = payload.get("registrationId")
    method = str(payload.get("method") or "ALL").upper()

    if not registration_id:
        return error("VALIDATION_ERROR", "registrationId 必填", status=422)
    if method not in ("CREDIT", "ATM", "ALL"):
        return error(
            "VALIDATION_ERROR", "method 必須是 CREDIT / ATM / ALL", status=422
        )

    registration = db.session.get(Registration, registration_id)
    if not registration:
        return error("REGISTRATION_NOT_FOUND", "找不到報名單", status=404)
    if registration.status == "paid":
        return error("ALREADY_PAID", "此報名已完成付款", status=409)

    event = registration.event
    if not event or (event.price or 0) <= 0:
        return error("FREE_EVENT", "免費活動無需付款", status=400)

    merchant_trade_no = ecpay.generate_merchant_trade_no(registration.id)

    base = current_app.config["PUBLIC_BASE_URL"]
    frontend_base = current_app.config["PUBLIC_FRONTEND_URL"]

    form = ecpay.build_create_order_form(
        merchant_trade_no=merchant_trade_no,
        amount=event.price,
        item_name=event.title,
        trade_desc="AI 股票課程報名",
        notify_url=f"{base}/api/payments/callback",
        return_url=f"{base}/api/payments/return",
        client_back_url=f"{frontend_base}/payment/result?mtn={merchant_trade_no}",
        choose_payment=method,
    )

    payment = Payment(
        registration_id=registration.id,
        method=method,
        amount=event.price,
        status="pending",
        merchant_trade_no=merchant_trade_no,
    )
    db.session.add(payment)
    db.session.commit()

    return success(
        {
            "action": form["action"],
            "params": form["params"],
            "paymentId": payment.id,
            "merchantTradeNo": merchant_trade_no,
        }
    )


# ─────────────────────── ECPay 回呼處理 ───────────────────────

@bp.post("/payments/callback")
def ecpay_callback():
    """S2S notify:綠界 server 端的付款結果通知。

    必須回 '1|OK' 純文字,否則綠界會持續重試。
    若 CheckMacValue 驗證失敗,回 '0|Invalid',綠界仍會重試但會有 log。
    """
    form = request.form.to_dict()
    if not ecpay.verify_callback(form):
        logger.warning("ECPay callback MAC 驗證失敗: %s", form)
        return ("0|InvalidMac", 400)

    _process_callback(form)
    return "1|OK"


@bp.post("/payments/return")
def ecpay_return():
    """OrderResultURL:信用卡付款完成後,綠界讓使用者瀏覽器自動 POST 過來。

    我們驗 MAC、處理完,再 302 把瀏覽器導到前端 /payment/result。
    """
    form = request.form.to_dict()
    frontend_base = current_app.config["PUBLIC_FRONTEND_URL"]
    mtn = form.get("MerchantTradeNo", "")

    if not ecpay.verify_callback(form):
        logger.warning("ECPay return MAC 驗證失敗: %s", form)
        return redirect(f"{frontend_base}/payment/result?mtn={mtn}&error=invalid_mac")

    _process_callback(form)
    return redirect(f"{frontend_base}/payment/result?mtn={mtn}")


# ─────────────────────── 狀態查詢(前端輪詢) ───────────────────────

@bp.get("/payments/<int:payment_id>/status")
def get_payment_status(payment_id: int):
    """前端輪詢付款狀態。"""
    payment = db.session.get(Payment, payment_id)
    if not payment:
        return error("PAYMENT_NOT_FOUND", "找不到付款紀錄", status=404)
    return success(_serialize_payment(payment))


@bp.get("/payments/by-mtn/<mtn>/status")
def get_status_by_mtn(mtn: str):
    """依 MerchantTradeNo 查狀態:綠界 redirect 回來時前端只拿得到 mtn,用這個入口。"""
    payment = Payment.query.filter_by(merchant_trade_no=mtn).first()
    if not payment:
        return error("PAYMENT_NOT_FOUND", "找不到付款紀錄", status=404)
    return success(_serialize_payment(payment))


# ─────────────────────── 內部 helpers ───────────────────────

def _serialize_payment(payment: Payment) -> dict:
    return {
        "id": payment.id,
        "status": payment.status,
        "method": payment.method,
        "amount": payment.amount,
        "merchantTradeNo": payment.merchant_trade_no,
        "ecpayTradeNo": payment.ecpay_trade_no,
        "paidAt": payment.ecpay_payment_date.isoformat()
        if payment.ecpay_payment_date
        else None,
        "eventTitle": payment.registration.event.title
        if payment.registration and payment.registration.event
        else None,
        "registrationId": payment.registration_id,
    }


def _process_callback(form: dict) -> None:
    """處理已驗證的 callback:更新 Payment + Registration status。"""
    mtn = form.get("MerchantTradeNo")
    rtn_code = form.get("RtnCode", "")
    if not mtn:
        logger.warning("ECPay callback 缺少 MerchantTradeNo")
        return

    payment = Payment.query.filter_by(merchant_trade_no=mtn).first()
    if not payment:
        logger.warning("ECPay callback 找不到對應的 Payment: mtn=%s", mtn)
        return

    payment.raw_callback = json.dumps(form, ensure_ascii=False)
    payment.ecpay_trade_no = form.get("TradeNo") or payment.ecpay_trade_no

    if ecpay.is_paid(rtn_code):
        payment.status = "paid"
        # 解析付款時間(格式 yyyy/MM/dd HH:mm:ss)
        date_str = form.get("PaymentDate", "")
        try:
            payment.ecpay_payment_date = datetime.strptime(
                date_str, "%Y/%m/%d %H:%M:%S"
            )
        except (ValueError, TypeError):
            pass
        # 連動 Registration:已付款
        if payment.registration:
            payment.registration.status = "paid"
    elif ecpay.is_atm_issued(rtn_code):
        payment.status = "atm_issued"
    else:
        payment.status = "failed"

    db.session.commit()
    logger.info(
        "Payment %s updated to %s (mtn=%s rtn=%s)",
        payment.id,
        payment.status,
        mtn,
        rtn_code,
    )

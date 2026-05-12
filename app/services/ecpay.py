"""ECPay AIO 全方位金流 client(實作版本 V5)。

提供:
- generate_merchant_trade_no():     產生唯一訂單編號
- build_create_order_form():        組裝要 POST 給綠界 AIO 的表單欄位
- verify_callback():                驗證綠界 S2S / browser-return 的 CheckMacValue
- is_paid() / is_atm_issued():      語意化 RtnCode 判斷

CheckMacValue 計算規範(SHA256):
    1. 移除 CheckMacValue 欄位自身
    2. 依參數名 ASCII 字母排序(不分大小寫)
    3. 串接 HashKey=...&K=V&...&HashIV=...
    4. 對整串做 .NET HttpUtility.UrlEncode(小寫 percent encoding)
    5. 全部轉小寫
    6. SHA256 後轉大寫

測試環境(stage)綠界提供的公開測試金鑰,所有開發者共用:
    MerchantID = 2000132
    HashKey    = 5294y06JbISpM5x9
    HashIV     = v77hoKGq4kWxNNIS
"""
from __future__ import annotations

import hashlib
import os
import secrets
from datetime import datetime
from typing import Any
from urllib.parse import quote_plus


# ───────────────────────── 設定載入 ─────────────────────────

def _get_config() -> tuple[str, str, str, str]:
    """從環境變數讀取 ECPay 設定;未設定時 fallback 到 stage 測試金鑰。"""
    return (
        os.getenv("ECPAY_MERCHANT_ID", "2000132"),
        os.getenv("ECPAY_HASH_KEY", "5294y06JbISpM5x9"),
        os.getenv("ECPAY_HASH_IV", "v77hoKGq4kWxNNIS"),
        os.getenv(
            "ECPAY_AIO_URL",
            "https://payment-stage.ecpay.com.tw/Cashier/AioCheckOut/V5",
        ),
    )


# ─────────────────── .NET HttpUtility.UrlEncode ───────────────────

# 字母與數字之外,不需 percent-encode 的字元(.NET 風格)
_SAFE_CHARS = "-_.!*()"


def _dotnet_url_encode(value: str) -> str:
    """模擬 .NET 的 HttpUtility.UrlEncode:
    - 字母 / 數字 / -_.!*() 不編碼
    - 空格 → +
    - 其他字元 → %xx(十六進位用小寫)
    """
    encoded = quote_plus(str(value), safe=_SAFE_CHARS)
    return _percent_to_lowercase(encoded)


def _percent_to_lowercase(s: str) -> str:
    """把 %XX 中的兩位十六進位轉為小寫,其他字元維持不動。"""
    result: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == "%" and i + 2 < n:
            result.append("%" + s[i + 1 : i + 3].lower())
            i += 3
        else:
            result.append(s[i])
            i += 1
    return "".join(result)


# ─────────────────────── CheckMacValue ───────────────────────

def _compute_check_mac_value(
    params: dict[str, Any], hash_key: str, hash_iv: str
) -> str:
    """按 ECPay 規範算 CheckMacValue(SHA256,結果大寫)。"""
    filtered = {
        k: v for k, v in params.items() if k != "CheckMacValue" and v is not None
    }
    sorted_items = sorted(filtered.items(), key=lambda kv: kv[0].lower())

    pairs = "&".join(f"{k}={v}" for k, v in sorted_items)
    raw = f"HashKey={hash_key}&{pairs}&HashIV={hash_iv}"

    encoded = _dotnet_url_encode(raw)
    lowered = encoded.lower()
    digest = hashlib.sha256(lowered.encode("utf-8")).hexdigest()
    return digest.upper()


# ───────────────────────── 公開 API ─────────────────────────

def generate_merchant_trade_no(registration_id: int) -> str:
    """產生綠界訂單編號。

    規格:英數字、最多 20 碼、必須唯一。
    本實作格式:R + yymmddHHMMSS + 4 碼亂數 hex = 17 碼。
    用 registration_id 做 fallback 參考,但不直接寫入(避免猜測撞號)。
    """
    timestamp = datetime.now().strftime("%y%m%d%H%M%S")
    rand = secrets.token_hex(2).upper()
    _ = registration_id  # reserved for future
    return f"R{timestamp}{rand}"


def build_create_order_form(
    *,
    merchant_trade_no: str,
    amount: int,
    item_name: str,
    trade_desc: str,
    notify_url: str,
    return_url: str,
    client_back_url: str,
    choose_payment: str = "ALL",
    expire_date: int = 3,
) -> dict[str, Any]:
    """組裝要 POST 給綠界 AIO 的所有欄位。

    Args:
        merchant_trade_no: 由 generate_merchant_trade_no() 產生
        amount: 整數,新台幣
        item_name: 商品名,< 400 字
        trade_desc: 交易描述,< 200 字
        notify_url: S2S server 通知 URL(/api/payments/callback)
        return_url: 信用卡付完瀏覽器 POST 回的 URL(/api/payments/return)
        client_back_url: 使用者點「返回商家」時的瀏覽器 URL(前端頁面)
        choose_payment: CREDIT / ATM / ALL
        expire_date: ATM 過期天數(1-60)

    Returns:
        {"action": <AIO URL>, "params": {...含 CheckMacValue}}
    """
    merchant_id, hash_key, hash_iv, aio_url = _get_config()

    params: dict[str, Any] = {
        "MerchantID": merchant_id,
        "MerchantTradeNo": merchant_trade_no,
        "MerchantTradeDate": datetime.now().strftime("%Y/%m/%d %H:%M:%S"),
        "PaymentType": "aio",
        "TotalAmount": int(amount),
        "TradeDesc": trade_desc[:200],
        "ItemName": item_name[:400],
        "ReturnURL": notify_url,
        "ChoosePayment": choose_payment,
        "EncryptType": 1,  # 1 = SHA256
        "OrderResultURL": return_url,
        "ClientBackURL": client_back_url,
        "ExpireDate": int(expire_date),
    }

    params["CheckMacValue"] = _compute_check_mac_value(params, hash_key, hash_iv)

    return {"action": aio_url, "params": params}


def verify_callback(form_data: dict[str, Any]) -> bool:
    """驗證綠界回呼(無論 S2S 或 browser-return)的 CheckMacValue 是否正確。"""
    _, hash_key, hash_iv, _ = _get_config()

    received = str(form_data.get("CheckMacValue") or "").upper()
    if not received:
        return False
    expected = _compute_check_mac_value(form_data, hash_key, hash_iv)
    return received == expected


def is_paid(rtn_code: Any) -> bool:
    """RtnCode 是否代表「真的已付款」(信用卡成功 / ATM 銀行入帳)。"""
    return str(rtn_code) == "1"


def is_atm_issued(rtn_code: Any) -> bool:
    """RtnCode 是否代表「ATM 取號成功,等待入帳」。"""
    return str(rtn_code) == "2"

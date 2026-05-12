"""一鍵填入假資料,供前端開發測試用。

使用方式:
    cd backend
    python seed.py            # 清空 + 重建 4 events / 6 vendors / 6 faqs
    python seed.py --keep     # 不清空,僅補上不存在的資料
"""
from __future__ import annotations

import sys
from datetime import date

from app import create_app, db
from app.models import Event, Faq, Vendor

# 與前端 imageMap 對齊的 placeholder
EVENT_COVER = "https://placehold.co/800x600/F2EBE6/1F2937?text=Event+Cover"
VENDOR_LOGO = "https://placehold.co/600x400/F2EBE6/1F2937?text=Vendor"


EVENTS = [
    {
        "slug": "ai-stock-fundamentals",
        "title": "AI 選股基礎工作坊",
        "excerpt": "從零開始學習如何用機器學習指標篩選個股,搭配實戰回測流程。",
        "description": "六小時密集課程,涵蓋特徵工程、模型訓練、回測框架三大主題。",
        "date": date(2026, 6, 8),
        "location": "台北・南港展覽館",
        "cover": EVENT_COVER,
        "tag": "workshop",
        "tag_label": "工作坊",
        "capacity": 60,
        "price": 4800,
    },
    {
        "slug": "macro-outlook-2026",
        "title": "2026 下半年宏觀展望論壇",
        "excerpt": "匯聚國內外經濟學者,解析利率、匯率、產業循環的關鍵轉折點。",
        "description": "三位主講人 + 圓桌對談,線上同步轉播。",
        "date": date(2026, 6, 22),
        "location": "線上直播",
        "cover": EVENT_COVER,
        "tag": "seminar",
        "tag_label": "論壇",
        "capacity": 500,
        "price": 1500,
    },
    {
        "slug": "live-portfolio-review",
        "title": "投資組合健檢直播",
        "excerpt": "由分析師現場解構真實投資組合,給出風險分散與再平衡建議。",
        "description": "兩小時直播 + 課後投組診斷報告。",
        "date": date(2026, 7, 5),
        "location": "YouTube 直播",
        "cover": EVENT_COVER,
        "tag": "live",
        "tag_label": "直播",
        "capacity": 1000,
        "price": 0,
    },
    {
        "slug": "options-bootcamp",
        "title": "選擇權實戰訓練營",
        "excerpt": "六週密集訓練,從希臘字母到價差策略,全面建立選擇權交易能力。",
        "description": "每週一次線下 + 一次線上作業批改,共 36 小時。",
        "date": date(2026, 7, 19),
        "location": "台北・內湖",
        "cover": EVENT_COVER,
        "tag": "training",
        "tag_label": "訓練營",
        "capacity": 30,
        "price": 28000,
    },
]


VENDORS = [
    {
        "name": "富邦證券",
        "category": "BROKER",
        "description": "提供低手續費複委託與美股零股交易,新戶開戶享專屬優惠。",
        "logo": VENDOR_LOGO,
        "website": "https://www.fubon.com",
        "sort_order": 10,
    },
    {
        "name": "TradingView",
        "category": "TOOL",
        "description": "全球最大的圖表分析平台,參加會員可享進階版三個月試用。",
        "logo": VENDOR_LOGO,
        "website": "https://www.tradingview.com",
        "sort_order": 20,
    },
    {
        "name": "財經 M 平方",
        "category": "DATA",
        "description": "宏觀經濟資料庫,提供 GDP / CPI / 利率等高品質歷史資料。",
        "logo": VENDOR_LOGO,
        "website": "https://www.macromicro.me",
        "sort_order": 30,
    },
    {
        "name": "Notion",
        "category": "PRODUCTIVITY",
        "description": "會員可下載專屬投資筆記模板,系統化追蹤每筆交易與心得。",
        "logo": VENDOR_LOGO,
        "website": "https://www.notion.so",
        "sort_order": 40,
    },
    {
        "name": "Anthropic",
        "category": "AI",
        "description": "Claude API 合作夥伴,提供模型額度給課程實作專案使用。",
        "logo": VENDOR_LOGO,
        "website": "https://www.anthropic.com",
        "sort_order": 50,
    },
    {
        "name": "元大期貨",
        "category": "BROKER",
        "description": "專業期貨與選擇權券商,提供 API 串接與低延遲下單通道。",
        "logo": VENDOR_LOGO,
        "website": "https://www.yuantafutures.com.tw",
        "sort_order": 60,
    },
]


FAQS = [
    {
        "sort_order": 10,
        "question": "我完全沒有投資經驗,可以參加嗎?",
        "answer": (
            "可以。我們的課程設計分為三個層級(入門 / 進階 / 高階),"
            "工作坊類型適合零基礎學員,訓練營則需具備基本的台股交易經驗。"
            "報名前可先填寫線上能力測驗,系統會推薦合適的課程。"
        ),
    },
    {
        "sort_order": 20,
        "question": "線上課程與實體課程有什麼差別?",
        "answer": (
            "實體課程包含現場小組討論、講師面對面 Q&A、以及課後紙本講義;"
            "線上課程則提供高畫質錄影、社群討論區、以及為期 90 天的回看權限。"
            "兩者教學內容相同,費用因場地與服務不同而異。"
        ),
    },
    {
        "sort_order": 30,
        "question": "本課程是否會推薦特定股票或基金?",
        "answer": (
            "不會。我們的課程聚焦在分析框架與工具使用,所有提及的個股或基金"
            "僅為教學案例,不構成投資建議。學員應根據自身財務狀況做出獨立判斷。"
        ),
    },
    {
        "sort_order": 40,
        "question": "請問有提供發票或公司報帳收據嗎?",
        "answer": (
            "所有報名皆會開立電子發票或紙本三聯式收據,公司戶請於報名表單中"
            "填寫統編。發票於課程結束後 7 個工作天內寄出。"
        ),
    },
    {
        "sort_order": 50,
        "question": "可以中途轉換到其他梯次嗎?",
        "answer": (
            "開課前 14 天內提出可免費轉換一次同價位課程。距離開課不足 14 天"
            "則需依退費規則處理,請參考退費規則區塊。"
        ),
    },
    {
        "sort_order": 60,
        "question": "學員之間有專屬社群嗎?",
        "answer": (
            "有。每期學員會自動加入我們的私密 Discord 伺服器,"
            "內含每週市場觀察、講師 AMA、以及學長姐人脈交流頻道。"
            "終身有效,無需額外付費。"
        ),
    },
]


def seed(keep_existing: bool = False) -> None:
    """執行 seed。"""
    app = create_app()
    with app.app_context():
        if not keep_existing:
            print("→ 清空既有資料(events / faqs / vendors)...")
            # registrations 因 cascade 會自動清掉
            Faq.query.delete()
            Vendor.query.delete()
            Event.query.delete()
            db.session.commit()

        print("→ 建立 events ...")
        for data in EVENTS:
            if keep_existing and Event.query.filter_by(slug=data["slug"]).first():
                continue
            db.session.add(Event(**data))

        print("→ 建立 vendors ...")
        for data in VENDORS:
            if keep_existing and Vendor.query.filter_by(name=data["name"]).first():
                continue
            db.session.add(Vendor(**data))

        print("→ 建立 faqs ...")
        for data in FAQS:
            if keep_existing and Faq.query.filter_by(question=data["question"]).first():
                continue
            db.session.add(Faq(**data))

        db.session.commit()

        # 統計
        print()
        print(f"  events : {Event.query.count()}")
        print(f"  vendors: {Vendor.query.count()}")
        print(f"  faqs   : {Faq.query.count()}")
        print()
        print("✓ Seed 完成")


if __name__ == "__main__":
    seed(keep_existing="--keep" in sys.argv)

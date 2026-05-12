"""Gunicorn 設定：Render 部署用。

Render 會自動把 $PORT 傳進來；本機若直接跑 gunicorn 預設 5000。
worker 數參考 Render Free / Starter 的 0.5 CPU：2 個 worker 已足夠，
要更多請升級方案再調。
"""
import multiprocessing
import os

bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"
workers = int(os.getenv("WEB_CONCURRENCY", "2"))
threads = int(os.getenv("PYTHON_MAX_THREADS", "4"))
worker_class = "gthread"
timeout = 60
graceful_timeout = 30
keepalive = 5
accesslog = "-"
errorlog = "-"
loglevel = os.getenv("LOG_LEVEL", "info")

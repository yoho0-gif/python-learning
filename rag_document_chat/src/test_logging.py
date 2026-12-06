
from logging_config import logger

logger.debug("這是 DEBUG 訊息")
logger.info("RAG 系統啟動成功")
logger.warning("這是 WARNING 訊息")
logger.error("這是 ERROR 訊息")

try:
    result = 10 / 0
except Exception:
    logger.exception("發生除法錯誤")

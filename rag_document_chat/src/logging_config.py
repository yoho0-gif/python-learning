
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


# 專案根目錄
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Log 儲存資料夾
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Log 檔案
LOG_FILE = LOG_DIR / "app.log"


def setup_logger():
    """設定整個 RAG 專案的 Logging 系統。"""

    logger = logging.getLogger("rag_app")

    # 避免重複設定 Handler
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    # Log 格式
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # 終端機輸出
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # 檔案輸出：單檔最多 5 MB，保留 5 個備份
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


logger = setup_logger()

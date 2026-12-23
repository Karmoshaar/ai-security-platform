import logging
from logging.handlers import RotatingFileHandler

from ..core.settings import settings


def _get_file_handler() -> RotatingFileHandler:
    settings.log_file.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(settings.log_file, maxBytes=5_000_000, backupCount=3, encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    )
    return handler


prediction_logger = logging.getLogger("prediction_logger")
prediction_logger.setLevel(logging.INFO)
if not prediction_logger.handlers:
    prediction_logger.addHandler(_get_file_handler())

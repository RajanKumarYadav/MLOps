import logging
from datetime import datetime

from .utils import ROOT

directory = ROOT / "logs"
directory.mkdir(exist_ok=True)
LOG_FILE_PATH = directory / datetime.now().strftime("%Y%m%d-%H%M%S-%f.log")

# Keep the lab's messages separate from Flask and Gunicorn handlers.
logger = logging.getLogger("diabetes")
logger.setLevel(logging.INFO)
handler = logging.FileHandler(LOG_FILE_PATH, encoding="utf-8")
handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logger.addHandler(handler)

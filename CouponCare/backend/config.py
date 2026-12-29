import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = Path(os.getenv("COUPONCARE_DB", BASE_DIR / "database" / "couponcare.db"))
SECRET_KEY = os.getenv("COUPONCARE_SECRET_KEY")
DEBUG = os.getenv("COUPONCARE_DEBUG", "0") == "1"


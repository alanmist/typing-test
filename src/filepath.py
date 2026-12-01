"""only to create file path"""

from pathlib import Path
import os

SRC_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = SRC_DIR.parent
BOOK_PATH = SRC_DIR / "pg1661.txt"

APP_NAME = "typing_test"
xdg_data_home = os.environ.get("XDG_DATA_HOME")
if xdg_data_home:
    DATA_PATH = Path(xdg_data_home) / APP_NAME
else:
    DATA_PATH = Path.home() / ".local" / "share" / APP_NAME


# if directory is not there
DATA_PATH.mkdir(parents=True, exist_ok=True)


DB_PATH = DATA_PATH / "database.db"

LOG_PATH = DATA_PATH / "typing_test.log"

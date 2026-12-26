import os

VERSION = "1.2.1"
DEFAULT_EDITION = os.environ.get("SWITCH_UI_EDITION", "tr").strip().lower()
if DEFAULT_EDITION not in ("tr", "en"):
    DEFAULT_EDITION = "tr"

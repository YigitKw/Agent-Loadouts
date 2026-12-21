import os

VERSION = "1.0.0"
DEFAULT_EDITION = os.environ.get("SWITCH_UI_EDITION", "tr").strip().lower()
if DEFAULT_EDITION not in ("tr", "en"):
    DEFAULT_EDITION = "tr"



from .deps import Path, datetime, logging

# ─── LOGGING ──────────────────────────────────────────────────────────────────
LOG_DIR  = Path.home() / ".otorx" / "logs"
try:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    _log_target = {"filename": str(LOG_DIR / f"otorx_{datetime.date.today()}.log")}
except OSError:
    _log_target = {"handlers": [logging.NullHandler()]}
LOG_FILE = LOG_DIR / f"otorx_{datetime.date.today()}.log"
logging.basicConfig(
    **_log_target,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("OTor")

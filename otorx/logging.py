

from .deps import Path, datetime, logging

# ─── LOGGING ──────────────────────────────────────────────────────────────────
LOG_DIR  = Path.home() / ".otorx" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / f"otorx_{datetime.date.today()}.log"
logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("OTor")

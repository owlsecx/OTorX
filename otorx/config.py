

from .deps import Any, Dict, Path, json

# ─── CONFIG & CONSTANTS ────────────────────────────────────────────────────────
TOOL_NAME        = "OTor"
VERSION          = "v2.0.0"
CHECK_TOR_URLS   = [
    "https://check.torproject.org/api/ip",
    "https://api.ipify.org?format=json",
]
IPINFO_URL       = "https://ipinfo.io/json"
IP_API_URL       = "http://ip-api.com/json"
IPLEAK_URL       = "https://ipleak.net/json/"
DNS_LEAK_SERVERS = [
    "dnsleaktest.com", "bash.ws", "ipleak.net"
]
TOR_PROJECT_DNS  = "https://dns.torproject.org"
CONFIG_FILE      = Path.home() / ".otorx" / "config.json"
try:
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
except OSError:
    pass

DEFAULT_SETTINGS: Dict[str, Any] = {
    "host":           "127.0.0.1",
    "port":           9050,
    "control_port":   9051,
    "control_pass":   "",
    "browser":        "firefox",
    "auto_start_tor": False,
    "timeout":        15,
    "new_circuit_on_open": False,
    "theme":          "cyan",
    "save_sessions":  False,
    "dns_over_tor":   True,
    "exit_country":   "",
    "stream_isolation": True,
}

def load_config() -> Dict[str, Any]:
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r") as f:
                stored = json.load(f)
                merged = DEFAULT_SETTINGS.copy()
                merged.update(stored)
                return merged
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()

def save_config(cfg: Dict[str, Any]) -> bool:
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(cfg, f, indent=2)
        return True
    except Exception:
        return False

_settings = load_config()

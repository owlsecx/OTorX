

from .deps import Dict, Optional, ipaddress, requests, socket, struct
from .config import IPINFO_URL, IPLEAK_URL, IP_API_URL, _settings
from .tor_core import get_proxies

# ─── GEO / IP INTEL ──────────────────────────────────────────────────────────
def get_exit_node_info() -> Dict:
    geo = {}
    for url in [IPINFO_URL, IP_API_URL, IPLEAK_URL]:
        try:
            r = requests.get(
                url,
                proxies=get_proxies(),
                timeout=_settings.get("timeout", 15),
                headers={"User-Agent": "Mozilla/5.0"}
            )
            if r.ok:
                d = r.json()
                geo = {
                    "ip":       d.get("ip") or d.get("query"),
                    "country":  d.get("country") or d.get("country_name"),
                    "region":   d.get("region") or d.get("regionName"),
                    "city":     d.get("city"),
                    "org":      d.get("org") or d.get("isp") or d.get("as"),
                    "hostname": d.get("hostname") or d.get("reverse_dns") or "—",
                    "timezone": d.get("timezone"),
                    "loc":      d.get("loc"),
                    "asn":      d.get("asn") or d.get("as"),
                }
                if geo["ip"]:
                    break
        except Exception:
            continue
    return geo

def get_real_ip() -> str:
    for url in ["https://ipinfo.io/json", "https://api.ipify.org?format=json",
                "https://api4.my-ip.io/ip.json"]:
        try:
            r = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0"})
            if r.ok:
                d = r.json()
                ip = d.get("ip") or d.get("query")
                if ip:
                    return ip
        except Exception:
            continue
    return "unknown"

def ip_to_int(ip: str) -> Optional[int]:
    try:
        return struct.unpack("!I", socket.inet_aton(ip))[0]
    except Exception:
        return None

def is_private_ip(ip: str) -> bool:
    try:
        return ipaddress.ip_address(ip).is_private
    except Exception:
        return False

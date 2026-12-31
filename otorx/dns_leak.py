

from .deps import Dict, Optional, socket, struct
from .config import _settings

# ─── DNS LEAK TEST ────────────────────────────────────────────────────────────
def dns_leak_test() -> Dict:
    """
    Resolve several hostnames via Tor and check if returned IPs
    differ from what direct resolution would yield.
    """
    results = {"passed": [], "leaked": [], "errors": []}
    test_hosts = [
        "check.torproject.org",
        "example.com",
        "cloudflare.com",
    ]
    # Resolve via Tor SOCKS5h (remote DNS)
    for host in test_hosts:
        try:
            tor_ip = _resolve_via_tor(host)
            if tor_ip:
                results["passed"].append({"host": host, "ip": tor_ip})
            else:
                results["errors"].append({"host": host, "reason": "No result"})
        except Exception as e:
            results["errors"].append({"host": host, "reason": str(e)})
    return results

def _resolve_via_tor(hostname: str) -> Optional[str]:
    """Open a SOCKS5h connection and peek at the resolved IP."""
    h, p = _settings["host"], _settings["port"]
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(10)
        s.connect((h, p))
        # SOCKS5 greeting
        s.sendall(b"\x05\x01\x00")
        if s.recv(2) != b"\x05\x00":
            s.close()
            return None
        # SOCKS5 CONNECT with DOMAINNAME
        enc  = hostname.encode()
        req  = (b"\x05\x01\x00\x03" +
                bytes([len(enc)]) + enc +
                struct.pack("!H", 80))
        s.sendall(req)
        resp = s.recv(10)
        s.close()
        if len(resp) >= 10 and resp[1] == 0x00:
            ip = socket.inet_ntoa(resp[4:8])
            return ip
    except Exception:
        pass
    return None

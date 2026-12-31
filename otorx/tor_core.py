

from .deps import Controller, Dict, HAS_STEM, List, Optional, Signal, Tuple, requests, socket, subprocess, time
from .config import CHECK_TOR_URLS, _settings

# ─── TOR CORE ────────────────────────────────────────────────────────────────
def get_proxies() -> Dict[str, str]:
    base = f"socks5h://{_settings['host']}:{_settings['port']}"
    return {"http": base, "https": base}

def check_tor_port() -> bool:
    try:
        s = socket.create_connection(
            (_settings["host"], _settings["port"]),
            timeout=_settings.get("timeout", 15)
        )
        s.close()
        return True
    except Exception:
        return False

def check_control_port() -> bool:
    if not HAS_STEM:
        return False
    try:
        with Controller.from_port(
            address=_settings["host"],
            port=_settings["control_port"]
        ) as ctrl:
            pw = _settings.get("control_pass", "")
            ctrl.authenticate(password=pw)
            return True
    except Exception:
        return False

def check_tor_service() -> Tuple[bool, str]:
    """Returns (is_running, method)."""
    try:
        out = subprocess.run(
            ["systemctl", "is-active", "tor"],
            capture_output=True, text=True, timeout=5
        ).stdout.strip()
        if out == "active":
            return True, "systemd"
    except Exception:
        pass
    try:
        out = subprocess.run(
            ["pgrep", "-x", "tor"],
            capture_output=True, text=True, timeout=5
        ).stdout.strip()
        if out:
            return True, "process"
    except Exception:
        pass
    return False, "none"

def tor_is_active() -> Tuple[bool, Optional[str]]:
    for url in CHECK_TOR_URLS:
        try:
            r = requests.get(
                url,
                proxies=get_proxies(),
                timeout=_settings.get("timeout", 15),
                headers={"User-Agent": "Mozilla/5.0"}
            )
            if r.ok:
                d = r.json()
                is_tor = d.get("IsTor", None)
                ip     = d.get("IP") or d.get("ip")
                if is_tor is not None:
                    return bool(is_tor), ip
                if ip:
                    # ipify doesn't tell us if Tor, but gives IP
                    return None, ip
        except Exception:
            continue
    return False, None

def tor_start() -> bool:
    """Attempt to start Tor via systemctl."""
    try:
        r = subprocess.run(
            ["sudo", "systemctl", "start", "tor"],
            capture_output=True, text=True, timeout=20
        )
        time.sleep(2)
        return check_tor_port()
    except Exception:
        return False

def tor_stop() -> bool:
    try:
        r = subprocess.run(
            ["sudo", "systemctl", "stop", "tor"],
            capture_output=True, text=True, timeout=15
        )
        return r.returncode == 0
    except Exception:
        return False

def tor_restart() -> bool:
    try:
        r = subprocess.run(
            ["sudo", "systemctl", "restart", "tor"],
            capture_output=True, text=True, timeout=25
        )
        time.sleep(3)
        return check_tor_port()
    except Exception:
        return False

def new_tor_identity() -> Tuple[bool, str]:
    """Send NEWNYM signal to get a new Tor identity."""
    if not HAS_STEM:
        return False, "stem library not installed"
    try:
        with Controller.from_port(
            address=_settings["host"],
            port=_settings["control_port"]
        ) as ctrl:
            pw = _settings.get("control_pass", "")
            ctrl.authenticate(password=pw)
            ctrl.signal(Signal.NEWNYM)
            time.sleep(ctrl.get_newnym_wait())
            return True, "New identity acquired"
    except Exception as e:
        return False, str(e)

def get_tor_circuit_info() -> List[Dict]:
    """Return list of circuit details via stem."""
    circuits = []
    if not HAS_STEM:
        return circuits
    try:
        with Controller.from_port(
            address=_settings["host"],
            port=_settings["control_port"]
        ) as ctrl:
            pw = _settings.get("control_pass", "")
            ctrl.authenticate(password=pw)
            for circ in ctrl.get_circuits():
                if circ.status.name == "BUILT":
                    path = []
                    for fp, nickname in circ.path:
                        try:
                            desc = ctrl.get_network_status(fp)
                            path.append({
                                "fp":       fp[:8] + "...",
                                "nickname": nickname,
                                "ip":       desc.address if desc else "?",
                                "country":  getattr(desc, "location", "?"),
                            })
                        except Exception:
                            path.append({"fp": fp[:8] + "...", "nickname": nickname})
                    circuits.append({
                        "id":      circ.id,
                        "purpose": circ.purpose.name if circ.purpose else "?",
                        "path":    path,
                    })
    except Exception:
        pass
    return circuits

def get_tor_version() -> str:
    try:
        r = subprocess.run(
            ["tor", "--version"],
            capture_output=True, text=True, timeout=5
        )
        lines = r.stdout.strip().splitlines()
        if lines:
            return lines[0].replace("Tor version ", "").rstrip(".")
    except Exception:
        pass
    return "unknown"

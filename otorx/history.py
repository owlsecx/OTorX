

from .htmlkit import html_page, html_table
from .deps import Any, Controller, Dict, HAS_STEM, List, Path, Signal, Tuple, datetime, json, re, requests
from .config import TOOL_NAME, VERSION, _settings, save_config
from .dns_leak import dns_leak_test
from .geo import get_exit_node_info, get_real_ip
from .tor_core import check_tor_port, get_proxies, tor_is_active

# ─── SESSION HISTORY ─────────────────────────────────────────────────────────
SESSION_FILE = Path.home() / ".otorx" / "sessions.json"
REPORT_DIR   = Path.home() / ".otorx" / "reports"
try:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
except OSError:
    pass

def load_sessions() -> List[Dict]:
    if SESSION_FILE.exists():
        try:
            with open(SESSION_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_session(url: str, exit_ip: str, country: str):
    if not _settings.get("save_sessions"):
        return
    sessions = load_sessions()
    sessions.insert(0, {
        "url":     url,
        "exit_ip": exit_ip,
        "country": country,
        "time":    datetime.datetime.now().isoformat(),
    })
    sessions = sessions[:100]
    try:
        with open(SESSION_FILE, "w") as f:
            json.dump(sessions, f, indent=2)
    except Exception:
        pass


def get_bootstrap_status() -> Dict[str, Any]:
    """Return Tor bootstrap progress via stem (or empty)."""
    info = {"progress": None, "tag": None, "summary": None}
    if not HAS_STEM:
        return info
    try:
        with Controller.from_port(
            address=_settings["host"],
            port=_settings["control_port"]
        ) as ctrl:
            pw = _settings.get("control_pass", "")
            ctrl.authenticate(password=pw)
            raw = ctrl.get_info("status/bootstrap-phase")
            # e.g. NOTICE BOOTSTRAP PROGRESS=100 TAG=done SUMMARY="Done"
            m = re.search(r"PROGRESS=(\d+)", raw or "")
            t = re.search(r"TAG=(\S+)", raw or "")
            s = re.search(r'SUMMARY="([^"]*)"', raw or "")
            info["progress"] = int(m.group(1)) if m else None
            info["tag"] = t.group(1) if t else None
            info["summary"] = s.group(1) if s else raw
    except Exception as e:
        info["summary"] = str(e)
    return info


def get_bandwidth_stats() -> Dict[str, Any]:
    stats = {"read": None, "written": None}
    if not HAS_STEM:
        return stats
    try:
        with Controller.from_port(
            address=_settings["host"],
            port=_settings["control_port"]
        ) as ctrl:
            pw = _settings.get("control_pass", "")
            ctrl.authenticate(password=pw)
            stats["read"] = ctrl.get_info("traffic/read")
            stats["written"] = ctrl.get_info("traffic/written")
    except Exception:
        pass
    return stats


def set_exit_country(country: str) -> Tuple[bool, str]:
    """Set ExitNodes / StrictNodes via stem. Empty country clears preference."""
    if not HAS_STEM:
        return False, "stem library not installed"
    country = (country or "").strip().lower()
    try:
        with Controller.from_port(
            address=_settings["host"],
            port=_settings["control_port"]
        ) as ctrl:
            pw = _settings.get("control_pass", "")
            ctrl.authenticate(password=pw)
            if country:
                if not re.fullmatch(r"[a-z]{2}", country):
                    return False, "Country must be a 2-letter ISO code (e.g. de, nl, us)"
                ctrl.set_conf("ExitNodes", "{" + country + "}")
                ctrl.set_conf("StrictNodes", "1")
                _settings["exit_country"] = country
            else:
                ctrl.reset_conf("ExitNodes")
                ctrl.reset_conf("StrictNodes")
                _settings["exit_country"] = ""
            save_config(_settings)
            ctrl.signal(Signal.NEWNYM)
            return True, f"Exit country set to {country or '(any)'}; new identity requested"
    except Exception as e:
        return False, str(e)


def fetch_via_tor(url: str, max_bytes: int = 4096) -> Dict[str, Any]:
    """Fetch a URL through Tor SOCKS5h — for local connectivity testing."""
    result = {"ok": False, "status": None, "bytes": 0, "snippet": "", "error": None,
              "final_url": url}
    try:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        r = requests.get(
            url,
            proxies=get_proxies(),
            timeout=_settings.get("timeout", 15),
            headers={"User-Agent": "OTor/1.0 (+owlsec.org)"},
            stream=True,
            allow_redirects=True,
        )
        data = r.raw.read(max_bytes)
        result["ok"] = r.ok
        result["status"] = r.status_code
        result["bytes"] = len(data)
        result["snippet"] = data[:500].decode("utf-8", errors="replace")
        result["final_url"] = r.url
    except Exception as e:
        result["error"] = str(e)
    return result


def build_privacy_report() -> Dict[str, Any]:
    port_ok = check_tor_port()
    is_tor, exit_ip = (None, None)
    geo = {}
    real_ip = "unknown"
    dns = {"passed": [], "errors": []}
    bootstrap = {}
    bw = {}
    if port_ok:
        is_tor, exit_ip = tor_is_active()
        geo = get_exit_node_info()
        real_ip = get_real_ip()
        dns = dns_leak_test()
        bootstrap = get_bootstrap_status()
        bw = get_bandwidth_stats()
    return {
        "tool": TOOL_NAME,
        "version": VERSION,
        "generated": datetime.datetime.now().isoformat(),
        "tor_port_open": port_ok,
        "is_tor": is_tor,
        "exit_ip": exit_ip or geo.get("ip"),
        "real_ip": real_ip,
        "ip_isolated": bool(exit_ip and real_ip not in ("unknown", None) and exit_ip != real_ip),
        "geo": geo,
        "dns_passed": len(dns.get("passed", [])),
        "dns_errors": len(dns.get("errors", [])),
        "bootstrap": bootstrap,
        "bandwidth": bw,
        "exit_country_pref": _settings.get("exit_country") or None,
        "settings": {
            "host": _settings["host"],
            "port": _settings["port"],
            "control_port": _settings["control_port"],
            "dns_over_tor": _settings.get("dns_over_tor"),
            "stream_isolation": _settings.get("stream_isolation"),
        },
    }


def write_privacy_report(report: Dict[str, Any]) -> List[Path]:
    """Save the report as JSON and as an HTML page."""
    base = REPORT_DIR / f"otor_privacy_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    text = lambda v: "—" if v in (None, "") else "yes" if v is True else "no" if v is False else v
    body = "<h2>Result</h2>\n" + html_table(("Check", "Value"), [
        ("Tor port open", text(report["tor_port_open"])),
        ("Traffic leaves through Tor", text(report["is_tor"])),
        ("Exit IP", text(report["exit_ip"])), ("Real IP", text(report["real_ip"])),
        ("Real IP hidden", text(report["ip_isolated"])),
        ("DNS checks passed", report["dns_passed"]), ("DNS errors", report["dns_errors"]),
        ("Preferred exit country", text(report["exit_country_pref"]))])
    for title, part in (("Exit node", report["geo"]), ("Bootstrap", report["bootstrap"]),
                        ("Bandwidth", report["bandwidth"]), ("Settings", report["settings"])):
        if part:
            body += f"<h2>{title}</h2>\n" + html_table(
                ("Name", "Value"), [(k.replace("_", " "), text(v)) for k, v in part.items()])
    page = html_page(TOOL_NAME, VERSION, "khaled.s.haddad · owlsec.org", "Privacy Report",
                     [("Generated", report["generated"][:19].replace("T", " "))], body)
    files = [base.with_suffix(".json"), base.with_suffix(".html")]
    files[0].write_text(json.dumps(report, indent=2), encoding="utf-8")
    files[1].write_text(page, encoding="utf-8")
    return files

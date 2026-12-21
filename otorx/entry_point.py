

from .deps import HAS_STEM, argparse, datetime, json, signal, sys
from .config import TOOL_NAME, VERSION, _settings
from .history import REPORT_DIR, build_privacy_report, get_bootstrap_status
from .menu import main_menu
from .tor_core import check_tor_port, tor_is_active
from .ui import C, color

# ─── ENTRY POINT ─────────────────────────────────────────────────────────────
def _goodbye(*_):
    print(color("\n\n  [✔] Stay private — owlsec.org 🦉\n", C.YELLOW + C.BOLD))
    sys.exit(0)

def _cli_status() -> int:
    print(f"{TOOL_NAME} {VERSION}")
    port_ok = check_tor_port()
    print(f"SOCKS {_settings['host']}:{_settings['port']}  →  {'OPEN' if port_ok else 'CLOSED'}")
    print(f"stem  →  {'available' if HAS_STEM else 'missing'}")
    if port_ok:
        is_tor, ip = tor_is_active()
        print(f"IsTor →  {is_tor}   exit_ip={ip}")
        bs = get_bootstrap_status()
        if bs.get("progress") is not None:
            print(f"Bootstrap → {bs['progress']}% ({bs.get('tag')})")
    return 0 if port_ok else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME,
        description="Professional Tor Privacy Suite — routing, "
                    "anonymity checks, and circuit control.")
    parser.add_argument("--version", action="version",
                        version=f"{TOOL_NAME} {VERSION}")
    parser.add_argument("--status", action="store_true",
                        help="Print Tor status and exit (non-interactive)")
    parser.add_argument("--report", action="store_true",
                        help="Write a privacy JSON report under ~/.otorx/reports and exit")
    args = parser.parse_args(argv)
    if args.status:
        raise SystemExit(_cli_status())
    if args.report:
        report = build_privacy_report()
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out = REPORT_DIR / f"otor_privacy_{ts}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"Report → {out}")
        raise SystemExit(0)
    signal.signal(signal.SIGINT,  _goodbye)
    signal.signal(signal.SIGTERM, _goodbye)
    try:
        main_menu()
    except KeyboardInterrupt:
        _goodbye()

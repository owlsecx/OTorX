

from .deps import HAS_STEM, sys
from .banner import banner
from .config import _settings
from .modules import module_bootstrap_watch, module_check_tor, module_dns_leak, module_exit_country, module_exit_node_info, module_fetch_via_tor, module_new_identity, module_open_url, module_privacy_report, module_session_history, module_settings, module_system_info, module_tor_control, show_help
from .terminal import clear, err, hline, pause
from .tor_core import check_control_port, check_tor_port
from .ui import C, color

# ─── MAIN MENU ───────────────────────────────────────────────────────────────
def main_menu():
    while True:
        clear()
        banner()

        port_ok      = check_tor_port()
        stem_ok      = HAS_STEM and check_control_port()
        tor_status   = (color("● ACTIVE", C.GREEN + C.BOLD)
                        if port_ok else color("● OFFLINE", C.RED + C.BOLD))
        ctrl_status  = (color("ctrl ✔", C.GREEN + C.DIM)
                        if stem_ok else color("ctrl —", C.DIM))

        print(f"  {color('Tor Status:', C.DIM + C.WHITE)} {tor_status}  "
              f"{color(_settings['host']+':'+str(_settings['port']), C.DIM)}  "
              f"{ctrl_status}")
        print()

        items = [
            ("1", "Open URL via Tor    ",  "Launch Firefox through Tor",          C.GREEN),
            ("2", "Check Tor Status    ",  "Full circuit & IP verification",       C.CYAN),
            ("3", "Exit Node Info      ",  "Geo-location & circuit path",          C.CYAN),
            ("4", "New Tor Identity    ",  "Rotate exit node  [stem]",             C.MAGENTA),
            ("5", "Tor Service Control ",  "Start / Stop / Restart Tor",          C.YELLOW),
            ("6", "DNS Leak Test       ",  "Verify DNS routing through Tor",      C.BLUE),
            ("7", "Bootstrap / Bandwidth", "Bootstrap progress & traffic stats",  C.BLUE),
            ("8", "Exit Country Pref   ",  "Prefer exits in a country [stem]",    C.MAGENTA),
            ("9", "Fetch via Tor       ",  "HTTP(S) GET through SOCKS5h",         C.GREEN),
            ("A", "Privacy Report      ",  "Export JSON privacy verification",    C.CYAN),
            ("B", "Session History     ",  "View past Tor sessions",               C.WHITE),
            ("C", "System Info         ",  "OS, network, Tor version info",        C.WHITE),
            ("D", "Settings            ",  "Configure all options",                C.WHITE),
        ]

        for num, name, desc, clr in items:
            print("  " + color(f"[{num}]", clr + C.BOLD) + "  " +
                  color(name, C.WHITE) + color("─ " + desc, C.DIM))
        print()
        print(color("  [H]", C.YELLOW + C.BOLD) +
              color("  Help               ", C.WHITE) + color("─ Usage & documentation", C.DIM))
        print(color("  [0]", C.RED + C.BOLD) + color("  Exit", C.WHITE))
        print()
        print(hline())

        try:
            choice = input(color("\n  [»] Select: ", C.YELLOW)).strip().upper()
        except EOFError:
            choice = "0"

        dispatch = {
            "1": lambda: (clear(), banner(), module_open_url(),        pause()),
            "2": lambda: (clear(), banner(), module_check_tor(),       pause()),
            "3": lambda: (clear(), banner(), module_exit_node_info(),  pause()),
            "4": lambda: (clear(), banner(), module_new_identity(),    pause()),
            "5": lambda: (clear(), banner(), module_tor_control()),
            "6": lambda: (clear(), banner(), module_dns_leak(),        pause()),
            "7": lambda: (clear(), banner(), module_bootstrap_watch(), pause()),
            "8": lambda: (clear(), banner(), module_exit_country(),    pause()),
            "9": lambda: (clear(), banner(), module_fetch_via_tor(),   pause()),
            "A": lambda: (clear(), banner(), module_privacy_report(),  pause()),
            "B": lambda: (clear(), banner(), module_session_history(), pause()),
            "C": lambda: (clear(), banner(), module_system_info(),     pause()),
            "D": lambda: (clear(), banner(), module_settings()),
            "H": lambda: (show_help(), pause()),
        }

        if choice == "0":
            print(color("\n  [✔] Stay private — owlsec.org  🦉\n", C.GREEN + C.BOLD))
            sys.exit(0)
        elif choice in dispatch:
            try:
                dispatch[choice]()
            except KeyboardInterrupt:
                pass
        else:
            err("Invalid option. Type H for help.")
            pause()

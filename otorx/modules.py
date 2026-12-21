

from .deps import HAS_STEM, datetime, json, platform, socket, subprocess, sys, threading, time
from .banner import banner
from .config import _settings, save_config
from .dns_leak import dns_leak_test
from .firefox_profile import cleanup_profile, create_profile, find_browser
from .geo import get_exit_node_info, get_real_ip
from .history import REPORT_DIR, SESSION_FILE, build_privacy_report, fetch_via_tor, get_bandwidth_stats, get_bootstrap_status, load_sessions, save_session, set_exit_country
from .logging import LOG_FILE, log
from .terminal import clear, endsection, err, get_term_width, nfo, ok, print_header, progress_bar, row, section, spinner_run, warn
from .tor_core import check_control_port, check_tor_port, check_tor_service, get_tor_circuit_info, get_tor_version, new_tor_identity, tor_is_active, tor_restart, tor_start, tor_stop
from .ui import C, color
from .webrtc_leak import webrtc_leak_check_note

# ─────────────────────────────────────────────────────────────────────────────
#  MODULES
# ─────────────────────────────────────────────────────────────────────────────

def module_open_url():
    print_header("Open URL via Tor", "Launch Firefox routed through Tor anonymously")

    # ── Tor check ────────────────────────────────────────────────────────────
    section("Tor Verification")
    if not check_tor_port():
        err(f"Cannot reach Tor on {_settings['host']}:{_settings['port']}")
        warn("Run:  sudo systemctl start tor")
        if _settings.get("auto_start_tor"):
            nfo("auto_start_tor is enabled — attempting to start Tor...")
            started = spinner_run("Starting Tor...", tor_start)
            if started:
                ok("Tor started successfully")
            else:
                err("Failed to auto-start Tor")
                return
        else:
            return

    svc_running, svc_method = spinner_run("Checking service...", check_tor_service)
    if svc_running:
        ok(f"Tor service active  ({svc_method})")
    else:
        warn("Tor process found but not via systemd")

    is_tor, exit_ip = spinner_run("Verifying Tor circuit...", tor_is_active)

    if is_tor is True:
        ok(f"Tor ACTIVE — Exit IP: {color(exit_ip or '?', C.CYAN)}")
    elif is_tor is None:
        warn(f"Circuit reachable — IP: {color(exit_ip or '?', C.CYAN)} (Tor status ambiguous)")
    else:
        err("Tor circuit check failed — traffic may not be going through Tor")
        try:
            ans = input(color("\n  [»] ", C.YELLOW) +
                        color("Continue anyway? [y/N]: ", C.WHITE)).strip().lower()
        except EOFError:
            print()
            ans = ""
        if ans != "y":
            return

    if _settings.get("new_circuit_on_open"):
        ok_flag, msg = spinner_run("Requesting new identity...", new_tor_identity)
        ok(msg) if ok_flag else warn(f"Identity: {msg}")
        is_tor, exit_ip = spinner_run("Re-verifying circuit...", tor_is_active)

    # ── URL input ─────────────────────────────────────────────────────────────
    section("Target URL")
    try:
        url = input(color("  [»] ", C.YELLOW) +
                    color("Enter URL (or .onion): ", C.WHITE)).strip()
    except EOFError:
        print()
        url = ""
    if not url:
        err("No URL entered.")
        return
    if not url.startswith(("http://", "https://")):
        if url.endswith(".onion"):
            url = "http://" + url
        else:
            url = "https://" + url
        nfo(f"Auto-prefixed → {url}")

    is_onion = ".onion" in url
    if is_onion:
        nfo("Detected .onion address — hidden service connection")

    # ── Browser check ─────────────────────────────────────────────────────────
    browser_path = find_browser()
    if not browser_path:
        err(f"Browser not found: {_settings['browser']}")
        err("Install: sudo apt install firefox-esr")
        return
    ok(f"Browser: {browser_path}")

    # ── Profile creation ──────────────────────────────────────────────────────
    try:
        profile_dir = create_profile()
    except RuntimeError as e:
        err(str(e))
        return
    ok(f"Temp profile: {profile_dir}")

    # ── Geo info ──────────────────────────────────────────────────────────────
    geo     = {}
    exit_ip = exit_ip or ""
    if is_tor or is_tor is None:
        geo = spinner_run("Fetching exit node geo...", get_exit_node_info)

    section("Session Summary")
    row("URL",           url)
    row("Tor Proxy",     f"{_settings['host']}:{_settings['port']}")
    row("Exit IP",       geo.get("ip") or exit_ip or "unknown", val_color=C.CYAN)
    row("Country",       geo.get("country") or "—")
    row("City",          geo.get("city") or "—")
    row("ISP/Org",       geo.get("org") or "—")
    row("DNS via Tor",   "✔  Enabled")
    row("WebRTC",        "✔  Disabled")
    row("Fingerprint",   "✔  Resistant")
    row("Cache/History", "✔  Disabled")
    row("Onion Address", "Yes" if is_onion else "No")

    # ── Launch ────────────────────────────────────────────────────────────────
    section("Launching Browser")
    try:
        proc = subprocess.Popen(
            [browser_path, "--no-remote", "--profile",
             profile_dir, "--private-window", url],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        ok(f"Firefox launched — PID {color(str(proc.pid), C.CYAN)}")
        ok("All traffic routed through Tor SOCKS5h")
        nfo("Temp profile will be auto-deleted on Firefox exit")

        save_session(url, geo.get("ip") or exit_ip, geo.get("country") or "?")

        def _wait_and_clean():
            proc.wait()
            cleanup_profile(profile_dir)
            log.info(f"Browser closed, profile cleaned: {profile_dir}")

        threading.Thread(target=_wait_and_clean, daemon=True).start()

    except Exception as e:
        err(f"Launch failed: {e}")
        cleanup_profile(profile_dir)


def module_check_tor():
    print_header("Tor Status Check", "Full verification of Tor connectivity and circuit")

    section("Port & Service")
    port_open = check_tor_port()
    if port_open:
        ok(f"SOCKS5 port {_settings['port']} is open on {_settings['host']}")
    else:
        err(f"Port {_settings['port']} unreachable on {_settings['host']}")
        warn("Run:  sudo systemctl start tor")
        return

    svc, method = check_tor_service()
    if svc:
        ok(f"Tor service active — ({method})")
    else:
        warn("Tor port open but service check inconclusive")

    tor_ver = get_tor_version()
    row("Tor Version", tor_ver)

    ctrl_ok = check_control_port()
    if ctrl_ok:
        ok(f"Control port {_settings['control_port']} accessible (stem OK)")
    else:
        if HAS_STEM:
            warn(f"Control port {_settings['control_port']} not accessible — some features disabled")
        else:
            nfo("Stem not installed — circuit control unavailable")

    section("Circuit Verification")
    is_tor, exit_ip = spinner_run("Connecting through Tor...", tor_is_active)

    if is_tor is True:
        ok(f"Tor circuit ACTIVE")
        row("Exit Node IP", color(exit_ip or "unknown", C.CYAN))
    elif is_tor is None:
        warn(f"Circuit reachable, Tor status ambiguous — IP: {exit_ip}")
    else:
        err("Not routing through Tor — circuit check failed")

    section("Real IP vs Exit IP")
    real_ip = spinner_run("Fetching real IP...", get_real_ip)
    row("Real IP (direct)", color(real_ip, C.DIM + C.WHITE))
    row("Exit IP (via Tor)", color(exit_ip or "unknown", C.CYAN))

    if exit_ip and real_ip != "unknown" and exit_ip != real_ip:
        ok(color("IPs are different — Tor is hiding your real IP ✔", C.GREEN))
    elif exit_ip and real_ip == exit_ip:
        err(color("Exit IP matches real IP — Tor NOT routing traffic!", C.RED))
    else:
        warn("Could not fully verify IP isolation")

    section("DNS Leak Test")
    dns_results = spinner_run("Testing DNS resolution paths...", dns_leak_test)
    if dns_results["passed"]:
        ok(f"DNS resolving through Tor — {len(dns_results['passed'])} hosts checked")
        for entry in dns_results["passed"]:
            nfo(f"  {entry['host']}  →  {entry['ip']}")
    if dns_results["errors"]:
        warn(f"{len(dns_results['errors'])} DNS checks failed (may be normal behind Tor)")

    if HAS_STEM and ctrl_ok:
        section("Active Circuits")
        circuits = spinner_run("Fetching circuit info...", get_tor_circuit_info)
        if circuits:
            ok(f"{len(circuits)} active circuits built")
            for c in circuits[:3]:
                hops = " → ".join(
                    f"{h.get('nickname','?')}({h.get('ip','?')})"
                    for h in c.get("path", [])
                )
                nfo(f"  Circuit {c['id']} [{c['purpose']}]: {hops}")
        else:
            nfo("No circuit data available")


def module_exit_node_info():
    print_header("Exit Node Intelligence", "Detailed geo-location and circuit analysis")

    if not check_tor_port():
        err(f"Tor not reachable on {_settings['host']}:{_settings['port']}")
        warn("Start Tor:  sudo systemctl start tor")
        return

    is_tor, exit_ip = spinner_run("Verifying Tor circuit...", tor_is_active)
    if not is_tor and is_tor is not None:
        err("Tor circuit not active")
        return

    geo     = spinner_run("Fetching exit node details...", get_exit_node_info)
    real_ip = spinner_run("Fetching real IP...", get_real_ip)

    section("Exit Node Details")
    row("Exit IP",      geo.get("ip") or exit_ip or "unknown", val_color=C.CYAN)
    row("Country",      geo.get("country") or "unknown")
    row("Region",       geo.get("region") or "unknown")
    row("City",         geo.get("city") or "unknown")
    row("ISP / Org",    geo.get("org") or "unknown")
    row("Hostname",     geo.get("hostname") or "—")
    row("Timezone",     geo.get("timezone") or "—")
    row("Coordinates",  geo.get("loc") or "—")
    row("ASN",          geo.get("asn") or "—")

    section("Privacy Verification")
    row("Your Real IP",  color(real_ip, C.DIM + C.WHITE))
    ex = geo.get("ip") or exit_ip or ""
    if ex and real_ip != "unknown" and ex != real_ip:
        ok(color("Real IP is hidden — Tor is working correctly ✔", C.GREEN))
    elif ex and real_ip != "unknown" and ex == real_ip:
        err(color("Exit IP matches real IP — Tor NOT routing traffic!", C.RED + C.BOLD))
    else:
        warn("Could not fully verify IP isolation")

    if HAS_STEM and check_control_port():
        section("Circuit Path")
        circuits = spinner_run("Fetching active circuits...", get_tor_circuit_info)
        shown = 0
        for c in circuits:
            if c.get("purpose") in ("GENERAL", "?") and shown < 2:
                shown += 1
                print(color(f"  ╔═ Circuit {c['id']} [{c['purpose']}]", C.YELLOW))
                for i, hop in enumerate(c.get("path", [])):
                    arrow  = "  ╠══► " if i < len(c["path"]) - 1 else "  ╚══► "
                    label  = "Guard" if i == 0 else ("Middle" if i == 1 else "Exit")
                    print(
                        color(arrow, C.CYAN) +
                        color(f"[{label}] ", C.YELLOW + C.DIM) +
                        color(hop.get("nickname", "?"), C.WHITE) +
                        color(f"  ({hop.get('ip','?')})", C.DIM)
                    )
        if not shown:
            nfo("No circuit path data available")


def module_new_identity():
    print_header("New Tor Identity", "Request a fresh Tor circuit and exit node")

    if not check_tor_port():
        err("Tor not reachable")
        return

    if not HAS_STEM:
        err("stem library required for identity management")
        nfo("Install: pip install stem")
        return

    if not check_control_port():
        err(f"Control port {_settings['control_port']} not accessible")
        warn("Ensure ControlPort is enabled in /etc/tor/torrc")
        warn("Add:  ControlPort 9051")
        if _settings.get("control_pass"):
            warn("Check: HashedControlPassword matches your config")
        else:
            warn("Add:  CookieAuthentication 1  or set a control password")
        return

    section("Before")
    geo_before = spinner_run("Fetching current exit node...", get_exit_node_info)
    row("Current Exit IP", color(geo_before.get("ip","?"), C.YELLOW))
    row("Country",         geo_before.get("country","?"))

    success, msg = spinner_run("Requesting new identity...", new_tor_identity)

    if success:
        ok(msg)
    else:
        err(f"Identity request failed: {msg}")
        return

    section("After")
    geo_after = spinner_run("Verifying new exit node...", get_exit_node_info)
    row("New Exit IP",  color(geo_after.get("ip","?"), C.CYAN))
    row("Country",      geo_after.get("country","?"))
    row("ISP/Org",      geo_after.get("org","?"))

    old_ip = geo_before.get("ip","")
    new_ip = geo_after.get("ip","")
    if old_ip and new_ip and old_ip != new_ip:
        ok(color("Identity changed — new exit node acquired ✔", C.GREEN))
    elif old_ip == new_ip:
        warn("Same exit IP — Tor may not have rotated yet. Try again in a few seconds.")
    else:
        nfo("Could not verify identity change")


def module_tor_control():
    print_header("Tor Service Control", "Start / Stop / Restart Tor and manage the daemon")

    while True:
        print()
        svc, method = check_tor_service()
        port_ok     = check_tor_port()
        status_str  = (
            color("● RUNNING", C.GREEN + C.BOLD) if port_ok
            else color("● STOPPED", C.RED + C.BOLD)
        )
        print(f"  {color('Service Status:', C.DIM + C.WHITE)} {status_str}  "
              f"{color('('+method+')', C.DIM)}")
        print()
        print(color("  [1]", C.CYAN) + color("  Start Tor       ", C.WHITE))
        print(color("  [2]", C.CYAN) + color("  Stop Tor        ", C.WHITE))
        print(color("  [3]", C.CYAN) + color("  Restart Tor     ", C.WHITE))
        print(color("  [4]", C.CYAN) + color("  New Identity    ", C.WHITE) +
              color("─ requires stem & control port", C.DIM))
        print(color("  [5]", C.CYAN) + color("  View Tor Log    ", C.WHITE))
        print(color("  [0]", C.RED)  + color("  Back", C.WHITE))
        print()

        try:
            ch = input(color("  [»] ", C.YELLOW) +
                       color("Select: ", C.WHITE)).strip()
        except EOFError:
            print()
            ch = "0"

        if ch == "0":
            break
        elif ch == "1":
            res = spinner_run("Starting Tor...", tor_start)
            ok("Tor started") if res else err("Failed to start Tor")
        elif ch == "2":
            res = spinner_run("Stopping Tor...", tor_stop)
            ok("Tor stopped") if res else err("Failed to stop Tor")
        elif ch == "3":
            res = spinner_run("Restarting Tor...", tor_restart)
            ok("Tor restarted") if res else err("Restart failed")
        elif ch == "4":
            module_new_identity()
            try:
                input(color("  [↩] Press Enter...", C.YELLOW))
            except EOFError:
                print()
        elif ch == "5":
            _view_tor_log()
            try:
                input(color("  [↩] Press Enter...", C.YELLOW))
            except EOFError:
                print()
        else:
            err("Invalid option")
        time.sleep(0.7)

def _view_tor_log():
    section("Tor System Log (last 30 lines)")
    try:
        r = subprocess.run(
            ["journalctl", "-u", "tor", "-n", "30", "--no-pager", "--output=short"],
            capture_output=True, text=True, timeout=10
        )
        for line in r.stdout.splitlines():
            ts   = line[:19] if len(line) > 19 else ""
            body = line[20:] if len(line) > 20 else line
            print(color("  │  ", C.CYAN) +
                  color(ts, C.DIM) + "  " +
                  color(body, C.WHITE))
    except Exception as e:
        warn(f"Could not read log: {e}")


def module_dns_leak():
    print_header("DNS Leak Test", "Verify DNS queries are routed through Tor")

    if not check_tor_port():
        err("Tor not reachable")
        return

    section("Testing DNS over Tor")
    results = spinner_run("Running DNS leak test...", dns_leak_test)

    if results["passed"]:
        ok(f"DNS resolving via Tor SOCKS5h — {len(results['passed'])} checks passed")
        for e in results["passed"]:
            row(e["host"], color(e["ip"], C.CYAN))
    if results["errors"]:
        warn(f"{len(results['errors'])} checks failed:")
        for e in results["errors"]:
            row(e["host"], color(e["reason"], C.YELLOW))

    section("WebRTC Leak Note")
    print(color("  │  ", C.CYAN) + color(webrtc_leak_check_note(), C.DIM + C.WHITE))

    section("Browser Leak Test URLs")
    leak_sites = [
        "https://browserleaks.com/ip",
        "https://ipleak.net",
        "https://dnsleaktest.com",
        "https://whoer.net",
    ]
    for site in leak_sites:
        nfo(f"  {site}")


def module_session_history():
    print_header("Session History", "Recent browsing sessions via Tor")

    sessions = load_sessions()
    if not sessions:
        nfo("No sessions recorded. Enable 'save_sessions' in Settings.")
        return

    section(f"Last {min(len(sessions), 20)} Sessions")
    for i, s in enumerate(sessions[:20]):
        ts   = s.get("time","?")[:16]
        url  = s.get("url","?")
        ip   = s.get("exit_ip","?")
        country = s.get("country","?")
        print(
            color(f"  │  {i+1:2d}. ", C.CYAN) +
            color(f"[{ts}] ", C.DIM) +
            color(ip, C.CYAN) +
            color(f" ({country}) ", C.YELLOW + C.DIM) +
            color(url[:55], C.WHITE)
        )
    print()
    print(color("  [C]", C.RED) + color("  Clear history", C.WHITE) +
          color("  [0]", C.DIM) + color("  Back", C.WHITE))
    try:
        ch = input(color("  [»] ", C.YELLOW) + color("Select: ", C.WHITE)).strip().upper()
    except EOFError:
        print()
        ch = "0"
    if ch == "C":
        try:
            SESSION_FILE.unlink(missing_ok=True)
            ok("Session history cleared")
        except Exception as e:
            err(f"Could not clear: {e}")


def module_system_info():
    print_header("System & Network Information")

    section("System")
    row("OS",         platform.system() + " " + platform.release())
    row("Arch",       platform.machine())
    row("Python",     sys.version.split()[0])
    row("Hostname",   socket.gethostname())
    row("Log file",   str(LOG_FILE))

    section("Tor")
    row("Host",       _settings["host"])
    row("Port",       str(_settings["port"]))
    row("Ctrl Port",  str(_settings["control_port"]))
    row("Version",    get_tor_version())
    row("Port open",  color("✔ Yes", C.GREEN) if check_tor_port() else color("✘ No", C.RED))
    row("Stem lib",   color("✔ Installed", C.GREEN) if HAS_STEM else color("✘ Missing", C.YELLOW))

    section("Browser")
    bp = find_browser()
    row("Browser",    _settings["browser"])
    row("Binary",     bp or color("not found", C.RED))

    section("Network Interfaces")
    try:
        ifaces = subprocess.run(
            ["ip", "-o", "addr", "show"],
            capture_output=True, text=True, timeout=5
        ).stdout.splitlines()
        for line in ifaces:
            parts = line.split()
            if len(parts) >= 4:
                iface = parts[1]
                ip    = parts[3].split("/")[0]
                row(iface, ip)
    except Exception:
        nfo("Could not fetch interfaces")


def module_settings():
    print_header("Settings", "Configure OTor preferences")

    while True:
        section("Current Settings")
        for k, v in _settings.items():
            row(k, v)
        endsection()
        print()
        opts = [
            ("1",  "Tor Host",           "host",              str),
            ("2",  "Tor Port",           "port",              int),
            ("3",  "Control Port",       "control_port",      int),
            ("4",  "Control Password",   "control_pass",      str),
            ("5",  "Browser",            "browser",           str),
            ("6",  "Timeout (sec)",      "timeout",           int),
            ("7",  "Auto-start Tor",     "auto_start_tor",    bool),
            ("8",  "New circuit on open","new_circuit_on_open",bool),
            ("9",  "Save sessions",      "save_sessions",     bool),
            ("A",  "Exit country (ISO)", "exit_country",      str),
            ("B",  "Stream isolation",   "stream_isolation",  bool),
        ]
        for num, label, _, __ in opts:
            print(color(f"  [{num}]", C.CYAN) + f"  {label}")
        print(color("  [0]", C.RED) + color("  Save & Back", C.WHITE))
        print()

        try:
            ch = input(color("  [»] ", C.YELLOW) +
                       color("Select: ", C.WHITE)).strip()
        except EOFError:
            print()
            ch = "0"

        if ch == "0":
            if save_config(_settings):
                ok("Settings saved")
            else:
                err("Failed to save settings")
            break

        match = next((o for o in opts if o[0] == ch), None)
        if not match:
            err("Invalid option")
            time.sleep(0.6)
            continue

        _, label, key, typ = match
        cur = _settings.get(key, "")

        if typ == bool:
            new_val = not bool(cur)
            _settings[key] = new_val
            ok(f"{label} → {new_val}")
        elif typ == int:
            try:
                val = input(color("  [»] ", C.YELLOW) +
                            color(f"{label} [{cur}]: ", C.WHITE)).strip()
            except EOFError:
                print()
                val = ""
            if val.isdigit():
                _settings[key] = int(val)
                ok(f"{label} set to {val}")
            elif val:
                err("Must be a number")
            else:
                nfo("Unchanged")
        else:
            try:
                val = input(color("  [»] ", C.YELLOW) +
                            color(f"{label} [{cur}]: ", C.WHITE)).strip()
            except EOFError:
                print()
                val = ""
            if val:
                _settings[key] = val
                ok(f"{label} set to {val}")
            else:
                nfo("Unchanged")

        time.sleep(0.5)



def module_bootstrap_watch():
    print_header("Bootstrap & Bandwidth", "Tor bootstrap progress and traffic counters")
    if not check_tor_port():
        err("Tor SOCKS port not reachable")
        return
    if not HAS_STEM or not check_control_port():
        warn("Control port / stem required for bootstrap & bandwidth")
        nfo("Enable ControlPort 9051 and install stem")
        return
    section("Bootstrap")
    info = spinner_run("Reading bootstrap phase...", get_bootstrap_status)
    prog = info.get("progress")
    if prog is not None:
        print(progress_bar("Bootstrap", prog / 100.0))
        row("Tag", info.get("tag") or "—")
        row("Summary", info.get("summary") or "—")
        if prog >= 100:
            ok("Tor fully bootstrapped")
        else:
            warn(f"Bootstrap at {prog}%")
    else:
        warn(f"Could not read bootstrap: {info.get('summary')}")

    section("Bandwidth (lifetime counters)")
    bw = get_bandwidth_stats()
    row("Bytes read", bw.get("read") or "—")
    row("Bytes written", bw.get("written") or "—")


def module_exit_country():
    print_header("Exit Country Preference", "Prefer exits in a specific country (stem)")
    if not check_tor_port():
        err("Tor not reachable")
        return
    if not HAS_STEM or not check_control_port():
        err("stem + control port required")
        return
    cur = _settings.get("exit_country") or "(any)"
    row("Current preference", cur, val_color=C.CYAN)
    nfo("Enter a 2-letter ISO country code (de, nl, ch, …) or blank to clear")
    try:
        code = input(color("  [»] ", C.YELLOW) + color("Country code: ", C.WHITE)).strip().lower()
    except EOFError:
        print()
        code = ""
    ok_flag, msg = spinner_run("Applying ExitNodes...", set_exit_country, code)
    if ok_flag:
        ok(msg)
        geo = spinner_run("Verifying new exit...", get_exit_node_info)
        row("Exit IP", geo.get("ip") or "?", val_color=C.CYAN)
        row("Country", geo.get("country") or "?")
    else:
        err(msg)


def module_fetch_via_tor():
    print_header("Fetch via Tor", "HTTP(S) GET through SOCKS5h — connectivity test")
    if not check_tor_port():
        err("Tor not reachable")
        return
    try:
        url = input(color("  [»] ", C.YELLOW) +
                    color("URL [https://check.torproject.org/api/ip]: ", C.WHITE)).strip()
    except EOFError:
        print()
        url = ""
    if not url:
        url = "https://check.torproject.org/api/ip"
    # Safety: only allow http/https schemes after normalisation
    result = spinner_run(f"Fetching via Tor...", fetch_via_tor, url)
    section("Result")
    if result.get("error"):
        err(result["error"])
        return
    row("Status", result.get("status"))
    row("Final URL", result.get("final_url"))
    row("Bytes", result.get("bytes"))
    if result.get("ok"):
        ok("Request succeeded through Tor")
    else:
        warn("Non-OK HTTP status")
    snippet = (result.get("snippet") or "").strip()
    if snippet:
        section("Body snippet")
        for line in snippet.splitlines()[:20]:
            print(color("  │  ", C.CYAN) + color(line[:100], C.WHITE))


def module_privacy_report():
    print_header("Privacy Report", "Generate a JSON privacy verification report")
    if not check_tor_port():
        warn("Tor port closed — report will reflect offline state")
    report = spinner_run("Collecting privacy signals...", build_privacy_report)
    section("Summary")
    row("Tor port open", report["tor_port_open"])
    row("IsTor", report["is_tor"])
    row("Exit IP", report.get("exit_ip") or "—", val_color=C.CYAN)
    row("Real IP", report.get("real_ip") or "—")
    row("IP isolated", color("✔ Yes", C.GREEN) if report["ip_isolated"]
        else color("✘ No / unknown", C.YELLOW))
    row("DNS checks passed", report["dns_passed"])
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = REPORT_DIR / f"otor_privacy_{ts}.json"
    try:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        ok(f"Report saved → {out}")
    except OSError as e:
        err(f"Could not save report: {e}")


def show_help():
    clear()
    banner()
    w = min(get_term_width(), 74)
    print(color("╔" + "═" * (w-2) + "╗", C.CYAN))

    def hrow(text, clr=C.WHITE):
        inner = w - 4
        padded = " " + text.ljust(inner - 1)
        print(color("║ ", C.CYAN) + color(padded[:inner], clr) + color(" ║", C.CYAN))

    def hsep():
        print(color("╠" + "═" * (w-2) + "╣", C.CYAN))

    hrow("  OTor  — Professional Tor Privacy Suite", C.BOLD + C.WHITE)
    hsep()
    sections = [
        ("MENU OPTIONS", [
            "[1]  Open URL via Tor       Launch Firefox anonymously via Tor",
            "[2]  Check Tor Status       Full circuit & IP verification",
            "[3]  Exit Node Info         Geo-location + circuit path",
            "[4]  New Tor Identity       Rotate exit node (requires stem)",
            "[5]  Tor Service Control    Start / Stop / Restart Tor",
            "[6]  DNS Leak Test          Verify DNS is routed through Tor",
            "[7]  Bootstrap / Bandwidth  Bootstrap progress & traffic stats",
            "[8]  Exit Country Pref      Prefer exits in a country (stem)",
            "[9]  Fetch via Tor          HTTP(S) GET through SOCKS5h",
            "[A]  Privacy Report         Export JSON privacy verification",
            "[B]  Session History        Browse past Tor sessions",
            "[C]  System Info            OS, network, Tor version",
            "[D]  Settings               Configure all options",
            "[H]  Help                   This page",
            "[0]  Exit",
        ]),
        ("TOR SETUP (Debian / Ubuntu)", [
            "Install:  sudo apt install tor",
            "Start  :  sudo systemctl start tor",
            "Enable :  sudo systemctl enable tor",
            "Default SOCKS port: 9050  |  Tor Browser: 9150",
            "",
            "For Control Port support, add to /etc/tor/torrc:",
            "  ControlPort 9051",
            "  CookieAuthentication 1",
            "Then:  sudo systemctl reload tor",
            "Install stem:  pip install stem",
        ]),
        ("PRIVACY FEATURES", [
            "DNS leak prevention   — socks_remote_dns=true",
            "WebRTC disabled       — no local IP leaks",
            "Fingerprinting        — privacy.resistFingerprinting",
            "First-party isolation — privacy.firstparty.isolate",
            "Cache/history         — disabled per session",
            "Telemetry             — fully disabled",
            "Safe browsing         — disabled (no data to Google)",
            "TLS 1.2 min           — security.tls.version.min = 3",
            "Temp profile          — auto-deleted after Firefox closes",
        ]),
    ]
    for title, lines in sections:
        hrow(f"  ╔═ {title}", C.YELLOW + C.BOLD)
        for line in lines:
            hrow("  │  " + line)
        hrow("")
    print(color("╚" + "═" * (w-2) + "╝", C.CYAN))
    print()

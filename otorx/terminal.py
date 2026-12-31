

from .deps import Any, os, sys, threading, time
from .logging import log
from .ui import C, color, strip_ansi

# ─── TERMINAL UTILS ──────────────────────────────────────────────────────────
def get_term_width() -> int:
    try:
        return os.get_terminal_size().columns
    except Exception:
        return 80

def clear():
    # Avoid os.system shell; use ANSI / Windows API-free fallback
    if os.name == "nt":
        print("\033[2J\033[H", end="")
    else:
        print("\033[2J\033[H", end="")

def pause(msg: str = "\n  [↩] Press Enter to return..."):
    try:
        input(color(msg, C.YELLOW))
    except EOFError:
        print()

def hline(char: str = "─", color_code: str = C.CYAN) -> str:
    w = min(get_term_width(), 74)
    return color(char * w, color_code)

def print_header(title: str, sub: str = ""):
    print()
    print(hline())
    print(color("  ◈  " + title, C.BOLD + C.CYAN))
    if sub:
        print(color("     " + sub, C.DIM + C.WHITE))
    print(hline())

def section(title: str):
    print()
    print(color("  ╔═ ", C.CYAN) + color(title, C.YELLOW + C.BOLD))

def endsection():
    print(color("  ╚" + "─" * 46, C.CYAN + C.DIM))

def row(key: str, val: Any, width: int = 24, val_color: str = None, icon: str = "│"):
    vc  = val_color or C.WHITE
    pad = width - len(str(key))
    print("  " + color(icon + "  ", C.CYAN) +
          color(str(key) + ":" + " " * max(pad, 1), C.CYAN + C.DIM) +
          color(str(val), vc))

def ok(msg: str):
    print("  " + color("[✔]", C.GREEN + C.BOLD) + "  " + color(msg, C.WHITE))
    log.info("OK: " + strip_ansi(msg))

def err(msg: str):
    print("  " + color("[✘]", C.RED + C.BOLD) + "  " + color(msg, C.RED))
    log.error("ERR: " + strip_ansi(msg))

def warn(msg: str):
    print("  " + color("[!]", C.ORANGE + C.BOLD) + "  " + color(msg, C.YELLOW))
    log.warning("WARN: " + strip_ansi(msg))

def nfo(msg: str):
    print("  " + color("[*]", C.CYAN) + "  " + color(msg, C.DIM + C.WHITE))

def dbg(msg: str):
    log.debug("DBG: " + strip_ansi(msg))

def spinner_run(msg: str, func, *args, **kwargs):
    """Run func(*args, **kwargs) in background while showing spinner. Return result."""
    result     = [None]
    exc_holder = [None]
    done       = threading.Event()

    def _worker():
        try:
            result[0] = func(*args, **kwargs)
        except Exception as e:
            exc_holder[0] = e
        finally:
            done.set()

    chars = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    i = 0
    while not done.is_set():
        sys.stdout.write(
            color(f"  [{chars[i % len(chars)]}] ", C.CYAN) +
            color(msg, C.DIM + C.WHITE) + "\r"
        )
        sys.stdout.flush()
        time.sleep(0.09)
        i += 1
    sys.stdout.write(" " * (len(msg) + 12) + "\r")
    sys.stdout.flush()
    if exc_holder[0]:
        raise exc_holder[0]
    return result[0]

def progress_bar(label: str, value: float, width: int = 30, color_on: str = C.GREEN) -> str:
    filled = int(width * value)
    bar    = "█" * filled + "░" * (width - filled)
    pct    = f"{value * 100:.0f}%"
    return f"  {color(label, C.CYAN + C.DIM):30s} {color('[', C.DIM)}{color(bar, color_on)}{color(']', C.DIM)} {color(pct, C.WHITE)}"

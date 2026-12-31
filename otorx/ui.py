

from .deps import re

# ─── COLORS ───────────────────────────────────────────────────────────────────
class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;208m"
    GRAY    = "\033[90m"
    UNDER   = "\033[4m"
    BG_RED  = "\033[41m"
    BG_GRN  = "\033[42m"
    BG_BLK  = "\033[40m"

def color(text: str, *clrs: str) -> str:
    return "".join(clrs) + str(text) + C.RESET

def strip_ansi(text: str) -> str:
    return re.sub(r'\033\[[0-9;]*m', '', text)

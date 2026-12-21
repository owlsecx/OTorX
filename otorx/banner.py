

from .deps import HAS_STEM
from .config import VERSION
from .terminal import get_term_width, hline
from .ui import C, color

# ─── BANNER ──────────────────────────────────────────────────────────────────
BANNER_ART = r"""
   ██████╗ ████████╗ ██████╗ ██████╗ ██╗  ██╗
  ██╔═══██╗╚══██╔══╝██╔═══██╗██╔══██╗╚██╗██╔╝
  ██║   ██║   ██║   ██║   ██║██████╔╝ ╚███╔╝
  ██║   ██║   ██║   ██║   ██║██╔══██╗ ██╔██╗
  ╚██████╔╝   ██║   ╚██████╔╝██║  ██║██╔╝ ██╗
   ╚═════╝    ╚═╝    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝"""

def banner():
    print(color(BANNER_ART, C.CYAN))
    w = min(get_term_width(), 74)
    tagline = f"  Professional Tor Privacy Suite  {VERSION}"
    sub     = "  Privacy · Anonymity · Control · Analysis · Security"
    print(color(tagline.center(w), C.MAGENTA + C.BOLD))
    print(color(sub.center(w), C.WHITE))
    print()
    dev_line = (color("  Developer : ", C.DIM + C.WHITE) +
                color("khaled.s.haddad", C.CYAN) +
                color("   │   Website : ", C.DIM + C.WHITE) +
                color("owlsec.org", C.CYAN))
    print(dev_line)
    if HAS_STEM:
        print(color("  Stem library : ", C.DIM + C.WHITE) +
              color("✔ available — full Tor control enabled", C.GREEN))
    else:
        print(color("  Stem library : ", C.DIM + C.WHITE) +
              color("✘ not installed — install for full control: pip install stem", C.YELLOW))
    print(hline())
    print()

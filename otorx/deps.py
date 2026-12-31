

#!/usr/bin/env python3
# ╔══════════════════════════════════════════════════════════════════════════╗
#  Tool      : OTor   — Professional Tor Privacy Suite
#  Category  : ONet / Privacy & Anonymity Tools
#  Purpose   : Full Tor management, browser routing, circuit control,
#              identity management, DNS leak testing, traffic monitoring
#  Developer : khaled.s.haddad
#  Website   : https://owlsec.org
#  Version   : v1.0
#  Year      : 2026
# ╚══════════════════════════════════════════════════════════════════════════╝

import argparse
import os
import warnings
import sys
import re
import json
import time
import shutil
import signal
import socket
import struct
import hashlib
import logging
import tempfile
import threading
import subprocess
import ipaddress
import platform
import datetime
from pathlib import Path
from typing import Optional, Dict, List, Tuple, Any
# ─── DEPENDENCY CHECK ─────────────────────────────────────────────────────────
_missing = []
try:
    import requests
except ImportError:
    _missing.append("requests")

try:
    import stem
    from stem import Signal
    from stem.control import Controller
    HAS_STEM = True
except ImportError:
    HAS_STEM = False
    Controller = None  # stem not installed: names stay defined, HAS_STEM guards every use
    Signal = None

if _missing:
    print(f"[91m  [✘] Missing packages: pip install {' '.join(_missing)}[0m")
    sys.exit(1)

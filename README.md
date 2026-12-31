<h1 align="center">🦉 OTorX</h1>

<p align="center"><b>Tor Privacy Suite</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OwlSec-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OTorX/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OTorX is a Tor privacy suite for Linux that routes traffic through the local Tor service, verifies anonymity and gives you control over circuits. It checks the Tor service and SOCKS proxy, compares your real IP with the Tor exit, tests for DNS leaks, shows exit-node location and circuit path, requests new identities and lets you prefer exits in a chosen country. It can fetch pages through SOCKS5h, launch Firefox through Tor, and export a privacy report (JSON and HTML), either from the interactive menu or non-interactively with --status and --report.

---

## ✨ Features

- Tor status: full circuit and IP verification (real IP vs. exit IP)
- Exit-node information: geo-location and circuit path
- New Tor identity (NEWNYM) and exit-country preference through the ControlPort
- Tor service control: start, stop and restart
- DNS leak test to confirm lookups go through Tor
- Bootstrap progress and bandwidth statistics
- HTTP(S) fetch through SOCKS5h and Firefox launched through Tor
- Privacy report as JSON and HTML (--report), session history and configurable settings

---

## ⚙️ Requirements

- **Linux**
- **Python 3.8+** with `requests` and `stem`, plus a running **Tor** daemon (control port); `torsocks`, `curl` and Firefox are used by the optional checks

## 📥 Install

```bash
git clone https://github.com/owlsecx/OTorX.git
cd OTorX
pip install .          # installs the `OTorX` command
# or run it without installing:
python3 -m otorx
```

## 🚀 Usage

```bash
OTorX
OTorX --status
OTorX --report
OTorX --version
OTorX --help

# without installing:
python3 -m otorx --help
```

## 🗂️ Project layout

A Python package (`otorx/`): `banner`, `config`, `constants`, `deps`, `dns_leak`, `entry_point`, `firefox_profile`, `geo`, `history`, `htmlkit`, `logging`, `menu`, `modules`, `terminal`, `tor_core`, `ui`, `webrtc_leak`.

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OTorX/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).

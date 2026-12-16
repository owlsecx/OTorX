# 🦉 OTorX

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0c10?style=flat-square"/>
  <img src="https://img.shields.io/badge/Category-OwlSec-blue?style=flat-square"/>
  <img src="https://img.shields.io/badge/License-Source_by_2027-red?style=flat-square"/>
  <img src="https://img.shields.io/badge/Part%20of-OwlSec%20Toolkit-7b5ea7?style=flat-square"/>
  <img src="https://img.shields.io/badge/Version-1.0-cyan?style=flat-square"/>
</p>

> **OTorX** — Tor Privacy Suite

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

---

## 📌 Overview

OTorX is a Tor privacy suite for Linux that routes traffic through the local Tor service, verifies anonymity and gives you control over circuits. It checks the Tor service and SOCKS proxy, compares your real IP with the Tor exit, tests for DNS leaks, shows exit-node location and circuit path, requests new identities and lets you prefer exits in a chosen country. It can fetch pages through SOCKS5h, launch Firefox through Tor, and export a JSON privacy report, either from the interactive menu or non-interactively with --status and --report.

---

## ✨ Features

- Tor status: full circuit and IP verification (real IP vs. exit IP)
- Exit-node information: geo-location and circuit path
- New Tor identity (NEWNYM) and exit-country preference through the ControlPort
- Tor service control: start, stop and restart
- DNS leak test to confirm lookups go through Tor
- Bootstrap progress and bandwidth statistics
- HTTP(S) fetch through SOCKS5h and Firefox launched through Tor
- JSON privacy report (--report), session history and configurable settings

---

## ⚙️ Requirements

- **Linux**
- **No Python installation needed** — runs as a standalone executable
- Tor service (sudo apt install tor); ControlPort 9051 enabled for identity and exit-country control
- Optional: Firefox (firefox-esr) to browse through Tor

---

## 🚀 Usage

```bash
./OTorX
./OTorX --status
./OTorX --report
./OTorX --version
./OTorX --help
```

---

## 📦 Part of OwlSec Toolkit

This tool is part of the **OwlSec** suite — a collection of 275+ security and privacy tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Owlsec LLC. All rights reserved — source will be published by 1 January 2027.

*Tools are distributed as pre-built executables until their source is published, by 1 January 2027 at the latest.*

---

## 🔍 Verification & Transparency

This tool is a pre-built executable until its source is published. These files let you see exactly what is inside it,
without the source:

- [`SBOM.cdx.json`](SBOM.cdx.json) — CycloneDX inventory: SHA-256 of this
  binary, bundled CPython version, and every bundled library with its exact
  version and license. Feed it to Grype, Trivy or Dependency-Track to audit
  our dependencies for CVEs yourself.
- [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) — the full license text
  of every third-party component, extracted from this binary.

**No telemetry, no analytics, no licence check-in.** This tool does not phone
home. Verify that claim yourself:

```bash
sudo strace -f -e trace=network ./OTorX --help   # watch every network call
firejail --net=none ./OTorX --help               # deny the network entirely
```

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

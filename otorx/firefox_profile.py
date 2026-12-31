

from .deps import Optional, os, shutil, tempfile
from .config import _settings

# ─── FIREFOX PROFILE ─────────────────────────────────────────────────────────
PRIVACY_PREFS = """
/* === PROXY === */
user_pref("network.proxy.type", 1);
user_pref("network.proxy.socks", "{host}");
user_pref("network.proxy.socks_port", {port});
user_pref("network.proxy.socks_version", 5);
user_pref("network.proxy.socks_remote_dns", true);
user_pref("network.proxy.no_proxies_on", "");

/* === DNS LEAK PREVENTION === */
user_pref("network.dns.disablePrefetch", true);
user_pref("network.dns.disablePrefetchFromHTTPS", true);
user_pref("network.dns.echconfig.enabled", false);
user_pref("network.predictor.enabled", false);
user_pref("network.prefetch-next", false);
user_pref("network.http.speculative-parallel-limit", 0);
user_pref("network.trr.mode", 5);

/* === WEBRTC DISABLE === */
user_pref("media.peerconnection.enabled", false);
user_pref("media.peerconnection.turn.disable", true);
user_pref("media.peerconnection.use_document_iceservers", false);
user_pref("media.peerconnection.video.enabled", false);
user_pref("media.peerconnection.identity.timeout", 1);

/* === FINGERPRINTING RESISTANCE === */
user_pref("privacy.resistFingerprinting", true);
user_pref("privacy.resistFingerprinting.block_mozAddonManager", true);
user_pref("privacy.trackingprotection.enabled", true);
user_pref("privacy.trackingprotection.socialtracking.enabled", true);
user_pref("privacy.trackingprotection.cryptomining.enabled", true);
user_pref("privacy.trackingprotection.fingerprinting.enabled", true);
user_pref("privacy.firstparty.isolate", true);
user_pref("privacy.partition.network_state", true);

/* === GEOLOCATION === */
user_pref("geo.enabled", false);
user_pref("geo.provider.use_corelocation", false);
user_pref("geo.provider.use_gpsd", false);

/* === SAFE BROWSING (avoids data leaks) === */
user_pref("browser.safebrowsing.malware.enabled", false);
user_pref("browser.safebrowsing.phishing.enabled", false);
user_pref("browser.safebrowsing.downloads.enabled", false);
user_pref("browser.safebrowsing.downloads.remote.enabled", false);

/* === TELEMETRY === */
user_pref("toolkit.telemetry.enabled", false);
user_pref("toolkit.telemetry.unified", false);
user_pref("toolkit.telemetry.archive.enabled", false);
user_pref("toolkit.telemetry.newProfilePing.enabled", false);
user_pref("toolkit.telemetry.shutdownPingSender.enabled", false);
user_pref("toolkit.telemetry.updatePing.enabled", false);
user_pref("toolkit.telemetry.bhrPing.enabled", false);
user_pref("toolkit.telemetry.firstShutdownPing.enabled", false);
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("app.shield.optoutstudies.enabled", false);
user_pref("browser.discovery.enabled", false);

/* === CACHE & HISTORY === */
user_pref("browser.cache.disk.enable", false);
user_pref("browser.cache.memory.enable", false);
user_pref("browser.cache.offline.enable", false);
user_pref("places.history.enabled", false);
user_pref("browser.formfill.enable", false);
user_pref("signon.rememberSignons", false);
user_pref("browser.sessionstore.enabled", false);
user_pref("browser.sessionstore.resume_from_crash", false);

/* === MISC HARDENING === */
user_pref("browser.send_pings", false);
user_pref("dom.battery.enabled", false);
user_pref("dom.event.clipboardevents.enabled", false);
user_pref("dom.gamepad.enabled", false);
user_pref("dom.vibrator.enabled", false);
user_pref("dom.vr.enabled", false);
user_pref("dom.webaudio.enabled", false);
user_pref("network.http.referer.XOriginPolicy", 2);
user_pref("network.http.referer.XOriginTrimmingPolicy", 2);
user_pref("network.IDN_show_punycode", true);
user_pref("permissions.default.camera", 2);
user_pref("permissions.default.microphone", 2);
user_pref("permissions.default.desktop-notification", 2);
user_pref("permissions.default.geo", 2);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("startup.homepage_welcome_url", "about:blank");
user_pref("startup.homepage_welcome_url.additional", "");
user_pref("browser.aboutConfig.showWarning", false);
user_pref("security.ssl.require_safe_negotiation", true);
user_pref("security.tls.version.min", 3);
user_pref("security.OCSP.require", true);
user_pref("javascript.options.ion", true);
user_pref("browser.link.open_newwindow", 3);
"""

def create_profile(extra_prefs: str = "") -> str:
    h, p = _settings["host"], _settings["port"]
    profile_dir = tempfile.mkdtemp(prefix="otorx_profile_")
    prefs = PRIVACY_PREFS.replace("{host}", str(h)).replace("{port}", str(p))
    if extra_prefs:
        prefs += "\n" + extra_prefs
    user_js_path = os.path.join(profile_dir, "user.js")
    try:
        with open(user_js_path, "w", encoding="utf-8") as f:
            f.write(prefs.strip())
    except OSError as e:
        cleanup_profile(profile_dir)
        raise RuntimeError(f"Failed to write Firefox profile: {e}") from e
    return profile_dir

def cleanup_profile(profile_dir: str):
    try:
        if profile_dir and os.path.isdir(profile_dir):
            shutil.rmtree(profile_dir, ignore_errors=True)
    except Exception:
        pass

def find_browser() -> Optional[str]:
    seen      = set()
    candidates = []
    for name in [
        _settings["browser"], "firefox", "firefox-esr",
        "iceweasel", "librewolf", "waterfox", "mullvad-browser"
    ]:
        if name and name not in seen:
            seen.add(name)
            candidates.append(name)
    for name in candidates:
        path = shutil.which(name)
        if path:
            return path
    return None

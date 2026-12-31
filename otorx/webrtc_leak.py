

# ─── WEBRTC LEAK TEST ─────────────────────────────────────────────────────────
def webrtc_leak_check_note() -> str:
    """WebRTC leaks require a browser test; return an informational note."""
    return (
        "WebRTC leaks can only be verified inside the browser.\n"
        "     Visit: https://browserleaks.com/webrtc  or  https://ipleak.net\n"
        "     OTor disables WebRTC in all Firefox profiles it creates."
    )

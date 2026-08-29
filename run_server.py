import os
import socket
import sys
from pathlib import Path

import uvicorn


def get_lan_ips():
    """Discover all non-loopback IPv4 addresses on this machine."""
    ips = set()

    # Strategy 1: connect dummy UDP socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        if not ip.startswith("127."):
            ips.add(ip)
        s.close()
    except Exception:
        pass

    # Strategy 2: getaddrinfo on hostname
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127."):
                ips.add(ip)
    except Exception:
        pass

    return sorted(list(ips))


def main():
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0")

    lan_ips = get_lan_ips()

    print("=" * 65)
    print("        MarkItDown Network Web Service")
    print("=" * 65)
    print(f"  * Local Access:        http://localhost:{port}")
    if lan_ips:
        for ip in lan_ips:
            print(f"  * Network LAN Access:  http://{ip}:{port}")
    else:
        print(f"  * Network LAN Access:  http://<YOUR_COMPUTER_IP>:{port}")
    print("=" * 65)
    print("Share the Network LAN URL with any computer on the same Wi-Fi / network.\n")

    # Add packages/markitdown/src to sys.path if not installed in site-packages
    src_dir = Path(__file__).resolve().parent / "packages" / "markitdown" / "src"
    if src_dir.exists() and str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))

    uvicorn.run(
        "web_service.app:app",
        host=host,
        port=port,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    main()

# PocketPilot

[![Tests](https://github.com/flower290602-wq/PocketPilot/actions/workflows/tests.yml/badge.svg)](https://github.com/flower290602-wq/PocketPilot/actions/workflows/tests.yml)

[Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md) · [Manual testing checklist](docs/TESTING.md) · [Open issues](https://github.com/flower290602-wq/PocketPilot/issues) · [Tiếng Việt](README.vi.md)

**Project status:** unreleased v0.1.0 preview. Automated core checks have passed; physical Windows and mobile validation and user adoption are not yet established.

An experimental, independently implemented, local-network remote desktop prototype for controlling your own Windows PC from a phone browser. No RustDesk source code is used. No cloud, account, or paid API is required.

## Features

- Primary-screen JPEG preview (polling, not video streaming)
- Touch-to-click, right click, double click, scroll, basic keyboard and printable ASCII text
- Explicit host consent, visible console, single-use pairing PIN, five failed-attempt lockout, one session with a 15-minute lifetime
- HTTPS transport, origin and host checks, in-memory session token, no telemetry or file transfer
- Ctrl+C on PC ends the server; PyAutoGUI's corner fail-safe revokes control when triggered

## Start on Windows

Requires Python 3.11+ and a desktop session. Open PowerShell in the project directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ipconfig
```

Find your PC's private IPv4 Wi-Fi address (example `192.168.1.25`). Use that address, not the example, below. Create a TLS certificate, then launch the host:

```powershell
.\.venv\Scripts\python.exe make_cert.py 192.168.1.25
.\.venv\Scripts\python.exe pocketpilot.py --host 192.168.1.25
```

Type `ALLOW` locally. Connect your phone to the same trusted Wi-Fi. Open the HTTPS address printed by the host. Use a certificate that your phone trusts, or establish the self-signed certificate's authenticity through a trusted out-of-band verification process before proceeding. The self-signed certificate is not automatically trusted by mobile browsers; never blindly accept a certificate warning. A trusted IP-SAN certificate and key can be supplied via `--cert` and `--key`. Enter the one-time PIN shown on the PC. If Windows Firewall prompts, allow only the private network if appropriate. Do not open router ports or allow public-network access. Disconnect or press Ctrl+C on the PC when finished. Restart the host to pair a new device.

## Tests

```sh
python -m unittest discover -s tests -v
```

## Status and limitations

This is an early prototype, not a hardened or production-ready remote access product. Windows desktop and physical iOS/Android testing have not yet been performed. Only the primary display is intended to work; high-DPI mapping needs validation. Text input is ASCII only; drag gestures, remote internet access, clipboard, file transfer, native apps and WebRTC video are not implemented. Screen polling is not intended for gaming. HTTPS does not by itself establish server identity; certificate verification matters. Use only on a trusted LAN, on a PC you own or have explicit permission to control. Never run unattended or expose this service to the internet. There is no independent security audit. The prototype does not claim users, downloads, stars, or adoption.

## Roadmap

1. Validate Windows and iOS/Android pairing, certificate setup, touch mapping and DPI.
2. Add drag gestures, Unicode input and accessibility improvements.
3. Evaluate a low-latency authenticated streaming architecture, with explicit local approval and security review before any remote-internet feature.
4. Publish releases after testing and invite genuine community feedback.

## License

MIT. See `LICENSE`. Dependencies are separately licensed.

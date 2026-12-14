# Manual validation checklist

Status: physical-device testing pending. Automated core tests are separate from this checklist.

## Before testing
Use a PC you own, a trusted LAN, a verified TLS certificate, and a phone you control. Close sensitive documents before starting. Do not expose the host to the internet.

| Test | Expected | Status |
| --- | --- | --- |
| Host startup | Requires explicit local consent | Not run |
| Pairing | Valid one-time PIN establishes session | Not run |
| Wrong PIN | Repeated failures lock pairing | Not run |
| Screen | Primary screen preview appears | Not run |
| Touch | Click coordinates match at 100% and 125% scaling | Not run |
| Input | ASCII typing, scroll and basic keys work | Not run |
| Disconnect | Remote access ends | Not run |
| Expiry | Session ends after its configured lifetime | Not run |
| Host stop | Ctrl+C stops service | Not run |

Record Windows version, phone OS/browser, scaling, observed behavior and pass/fail. Do not include personal screenshots, addresses, PINs or tokens. Repeat on iOS and Android where available.

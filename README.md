# TrustWipe

Secure bootable USB-based data sanitization tool for IT asset recycling.
Built for SIH 25070.

## Project Structure

```
TrustWipe/
├── main.py                  # Entry point — launches the GUI
├── requirements.txt
├── ui/
│   └── interface.py         # PyQt6 main window
├── engine/
│   ├── detect.py            # Device detection (drives, HPA/DCO)
│   ├── wipe.py               # Sanitization engine (shred, hdparm, nvme-cli)
│   └── verify.py             # SHA-256 verification
├── certificate/
│   ├── generate.py           # PDF + JSON certificate generation
│   └── sign.py                # RSA-2048 signing/verification
└── database/
    └── db.py                 # SQLite wipe-log storage
```

## Two Environments You'll Use

**1. Your current laptop (Windows) — for development**
You can build and test the GUI, certificate generation, and database
here right now. Drive *detection* will work in a limited way (no
HPA/DCO, no drive type) since those require Linux tools.

**2. The TrustWipe Ubuntu USB — for the real thing**
Full device detection, the actual wipe commands, and HPA/DCO handling
only work when booted from the Ubuntu Live USB you already flashed,
since they depend on Linux tools (`lsblk`, `hdparm`, `nvme-cli`,
`shred`).

## Setup

```bash
pip install -r requirements.txt
python main.py
```

On Windows, this opens the TrustWipe GUI you can develop and tweak.
On Linux, it also gains full drive detection and the ability to
actually run wipe commands.

## Safety Notes — Read Before Touching `wipe.py`

- Every wipe function requires a `confirm_device` argument that must
  **exactly match** the target device path. This prevents wiping the
  wrong drive by accident.
- `dry_run=True` is the default everywhere. In dry-run mode, the code
  only **prints** the command it would run — it never touches a disk.
- Only set `dry_run=False` when:
  - You're booted into the real TrustWipe Linux environment (the USB), **and**
  - You're targeting a disposable/spare test drive, **never** your main laptop's drive.

## Current Status

- [x] Project structure
- [ ] GUI polish
- [ ] Device detection testing (on old laptop, via USB boot)
- [ ] Wipe engine testing (on a spare/disposable drive only)
- [ ] Certificate generation testing
- [ ] SIH presentation

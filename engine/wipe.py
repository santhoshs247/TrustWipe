"""
Data Sanitization Engine
Wraps system tools (shred, hdparm, nvme-cli) to perform secure erase.

SAFETY DESIGN:
- Every wipe function requires a `confirm_device` argument that must
  exactly match the target device path, to prevent accidental wipes
  of the wrong drive.
- `dry_run=True` by default — this only PRINTS the command that would
  run; it does not touch any disk. Only set dry_run=False once you are
  testing on a disposable drive inside the real TrustWipe Linux
  environment (never on your main laptop).
"""

import platform
import subprocess


class WipeError(Exception):
    """Raised when a wipe operation cannot proceed safely."""
    pass


def _run(cmd, dry_run):
    print(f"[wipe.py] Command: {' '.join(cmd)}")
    if dry_run:
        return {"dry_run": True, "command": " ".join(cmd)}

    result = subprocess.run(cmd, capture_output=True, text=True)
    return {
        "dry_run": False,
        "command": " ".join(cmd),
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def _check_confirmation(device, confirm_device):
    if confirm_device != device:
        raise WipeError(
            f"Confirmation mismatch: expected '{device}', got '{confirm_device}'. "
            "Aborting to prevent accidental data loss."
        )


def wipe_hdd(device, confirm_device, passes=3, dry_run=True):
    """
    Securely wipes an HDD using `shred`.
    NIST SP 800-88 'Clear' only requires 1 pass; using 3 by default
    for extra assurance on traditional spinning disks.
    """
    _check_confirmation(device, confirm_device)
    cmd = ["shred", "-n", str(passes), "-z", "-v", device]
    return _run(cmd, dry_run)


def wipe_ssd_sata(device, confirm_device, dry_run=True):
    """
    Sends an ATA Secure Erase command via hdparm to a SATA SSD.
    """
    _check_confirmation(device, confirm_device)
    set_pass_cmd = ["hdparm", "--user-master", "u", "--security-set-pass", "p", device]
    erase_cmd = ["hdparm", "--user-master", "u", "--security-erase", "p", device]

    return {
        "set_pass": _run(set_pass_cmd, dry_run),
        "erase": _run(erase_cmd, dry_run),
    }


def wipe_nvme(device, confirm_device, dry_run=True):
    """
    Sends a Format/Sanitize command to an NVMe SSD via nvme-cli.
    """
    _check_confirmation(device, confirm_device)
    cmd = ["nvme", "format", device, "--ses=1"]
    return _run(cmd, dry_run)


def wipe_drive(device, drive_type, confirm_device, dry_run=True):
    """
    Routes to the correct wipe method based on drive_type:
    'hdd', 'sata_ssd', or 'nvme'.
    """
    if platform.system() != "Linux":
        raise WipeError(
            "Wipe operations require the TrustWipe Linux environment "
            "(boot from the TrustWipe USB to run this for real)."
        )

    drive_type = drive_type.lower()
    if drive_type == "hdd":
        return wipe_hdd(device, confirm_device, dry_run=dry_run)
    elif drive_type == "sata_ssd":
        return wipe_ssd_sata(device, confirm_device, dry_run=dry_run)
    elif drive_type == "nvme":
        return wipe_nvme(device, confirm_device, dry_run=dry_run)
    else:
        raise WipeError(f"Unknown drive type: {drive_type}")

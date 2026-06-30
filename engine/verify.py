"""
Verification Engine
Generates SHA-256 hashes of drive contents and checks whether a drive
appears to be successfully wiped.

NOTE: For a real audit-grade verification, you should scan the ENTIRE
device, not just a sample — this can take a long time on large drives.
These functions read raw device files, so on Linux they require root
privileges.
"""

import hashlib


def hash_drive_sample(device_path, sample_bytes=1024 * 1024, block_size=4096):
    """
    Reads a sample from the start of the device and returns its SHA-256 hash.
    """
    sha256 = hashlib.sha256()
    read_bytes = 0
    try:
        with open(device_path, "rb") as f:
            while read_bytes < sample_bytes:
                chunk = f.read(block_size)
                if not chunk:
                    break
                sha256.update(chunk)
                read_bytes += len(chunk)
    except PermissionError:
        return {"error": "Permission denied. Run as root."}
    except FileNotFoundError:
        return {"error": f"Device not found: {device_path}"}

    return {"hash": sha256.hexdigest(), "bytes_read": read_bytes}


def is_wiped(device_path, sample_bytes=1024 * 1024):
    """
    Basic check: confirms the sampled region only contains zero bytes.
    A production version should scan the full device, not just a sample.
    """
    try:
        with open(device_path, "rb") as f:
            data = f.read(sample_bytes)
    except (PermissionError, FileNotFoundError) as e:
        return {"verified": False, "error": str(e)}

    all_zero = all(b == 0 for b in data)
    return {"verified": all_zero, "bytes_checked": len(data)}

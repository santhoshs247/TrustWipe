"""
Device Detection Module
Detects connected storage devices and their properties.

On Linux (the real TrustWipe environment), this uses `lsblk` for full
detail. On other OSes (e.g. while you're developing on Windows), it
falls back to a generic psutil-based listing so you can still build
and test the GUI.
"""

import json
import platform
import subprocess

import psutil


def list_drives():
    """
    Returns a list of dicts describing connected storage devices.
    """
    if platform.system() == "Linux":
        return _list_drives_linux()
    return _list_drives_generic()


def _list_drives_generic():
    """Fallback drive listing for non-Linux dev environments (e.g. Windows)."""
    drives = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except (PermissionError, FileNotFoundError):
            continue
        drives.append({
            "device": part.device,
            "type": "unknown (full detection requires Linux)",
            "size": f"{round(usage.total / (1024 ** 3), 2)} GB",
            "model": "N/A",
        })
    return drives


def _list_drives_linux():
    """Full drive listing using lsblk (Linux only)."""
    drives = []
    try:
        result = subprocess.run(
            ["lsblk", "-J", "-O"],
            capture_output=True, text=True, check=True
        )
        data = json.loads(result.stdout)
        for dev in data.get("blockdevices", []):
            drives.append({
                "device": f"/dev/{dev.get('name')}",
                "size": dev.get("size"),
                "type": dev.get("tran", "unknown"),   # e.g. sata, nvme, usb
                "model": dev.get("model", "Unknown"),
                "rotational": dev.get("rota"),         # "1" = HDD, "0" = SSD
            })
    except Exception as e:
        print(f"[detect.py] lsblk failed: {e}")
    return drives


def detect_hidden_areas(device):
    """
    Detects HPA/DCO on a given device using hdparm.
    Linux only. Requires root privileges.
    """
    if platform.system() != "Linux":
        return {"note": "HPA/DCO detection is only supported on Linux"}

    info = {}
    try:
        result = subprocess.run(["hdparm", "-N", device], capture_output=True, text=True)
        info["hpa_raw"] = result.stdout
    except Exception as e:
        info["hpa_raw"] = f"Error: {e}"
    return info

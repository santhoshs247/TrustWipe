"""
Certificate Generation Module
Builds, signs, and saves wipe certificates in both PDF and JSON formats.
"""

import json
import uuid
from datetime import datetime, timezone

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from certificate.sign import sign_data


def build_certificate_data(device_info, wipe_method, verification_result):
    return {
        "certificate_id": str(uuid.uuid4()),
        "device": device_info,
        "wipe_method": wipe_method,
        "verification": verification_result,
        "standard": "NIST SP 800-88",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def sign_certificate(cert_data: dict, private_key):
    """Signs the certificate's JSON payload and attaches the signature (hex)."""
    payload = json.dumps(cert_data, sort_keys=True).encode("utf-8")
    signature = sign_data(private_key, payload)
    cert_data["signature"] = signature.hex()
    return cert_data


def save_json_certificate(cert_data: dict, output_path="certificate.json"):
    with open(output_path, "w") as f:
        json.dump(cert_data, f, indent=4)


def save_pdf_certificate(cert_data: dict, output_path="certificate.pdf"):
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, height - 60, "TrustWipe — Data Sanitization Certificate")

    c.setFont("Helvetica", 11)
    y = height - 110
    line_height = 20

    fields = [
        ("Certificate ID", cert_data.get("certificate_id")),
        ("Device", cert_data.get("device", {}).get("device", "N/A")),
        ("Device Model", cert_data.get("device", {}).get("model", "N/A")),
        ("Wipe Method", cert_data.get("wipe_method")),
        ("Verification Status", "PASSED" if cert_data.get("verification", {}).get("verified") else "FAILED"),
        ("Standard", cert_data.get("standard")),
        ("Timestamp (UTC)", cert_data.get("timestamp")),
    ]

    for label, value in fields:
        c.drawString(60, y, f"{label}: {value}")
        y -= line_height

    y -= 10
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(60, y, "Digital Signature (RSA-2048, truncated):")
    y -= 14
    sig = cert_data.get("signature", "")
    c.drawString(60, y, sig[:90] + ("..." if len(sig) > 90 else ""))

    c.showPage()
    c.save()

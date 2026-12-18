import base64
import io
import logging
from PIL import Image, PngImagePlugin
from fastapi.testclient import TestClient

from app.engines import shield_session


def _get_token(client: TestClient) -> str:
    return client.get("/api/shield/token").json()["token"]


def _make_minimal_pdf(text: str) -> bytes:
    # Valid minimal single-page PDF 1.4 with selectable text
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objs = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n",
        f"4 0 obj << /Length {len(stream)} >> stream\n".encode("ascii") + stream + b"\nendstream endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
    ]
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offsets = []
    for o in objs:
        offsets.append(out.tell())
        out.write(o)
    xref_pos = out.tell()
    out.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        out.write(f"{off:010d} 00000 n \n".encode("ascii"))
    out.write(f"trailer << /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))
    return out.getvalue()


def test_pdf_extraction_and_canary_isolation(test_client: TestClient, caplog):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)
    canary = "CANARY_PDF_SECRET_5544"
    pdf_bytes = _make_minimal_pdf(f"Internship fee required {canary}")

    with caplog.at_level(logging.DEBUG):
        res = test_client.post(
            "/api/shield/extract-pdf",
            files={"file": ("offer.pdf", pdf_bytes, "application/pdf")},
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )
    assert res.status_code == 200
    data = res.json()
    assert data["page_count"] == 1
    assert canary in data["extracted_text"]
    assert canary not in caplog.text
    assert test_client.get("/api/content").json() == []


def test_rejects_invalid_pdf_and_corrupt_image(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)

    bad_pdf = test_client.post(
        "/api/shield/extract-pdf",
        files={"file": ("fake.pdf", b"NOT_A_PDF", "application/pdf")},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert bad_pdf.status_code == 400

    bad_img = test_client.post(
        "/api/shield/inspect-image",
        files={"file": ("bad.png", b"\x89PNG\r\n\x1a\nCORRUPT", "image/png")},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert bad_img.status_code == 400


def test_image_metadata_category_warning_and_strip(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)

    img = Image.new("RGB", (200, 100), color=(20, 30, 40))
    meta = PngImagePlugin.PngInfo()
    meta.add_text("Software", "CanaryPhoneCam 1.0")
    meta.add_text("GPSLocation", "13.0827, 80.2707")
    buf = io.BytesIO()
    img.save(buf, format="PNG", pnginfo=meta)

    res = test_client.post(
        "/api/shield/inspect-image",
        files={"file": ("shot.png", buf.getvalue(), "image/png")},
        data={"strip_metadata": "true"},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["has_software_metadata"] is True
    assert body["has_gps_metadata"] is True
    # Never expose raw GPS coordinates or software string in response
    assert "80.2707" not in res.text
    assert "CanaryPhoneCam" not in res.text
    assert body["cleaned_image_data_url"].startswith("data:image/png;base64,")

    # Verify stripped copy has zero metadata
    clean_raw = base64.b64decode(body["cleaned_image_data_url"].split(",", 1)[1])
    with Image.open(io.BytesIO(clean_raw)) as cleaned:
        assert "Software" not in cleaned.info
        assert "GPSLocation" not in cleaned.info

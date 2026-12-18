"""In-memory PDF extraction and image metadata inspection for SIM Shield (zero temp files)."""

import base64
import io
from fastapi import HTTPException
from PIL import ExifTags, Image
from pypdf import PdfReader

MAX_ATTACHMENT_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_PDF_PAGES = 20
MAX_IMAGE_PIXELS = 12_000_000  # 12 megapixels
MAX_EXTRACTED_CHARS = 20000

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
PDF_MAGIC = b"%PDF-"


def extract_pdf_in_memory(raw_bytes: bytes) -> dict:
    if len(raw_bytes) == 0 or len(raw_bytes) > MAX_ATTACHMENT_BYTES:
        raise HTTPException(status_code=413, detail="PDF exceeds 5 MB limit or is empty.")
    if not raw_bytes.startswith(PDF_MAGIC):
        raise HTTPException(status_code=400, detail="Invalid PDF file signature.")

    buf = io.BytesIO(raw_bytes)
    try:
        reader = PdfReader(buf, strict=False)
        if reader.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Encrypted or password-protected PDFs are not supported.",
            )
        page_count = len(reader.pages)
        if page_count > MAX_PDF_PAGES:
            raise HTTPException(
                status_code=400,
                detail=f"PDF has {page_count} pages, exceeding the {MAX_PDF_PAGES}-page limit.",
            )

        pages_out: list[str] = []
        for idx, page in enumerate(reader.pages, start=1):
            txt = (page.extract_text() or "").strip()
            if txt:
                pages_out.append(f"[Page {idx}]\n{txt}")

        combined = "\n\n".join(pages_out)
        truncated = len(combined) > MAX_EXTRACTED_CHARS
        if truncated:
            combined = combined[:MAX_EXTRACTED_CHARS]

        is_scanned = len(combined.strip()) == 0
        return {
            "page_count": page_count,
            "extracted_text": combined,
            "is_scanned_or_empty": is_scanned,
            "truncated": truncated,
            "limitation": (
                "No selectable text found; this appears to be an image-only/scanned PDF. Scanned PDF OCR is not supported here."
                if is_scanned
                else "Extracted text from PDF without executing scripts or loading external resources."
            ),
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Could not parse PDF safely.")
    finally:
        buf.close()
        del raw_bytes


def inspect_image_in_memory(raw_bytes: bytes, strip_metadata: bool = False) -> dict:
    if len(raw_bytes) == 0 or len(raw_bytes) > MAX_ATTACHMENT_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds 5 MB limit or is empty.")

    is_png = raw_bytes.startswith(PNG_MAGIC)
    is_jpeg = raw_bytes.startswith(JPEG_MAGIC)
    if not (is_png or is_jpeg):
        raise HTTPException(status_code=400, detail="Unsupported image signature. Only PNG and JPEG are allowed.")

    buf = io.BytesIO(raw_bytes)
    out_buf = None
    try:
        with Image.open(buf) as img:
            img.verify()
        buf.seek(0)
        with Image.open(buf) as img:
            width, height = img.size
            if width * height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Image resolution ({width}x{height}) exceeds the 12-megapixel limit.",
                )

            has_gps = False
            has_device = False
            has_timestamp = False
            has_software = False

            exif = img.getexif()
            if exif:
                for tag_id in exif.keys():
                    tag_name = str(ExifTags.TAGS.get(tag_id, tag_id)).lower()
                    if "gps" in tag_name:
                        has_gps = True
                    elif any(k in tag_name for k in ("make", "model", "camera", "lens", "serial", "body")):
                        has_device = True
                    elif "date" in tag_name or "time" in tag_name:
                        has_timestamp = True
                    elif "software" in tag_name or "artist" in tag_name:
                        has_software = True

            # Check PNG text chunks
            for k in (img.info or {}).keys():
                kl = str(k).lower()
                if "software" in kl or "creator" in kl:
                    has_software = True
                if "time" in kl or "date" in kl:
                    has_timestamp = True
                if "gps" in kl or "location" in kl:
                    has_gps = True

            warnings: list[str] = []
            if has_gps:
                warnings.append("GPS/location metadata category detected (coordinates hidden for privacy).")
            if has_device:
                warnings.append("Device/camera identifier metadata category detected.")
            if has_timestamp:
                warnings.append("Capture timestamp metadata detected.")
            if has_software:
                warnings.append("Software/editor metadata detected.")

            clean_data_url: str | None = None
            if strip_metadata:
                out_buf = io.BytesIO()
                fmt = "PNG" if is_png else "JPEG"
                clean_img = Image.new(img.mode if img.mode in ("RGB", "RGBA", "L") else "RGB", img.size)
                clean_img.paste(img.convert(clean_img.mode))
                clean_img.save(out_buf, format=fmt)
                b64 = base64.b64encode(out_buf.getvalue()).decode("ascii")
                mime = "image/png" if is_png else "image/jpeg"
                clean_data_url = f"data:{mime};base64,{b64}"

            return {
                "width": width,
                "height": height,
                "format": "PNG" if is_png else "JPEG",
                "has_gps_metadata": has_gps,
                "has_device_metadata": has_device,
                "has_timestamp_metadata": has_timestamp,
                "has_software_metadata": has_software,
                "metadata_warnings": warnings,
                "cleaned_image_data_url": clean_data_url,
            }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Corrupt or unreadable image file.")
    finally:
        if out_buf is not None:
            out_buf.close()
        buf.close()
        del raw_bytes

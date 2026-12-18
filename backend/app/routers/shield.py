"""Dedicated privacy-isolated API router for SIM Shield.

Strictly isolated from standard database, vector index, and chat services.
"""

import asyncio
from fastapi import APIRouter, File, Form, HTTPException, Request, Response, UploadFile

from app.engines.shield import run_contextual_safety_analysis
from app.engines.shield.attachment_inspector import (
    MAX_ATTACHMENT_BYTES,
    extract_pdf_in_memory,
    inspect_image_in_memory,
)
from app.engines.shield.llm_context import ShieldAllowlistContext
from app.engines.shield.llm_explainer import generate_shield_explanation
from app.engines.shield_session import (
    MAX_REQUEST_BYTES,
    SHIELD_SEMAPHORE,
    apply_shield_security_headers,
    enforce_rate_limit,
    issue_shield_token,
    validate_host_and_origin,
    validate_shield_csrf,
)
from app.schemas_shield import (
    ShieldAnalyzeRequest,
    ShieldAnalyzeResponse,
    ShieldExplainResponse,
    ShieldImageInspectResponse,
    ShieldPdfExtractResponse,
    ShieldStatusResponse,
    ShieldTokenResponse,
)

router = APIRouter(prefix="/api/shield", tags=["shield"])


@router.get("/status", response_model=ShieldStatusResponse)
async def shield_status(request: Request, response: Response):
    validate_host_and_origin(request, require_origin=False)
    apply_shield_security_headers(response)
    return ShieldStatusResponse()


@router.get("/token", response_model=ShieldTokenResponse)
async def shield_token(request: Request, response: Response):
    validate_host_and_origin(request, require_origin=False)
    enforce_rate_limit(request)
    apply_shield_security_headers(response)
    token, ttl = issue_shield_token()
    return ShieldTokenResponse(token=token, ttl_seconds=ttl)


@router.post("/analyze", response_model=ShieldAnalyzeResponse)
async def shield_analyze(request: Request, response: Response):
    validate_host_and_origin(request, require_origin=True)
    enforce_rate_limit(request)
    validate_shield_csrf(request)
    apply_shield_security_headers(response)

    content_type = (request.headers.get("content-type") or "").lower()
    if "application/json" not in content_type:
        raise HTTPException(status_code=415, detail="Unsupported content type.")

    raw_body = await request.body()
    if len(raw_body) == 0 or len(raw_body) > MAX_REQUEST_BYTES:
        raise HTTPException(status_code=413, detail="Request payload exceeds size limits.")

    if b'"provider"' in raw_body and b'"cloud"' in raw_body:
        raise HTTPException(
            status_code=403,
            detail="SIM Shield is strictly local-only. Cloud providers are never permitted.",
        )

    try:
        payload = ShieldAnalyzeRequest.model_validate_json(raw_body)
    except Exception:
        raise HTTPException(status_code=422, detail="Invalid privacy analysis payload.")
    finally:
        del raw_body

    async with SHIELD_SEMAPHORE:
        try:
            result = await asyncio.wait_for(
                asyncio.to_thread(
                    run_contextual_safety_analysis,
                    payload.text,
                    payload.include_masked_text,
                ),
                timeout=10.0,
            )
            return ShieldAnalyzeResponse(**result)
        except asyncio.TimeoutError:
            raise HTTPException(status_code=504, detail="Privacy analysis timed out.")
        except Exception:
            raise HTTPException(status_code=500, detail="Privacy analysis failed safely.")
        finally:
            del payload


@router.post("/explain", response_model=ShieldExplainResponse)
async def shield_explain(request: Request, response: Response):
    validate_host_and_origin(request, require_origin=True)
    enforce_rate_limit(request)
    validate_shield_csrf(request)
    apply_shield_security_headers(response)

    content_type = (request.headers.get("content-type") or "").lower()
    if "application/json" not in content_type:
        raise HTTPException(status_code=415, detail="Unsupported content type.")

    raw_body = await request.body()
    if len(raw_body) == 0 or len(raw_body) > 8192:
        raise HTTPException(status_code=413, detail="Explanation payload exceeds size limits.")

    if b'"provider"' in raw_body and b'"cloud"' in raw_body:
        raise HTTPException(
            status_code=403,
            detail="SIM Shield is strictly local-only. Cloud providers are never permitted.",
        )

    try:
        ctx = ShieldAllowlistContext.model_validate_json(raw_body)
    except Exception:
        raise HTTPException(status_code=422, detail="Invalid allowlisted explanation context.")
    finally:
        del raw_body

    async with SHIELD_SEMAPHORE:
        try:
            result = await asyncio.wait_for(generate_shield_explanation(ctx), timeout=115.0)
            return ShieldExplainResponse(**result)
        except asyncio.TimeoutError:
            raise HTTPException(status_code=504, detail="Local AI explanation timed out.")
        except Exception:
            raise HTTPException(status_code=500, detail="Local AI explanation failed safely.")


@router.post("/extract-pdf", response_model=ShieldPdfExtractResponse)
async def shield_extract_pdf(
    request: Request,
    response: Response,
    file: UploadFile = File(...),
):
    validate_host_and_origin(request, require_origin=True)
    enforce_rate_limit(request)
    validate_shield_csrf(request)
    apply_shield_security_headers(response)

    raw = await file.read(MAX_ATTACHMENT_BYTES + 1)
    if len(raw) > MAX_ATTACHMENT_BYTES:
        raise HTTPException(status_code=413, detail="PDF exceeds 5 MB limit.")

    async with SHIELD_SEMAPHORE:
        try:
            res = await asyncio.wait_for(asyncio.to_thread(extract_pdf_in_memory, raw), timeout=10.0)
            return ShieldPdfExtractResponse(**res)
        finally:
            del raw


@router.post("/inspect-image", response_model=ShieldImageInspectResponse)
async def shield_inspect_image(
    request: Request,
    response: Response,
    file: UploadFile = File(...),
    strip_metadata: bool = Form(default=False),
):
    validate_host_and_origin(request, require_origin=True)
    enforce_rate_limit(request)
    validate_shield_csrf(request)
    apply_shield_security_headers(response)

    raw = await file.read(MAX_ATTACHMENT_BYTES + 1)
    if len(raw) > MAX_ATTACHMENT_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds 5 MB limit.")

    async with SHIELD_SEMAPHORE:
        try:
            res = await asyncio.wait_for(
                asyncio.to_thread(inspect_image_in_memory, raw, strip_metadata),
                timeout=10.0,
            )
            return ShieldImageInspectResponse(**res)
        finally:
            del raw

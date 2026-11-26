from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .blockchain import BlockchainLedger, POW_DIFFICULTY, utc_now_iso
from .crypto_service import CryptoService
from .models import (
    ActivateLicenseRequest,
    IssueLicenseRequest,
    RevokeLicenseRequest,
    TamperRequest,
    VerifyLicenseRequest,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"


def create_app(data_dir: Path | None = None, seed_demo_data: bool = True) -> FastAPI:
    resolved_data_dir = data_dir or DATA_DIR
    crypto = CryptoService(resolved_data_dir / "keys")
    ledger = BlockchainLedger(
        data_dir=resolved_data_dir,
        crypto=crypto,
        seed_demo_data=seed_demo_data,
    )

    app = FastAPI(
        title="ChainGuard License API",
        version="1.0.0",
        description="Blockchain-backed anti-crack software licensing & Ed25519 verification engine.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.crypto = crypto
    app.state.ledger = ledger

    def sign_envelope(payload: dict[str, Any]) -> dict[str, Any]:
        payload_with_time = {**payload, "server_time": utc_now_iso()}
        return {
            "payload": payload_with_time,
            "response_signature": crypto.sign_dict(payload_with_time),
            "public_key_hex": crypto.public_key_hex,
        }

    @app.get("/api/health")
    def get_health() -> dict[str, Any]:
        chain_valid, errors = ledger.validate_chain()
        return {
            "status": "ok" if chain_valid else "tampered",
            "chain_valid": chain_valid,
            "block_count": len(ledger.blocks),
            "difficulty": POW_DIFFICULTY,
            "public_key_hex": crypto.public_key_hex,
            "public_key_pem": crypto.public_key_pem,
            "errors": errors,
        }

    @app.get("/api/stats")
    def get_stats() -> dict[str, Any]:
        chain_valid, errors = ledger.validate_chain()
        licenses = list(ledger.replay_licenses().values())
        active_count = sum(1 for item in licenses if item["status"] == "ACTIVE")
        issued_count = sum(1 for item in licenses if item["status"] == "ISSUED")
        revoked_count = sum(1 for item in licenses if item["status"] == "REVOKED")
        blocked_attempts = sum(
            1 for evt in ledger.audit_events if evt.get("outcome") == "BLOCKED"
        )
        recent_blocks = list(reversed(ledger.blocks[1:]))[:8]
        return {
            "chain_valid": chain_valid,
            "block_count": len(ledger.blocks),
            "total_licenses": len(licenses),
            "active_licenses": active_count,
            "issued_licenses": issued_count,
            "revoked_licenses": revoked_count,
            "blocked_attempts": blocked_attempts,
            "public_key_hex": crypto.public_key_hex,
            "recent_blocks": recent_blocks,
            "errors": errors,
        }

    @app.get("/api/licenses")
    def list_licenses() -> dict[str, Any]:
        chain_valid, errors = ledger.validate_chain()
        items = list(ledger.replay_licenses().values())
        items.sort(key=lambda x: x["issued_block"], reverse=True)
        return {
            "chain_valid": chain_valid,
            "count": len(items),
            "licenses": items,
            "errors": errors,
        }

    @app.post("/api/licenses/issue")
    def issue_license(req: IssueLicenseRequest) -> dict[str, Any]:
        try:
            block, elapsed_ms = ledger.issue_license(
                holder_name=req.holder_name,
                holder_email=req.holder_email,
                product=req.product,
            )
            return {
                "success": True,
                "license_key": block["payload"]["license_key"],
                "block_index": block["index"],
                "block_hash": block["hash"],
                "signature": block["signature"],
                "mining_ms": elapsed_ms,
                "block": block,
            }
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.post("/api/licenses/revoke")
    def revoke_license(req: RevokeLicenseRequest) -> dict[str, Any]:
        try:
            block, elapsed_ms = ledger.revoke_license(
                license_key=req.license_key,
                reason=req.reason,
            )
            return {
                "success": True,
                "license_key": block["payload"]["license_key"],
                "status": "REVOKED",
                "block_index": block["index"],
                "block_hash": block["hash"],
                "mining_ms": elapsed_ms,
            }
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="License key not found") from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.post("/api/activate")
    def activate_license(req: ActivateLicenseRequest) -> JSONResponse:
        result = ledger.activate_license(
            license_key=req.license_key,
            device_hash=req.device_hash,
            device_label=req.device_label,
        )
        if req.client_nonce:
            result["client_nonce"] = req.client_nonce
        envelope = sign_envelope(result)
        status_code = 200 if result["valid"] else 403
        return JSONResponse(status_code=status_code, content=envelope)

    @app.post("/api/verify")
    def verify_license(req: VerifyLicenseRequest) -> JSONResponse:
        result = ledger.verify_license(
            license_key=req.license_key,
            device_hash=req.device_hash,
        )
        result["client_nonce"] = req.client_nonce
        envelope = sign_envelope(result)
        status_code = 200 if result["valid"] else 403
        return JSONResponse(status_code=status_code, content=envelope)

    @app.get("/api/chain")
    def get_chain() -> dict[str, Any]:
        chain_valid, errors = ledger.validate_chain()
        error_map = {e["block_index"]: e["reasons"] for e in errors}
        enriched_blocks = []
        for b in ledger.blocks:
            idx = b["index"]
            enriched_blocks.append(
                {
                    **b,
                    "is_valid": idx not in error_map,
                    "validation_errors": error_map.get(idx, []),
                }
            )
        return {
            "chain_valid": chain_valid,
            "difficulty": POW_DIFFICULTY,
            "block_count": len(enriched_blocks),
            "broken_blocks": list(error_map.keys()),
            "errors": errors,
            "public_key_hex": crypto.public_key_hex,
            "blocks": enriched_blocks,
        }

    @app.post("/api/attack/tamper")
    def tamper_ledger(req: TamperRequest) -> dict[str, Any]:
        try:
            return ledger.tamper_block(
                block_index=req.block_index,
                tampered_reason=req.tampered_reason,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/attack/restore")
    def restore_ledger() -> dict[str, Any]:
        return ledger.restore_clean_ledger()

    @app.get("/api/audit-events")
    def get_audit_events() -> dict[str, Any]:
        return {
            "count": len(ledger.audit_events),
            "events": ledger.audit_events,
        }

    # Serve built React SPA if frontend/dist exists
    if FRONTEND_DIST.exists():
        assets_dir = FRONTEND_DIST / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

        @app.get("/{full_path:path}")
        def serve_spa(full_path: str) -> FileResponse:
            target = FRONTEND_DIST / full_path
            if full_path and target.exists() and target.is_file():
                return FileResponse(target)
            return FileResponse(FRONTEND_DIST / "index.html")

    return app


app = create_app()

from __future__ import annotations

import copy
import json
import secrets
import shutil
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .crypto_service import CryptoService, canonical_json_bytes, sha256_hex

POW_DIFFICULTY = 3
POW_PREFIX = "0" * POW_DIFFICULTY


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_license_key() -> str:
    parts = [secrets.token_hex(2).upper() for _ in range(3)]
    return f"CG-{parts[0]}-{parts[1]}-{parts[2]}"


class BlockchainLedger:
    """Persistent SHA-256 hash-chained & Ed25519-signed software license ledger."""

    def __init__(
        self,
        data_dir: Path,
        crypto: CryptoService,
        seed_demo_data: bool = True,
    ) -> None:
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.ledger_path = self.data_dir / "ledger.json"
        self.backup_path = self.data_dir / "ledger_clean_backup.json"
        self.audit_path = self.data_dir / "audit_events.json"
        self.crypto = crypto
        self._lock = threading.RLock()

        self.blocks: list[dict[str, Any]] = []
        self.audit_events: list[dict[str, Any]] = []

        self._load_audit_events()
        if self.ledger_path.exists():
            self._load_ledger()
        else:
            self._init_genesis_chain(seed_demo_data=seed_demo_data)

    def _load_ledger(self) -> None:
        raw = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        self.blocks = raw.get("blocks", [])
        if not self.backup_path.exists() and self.validate_chain()[0]:
            shutil.copyfile(self.ledger_path, self.backup_path)

    def _save_ledger(self, update_backup: bool = True) -> None:
        payload = {
            "version": "1.0",
            "difficulty": POW_DIFFICULTY,
            "public_key_hex": self.crypto.public_key_hex,
            "blocks": self.blocks,
        }
        self.ledger_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        if update_backup:
            shutil.copyfile(self.ledger_path, self.backup_path)

    def _load_audit_events(self) -> None:
        if self.audit_path.exists():
            try:
                self.audit_events = json.loads(
                    self.audit_path.read_text(encoding="utf-8")
                )
            except json.JSONDecodeError:
                self.audit_events = []
        else:
            self.audit_events = []

    def record_audit_event(
        self,
        event_type: str,
        outcome: str,
        license_key: str,
        device_hash: str | None,
        detail: str,
    ) -> None:
        with self._lock:
            self.audit_events.insert(
                0,
                {
                    "id": secrets.token_hex(4),
                    "timestamp": utc_now_iso(),
                    "event_type": event_type,
                    "outcome": outcome,
                    "license_key": license_key,
                    "device_hash": device_hash,
                    "detail": detail,
                },
            )
            self.audit_events = self.audit_events[:100]
            self.audit_path.write_text(
                json.dumps(self.audit_events, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )

    @staticmethod
    def compute_block_hash(block_without_hash: dict[str, Any]) -> str:
        header = {
            "index": block_without_hash["index"],
            "timestamp": block_without_hash["timestamp"],
            "tx_type": block_without_hash["tx_type"],
            "payload": block_without_hash["payload"],
            "signature": block_without_hash["signature"],
            "prev_hash": block_without_hash["prev_hash"],
            "nonce": block_without_hash["nonce"],
        }
        return sha256_hex(canonical_json_bytes(header))

    def _mine_and_append(
        self,
        tx_type: str,
        payload: dict[str, Any],
        sign: bool = True,
    ) -> tuple[dict[str, Any], float]:
        t0 = time.perf_counter()
        index = len(self.blocks)
        prev_hash = self.blocks[-1]["hash"] if self.blocks else "0" * 64
        timestamp = utc_now_iso()

        signable = {"tx_type": tx_type, "payload": payload}
        signature = self.crypto.sign_dict(signable) if sign else "GENESIS_NO_SIG"

        nonce = 0
        block_candidate: dict[str, Any] = {
            "index": index,
            "timestamp": timestamp,
            "tx_type": tx_type,
            "payload": payload,
            "signature": signature,
            "prev_hash": prev_hash,
            "nonce": nonce,
        }
        while True:
            block_candidate["nonce"] = nonce
            digest = self.compute_block_hash(block_candidate)
            if digest.startswith(POW_PREFIX):
                block_candidate["hash"] = digest
                break
            nonce += 1

        self.blocks.append(block_candidate)
        self._save_ledger(update_backup=True)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return block_candidate, elapsed_ms

    def _init_genesis_chain(self, seed_demo_data: bool = True) -> None:
        with self._lock:
            self.blocks = []
            self._mine_and_append(
                tx_type="GENESIS",
                payload={
                    "authority": "ChainGuard License Authority",
                    "course": "Keamanan Informasi A - Pertemuan 15",
                    "author": "Iqsan Nuryadi",
                    "public_key_hex": self.crypto.public_key_hex,
                },
                sign=False,
            )

            if seed_demo_data:
                # 1) Dina Kartika — Issued then Activated on Demo Device-A
                demo_device_a = sha256_hex("DEMO-LAPTOP-DINA|Windows|AMD64|001122334455")
                self._mine_and_append(
                    "LICENSE_ISSUED",
                    {
                        "license_key": "CG-9F4A-2C8E-7B1D",
                        "product": "SecureNote Vault Pro",
                        "holder_name": "Dina Kartika",
                        "holder_email": "dina.kartika@example.com",
                        "device_hash": None,
                        "reason": "Initial demo issuance",
                    },
                )
                self._mine_and_append(
                    "LICENSE_ACTIVATED",
                    {
                        "license_key": "CG-9F4A-2C8E-7B1D",
                        "product": "SecureNote Vault Pro",
                        "holder_name": "Dina Kartika",
                        "device_hash": demo_device_a,
                        "device_label": "Demo-Laptop-Dina",
                        "reason": "Hardware node-lock binding",
                    },
                )

                # 2) Budi Santoso — Issued (Unbound, ready for user activation in SecureNote Vault)
                self._mine_and_append(
                    "LICENSE_ISSUED",
                    {
                        "license_key": "CG-3C11-8B50-9E02",
                        "product": "SecureNote Vault Pro",
                        "holder_name": "Budi Santoso",
                        "holder_email": "budi.santoso@example.com",
                        "device_hash": None,
                        "reason": "Ready for SecureNote Vault client activation",
                    },
                )

                # 3) Leaked Key — Issued, Activated, then Revoked
                demo_device_leaked = sha256_hex("LEAKED-PC-99|Linux|x86_64|aabbccddeeff")
                self._mine_and_append(
                    "LICENSE_ISSUED",
                    {
                        "license_key": "CG-8A77-4F02-1D44",
                        "product": "SecureNote Vault Pro",
                        "holder_name": "Forum Piracy Sample",
                        "holder_email": "leaked@piracy-sample.test",
                        "device_hash": None,
                        "reason": "Initial issuance",
                    },
                )
                self._mine_and_append(
                    "LICENSE_ACTIVATED",
                    {
                        "license_key": "CG-8A77-4F02-1D44",
                        "product": "SecureNote Vault Pro",
                        "holder_name": "Forum Piracy Sample",
                        "device_hash": demo_device_leaked,
                        "device_label": "Piracy-Test-Node",
                        "reason": "Activated before leak detection",
                    },
                )
                self._mine_and_append(
                    "LICENSE_REVOKED",
                    {
                        "license_key": "CG-8A77-4F02-1D44",
                        "product": "SecureNote Vault Pro",
                        "holder_name": "Forum Piracy Sample",
                        "device_hash": demo_device_leaked,
                        "reason": "Key leaked publicly on piracy forum",
                    },
                )

    def validate_chain(self) -> tuple[bool, list[dict[str, Any]]]:
        """Verifies every block's SHA-256 hash, PoW difficulty, prev_hash pointer, and Ed25519 signature."""
        with self._lock:
            errors: list[dict[str, Any]] = []
            if not self.blocks:
                return False, [{"block_index": 0, "reason": "Empty ledger"}]

            for idx, block in enumerate(self.blocks):
                block_issues: list[str] = []

                if block.get("index") != idx:
                    block_issues.append(f"Expected index {idx}, got {block.get('index')}")

                recomputed = self.compute_block_hash(block)
                if recomputed != block.get("hash"):
                    block_issues.append("SHA-256 block hash mismatch (data tampered)")

                if not str(block.get("hash", "")).startswith(POW_PREFIX):
                    block_issues.append(f"PoW target '{POW_PREFIX}' not satisfied")

                if idx == 0:
                    if block.get("prev_hash") != "0" * 64:
                        block_issues.append("Invalid genesis prev_hash")
                else:
                    expected_prev = self.blocks[idx - 1].get("hash")
                    if block.get("prev_hash") != expected_prev:
                        block_issues.append(
                            "Broken prev_hash link to previous block"
                        )

                    signable = {
                        "tx_type": block.get("tx_type"),
                        "payload": block.get("payload"),
                    }
                    if not self.crypto.verify_dict(signable, str(block.get("signature", ""))):
                        block_issues.append("Ed25519 digital signature verification failed")

                if block_issues:
                    errors.append({"block_index": idx, "reasons": block_issues})

            return len(errors) == 0, errors

    def replay_licenses(self) -> dict[str, dict[str, Any]]:
        """Derives current state of all licenses strictly by replaying ledger blocks 1..N."""
        with self._lock:
            licenses: dict[str, dict[str, Any]] = {}
            for block in self.blocks:
                tx_type = block.get("tx_type")
                payload = block.get("payload", {})
                key = payload.get("license_key")
                if not key:
                    continue

                if tx_type == "LICENSE_ISSUED":
                    licenses[key] = {
                        "license_key": key,
                        "product": payload.get("product", "SecureNote Vault Pro"),
                        "holder_name": payload.get("holder_name", "Unknown"),
                        "holder_email": payload.get("holder_email", ""),
                        "status": "ISSUED",
                        "device_hash": None,
                        "device_label": None,
                        "issued_at": block["timestamp"],
                        "activated_at": None,
                        "revoked_at": None,
                        "revoke_reason": None,
                        "issued_block": block["index"],
                        "activated_block": None,
                        "revoked_block": None,
                        "latest_signature": block["signature"],
                        "history": [
                            {
                                "block_index": block["index"],
                                "tx_type": tx_type,
                                "timestamp": block["timestamp"],
                                "block_hash": block["hash"],
                            }
                        ],
                    }
                elif tx_type == "LICENSE_ACTIVATED" and key in licenses:
                    lic = licenses[key]
                    if lic["status"] != "REVOKED":
                        lic["status"] = "ACTIVE"
                        lic["device_hash"] = payload.get("device_hash")
                        lic["device_label"] = payload.get("device_label") or "Bound Device"
                        lic["activated_at"] = block["timestamp"]
                        lic["activated_block"] = block["index"]
                        lic["latest_signature"] = block["signature"]
                        lic["history"].append(
                            {
                                "block_index": block["index"],
                                "tx_type": tx_type,
                                "timestamp": block["timestamp"],
                                "block_hash": block["hash"],
                            }
                        )
                elif tx_type == "LICENSE_REVOKED" and key in licenses:
                    lic = licenses[key]
                    lic["status"] = "REVOKED"
                    lic["revoked_at"] = block["timestamp"]
                    lic["revoked_block"] = block["index"]
                    lic["revoke_reason"] = payload.get("reason", "Revoked by vendor")
                    lic["latest_signature"] = block["signature"]
                    lic["history"].append(
                        {
                            "block_index": block["index"],
                            "tx_type": tx_type,
                            "timestamp": block["timestamp"],
                            "block_hash": block["hash"],
                        }
                    )
            return licenses

    def issue_license(
        self,
        holder_name: str,
        holder_email: str,
        product: str,
    ) -> tuple[dict[str, Any], float]:
        with self._lock:
            is_valid, _ = self.validate_chain()
            if not is_valid:
                raise ValueError("CHAIN_CORRUPTED: Cannot issue license on tampered ledger")

            existing = self.replay_licenses()
            key = generate_license_key()
            while key in existing:
                key = generate_license_key()

            block, elapsed_ms = self._mine_and_append(
                "LICENSE_ISSUED",
                {
                    "license_key": key,
                    "product": product.strip(),
                    "holder_name": holder_name.strip(),
                    "holder_email": holder_email.strip(),
                    "device_hash": None,
                    "reason": "Issued via Vendor Portal",
                },
            )
            self.record_audit_event(
                "ISSUE",
                "SUCCESS",
                key,
                None,
                f"Issued to {holder_name} ({product}) in Block #{block['index']}",
            )
            return block, elapsed_ms

    def revoke_license(
        self,
        license_key: str,
        reason: str,
    ) -> tuple[dict[str, Any], float]:
        with self._lock:
            is_valid, _ = self.validate_chain()
            if not is_valid:
                raise ValueError("CHAIN_CORRUPTED: Cannot revoke license on tampered ledger")

            key = license_key.strip().upper()
            licenses = self.replay_licenses()
            if key not in licenses:
                raise KeyError("KEY_NOT_FOUND")
            lic = licenses[key]
            if lic["status"] == "REVOKED":
                raise RuntimeError("ALREADY_REVOKED")

            block, elapsed_ms = self._mine_and_append(
                "LICENSE_REVOKED",
                {
                    "license_key": key,
                    "product": lic["product"],
                    "holder_name": lic["holder_name"],
                    "device_hash": lic["device_hash"],
                    "reason": reason.strip(),
                },
            )
            self.record_audit_event(
                "REVOKE",
                "SUCCESS",
                key,
                lic["device_hash"],
                f"Revoked in Block #{block['index']}: {reason.strip()}",
            )
            return block, elapsed_ms

    def activate_license(
        self,
        license_key: str,
        device_hash: str,
        device_label: str | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            is_valid, errors = self.validate_chain()
            key = license_key.strip().upper()
            dev = device_hash.strip().lower()

            if not is_valid:
                self.record_audit_event(
                    "ACTIVATE",
                    "BLOCKED",
                    key,
                    dev,
                    "Ledger integrity check failed (tamper detected)",
                )
                return {
                    "valid": False,
                    "code": "CHAIN_CORRUPTED",
                    "message": "Blockchain ledger integrity check failed. Client must remain locked.",
                    "status": "CORRUPTED",
                    "errors": errors,
                }

            licenses = self.replay_licenses()
            if key not in licenses:
                self.record_audit_event(
                    "ACTIVATE",
                    "BLOCKED",
                    key,
                    dev,
                    "Fake keygen / unregistered license key rejected without mining",
                )
                return {
                    "valid": False,
                    "code": "KEY_NOT_FOUND",
                    "message": "License key not found in Ed25519-signed blockchain ledger (possible fake keygen).",
                    "status": "INVALID",
                }

            lic = licenses[key]
            if lic["status"] == "REVOKED":
                self.record_audit_event(
                    "ACTIVATE",
                    "BLOCKED",
                    key,
                    dev,
                    f"License revoked in Block #{lic['revoked_block']}: {lic['revoke_reason']}",
                )
                return {
                    "valid": False,
                    "code": "LICENSE_REVOKED",
                    "message": f"License was permanently revoked: {lic['revoke_reason']}",
                    "status": "REVOKED",
                    "revoked_block": lic["revoked_block"],
                }

            if lic["status"] == "ACTIVE":
                if lic["device_hash"] == dev:
                    self.record_audit_event(
                        "ACTIVATE",
                        "SUCCESS",
                        key,
                        dev,
                        f"Re-verified already bound device on Block #{lic['activated_block']}",
                    )
                    return {
                        "valid": True,
                        "code": "ALREADY_BOUND_SAME_DEVICE",
                        "message": "License already active and verified on this hardware device.",
                        "status": "ACTIVE",
                        "license_key": key,
                        "product": lic["product"],
                        "holder_name": lic["holder_name"],
                        "device_hash": dev,
                        "block_index": lic["activated_block"],
                        "mining_ms": 0.0,
                    }
                self.record_audit_event(
                    "ACTIVATE",
                    "BLOCKED",
                    key,
                    dev,
                    f"Device cloning rejected: bound to {str(lic['device_hash'])[:12]}...",
                )
                return {
                    "valid": False,
                    "code": "DEVICE_MISMATCH",
                    "message": "License is already node-locked to a different hardware fingerprint.",
                    "status": "ACTIVE",
                    "expected_device_prefix": str(lic["device_hash"])[:12] + "...",
                }

            # Status == ISSUED -> bind hardware device and mine LICENSE_ACTIVATED block
            block, elapsed_ms = self._mine_and_append(
                "LICENSE_ACTIVATED",
                {
                    "license_key": key,
                    "product": lic["product"],
                    "holder_name": lic["holder_name"],
                    "device_hash": dev,
                    "device_label": (device_label or "Client Device").strip(),
                    "reason": "Hardware node-lock binding",
                },
            )
            self.record_audit_event(
                "ACTIVATE",
                "SUCCESS",
                key,
                dev,
                f"Bound to device and mined in Block #{block['index']} ({elapsed_ms}ms)",
            )
            return {
                "valid": True,
                "code": "ACTIVATED",
                "message": f"License successfully bound to hardware in Block #{block['index']}.",
                "status": "ACTIVE",
                "license_key": key,
                "product": lic["product"],
                "holder_name": lic["holder_name"],
                "device_hash": dev,
                "block_index": block["index"],
                "mining_ms": elapsed_ms,
            }

    def verify_license(
        self,
        license_key: str,
        device_hash: str,
    ) -> dict[str, Any]:
        with self._lock:
            is_valid, errors = self.validate_chain()
            key = license_key.strip().upper()
            dev = device_hash.strip().lower()

            if not is_valid:
                self.record_audit_event(
                    "VERIFY",
                    "BLOCKED",
                    key,
                    dev,
                    "Fail-closed: blockchain tamper detected during verification",
                )
                return {
                    "valid": False,
                    "code": "CHAIN_CORRUPTED",
                    "message": "Ledger tamper detected — verification aborted (fail-closed).",
                    "status": "CORRUPTED",
                    "errors": errors,
                }

            licenses = self.replay_licenses()
            if key not in licenses:
                self.record_audit_event(
                    "VERIFY",
                    "BLOCKED",
                    key,
                    dev,
                    "Fake keygen / unknown key rejected",
                )
                return {
                    "valid": False,
                    "code": "KEY_NOT_FOUND",
                    "message": "License key does not exist on the signed ledger.",
                    "status": "INVALID",
                }

            lic = licenses[key]
            if lic["status"] == "REVOKED":
                self.record_audit_event(
                    "VERIFY",
                    "BLOCKED",
                    key,
                    dev,
                    f"Revoked key blocked (Block #{lic['revoked_block']})",
                )
                return {
                    "valid": False,
                    "code": "LICENSE_REVOKED",
                    "message": f"License revoked in Block #{lic['revoked_block']}: {lic['revoke_reason']}",
                    "status": "REVOKED",
                    "revoked_block": lic["revoked_block"],
                }

            if lic["status"] == "ISSUED":
                self.record_audit_event(
                    "VERIFY",
                    "BLOCKED",
                    key,
                    dev,
                    "Unactivated license attempted direct verify",
                )
                return {
                    "valid": False,
                    "code": "NOT_ACTIVATED",
                    "message": "License is issued but not yet activated/bound to any device.",
                    "status": "ISSUED",
                }

            if lic["device_hash"] != dev:
                self.record_audit_event(
                    "VERIFY",
                    "BLOCKED",
                    key,
                    dev,
                    "Device fingerprint mismatch (unauthorized clone)",
                )
                return {
                    "valid": False,
                    "code": "DEVICE_MISMATCH",
                    "message": "Hardware fingerprint does not match the device recorded on-chain.",
                    "status": "ACTIVE",
                    "expected_device_prefix": str(lic["device_hash"])[:12] + "...",
                }

            self.record_audit_event(
                "VERIFY",
                "SUCCESS",
                key,
                dev,
                f"Live verification passed against Block #{lic['activated_block']}",
            )
            return {
                "valid": True,
                "code": "VERIFIED",
                "message": "License valid, Ed25519 signatures intact, and device fingerprint matched.",
                "status": "ACTIVE",
                "license_key": key,
                "product": lic["product"],
                "holder_name": lic["holder_name"],
                "device_hash": dev,
                "block_index": lic["activated_block"],
            }

    def tamper_block(
        self,
        block_index: int | None = None,
        tampered_reason: str = "UNAUTHORIZED_ATTACKER_MODIFICATION",
    ) -> dict[str, Any]:
        """Demo utility: mutates payload directly in ledger.json without re-signing or re-mining."""
        with self._lock:
            if len(self.blocks) < 2:
                raise ValueError("Need at least 2 blocks to demonstrate tampering.")

            target_idx = block_index if block_index is not None else min(2, len(self.blocks) - 1)
            if target_idx < 1 or target_idx >= len(self.blocks):
                raise ValueError(f"Invalid block_index {target_idx}")

            # Ensure clean backup exists before corrupting
            if self.validate_chain()[0]:
                self._save_ledger(update_backup=True)

            target = copy.deepcopy(self.blocks[target_idx])
            target["payload"]["tampered_note"] = tampered_reason
            if target["payload"].get("device_hash"):
                target["payload"]["device_hash"] = "ff" * 32
            self.blocks[target_idx] = target
            self._save_ledger(update_backup=False)

            is_valid, errors = self.validate_chain()
            self.record_audit_event(
                "TAMPER_SIM",
                "DETECTED",
                str(target["payload"].get("license_key", "LEDGER")),
                None,
                f"Simulated direct disk tampering on Block #{target_idx} — detected immediately",
            )
            return {
                "tampered_block": target_idx,
                "chain_valid": is_valid,
                "errors": errors,
            }

    def restore_clean_ledger(self) -> dict[str, Any]:
        with self._lock:
            if not self.backup_path.exists():
                self._init_genesis_chain(seed_demo_data=True)
            else:
                shutil.copyfile(self.backup_path, self.ledger_path)
                self._load_ledger()

            is_valid, errors = self.validate_chain()
            self.record_audit_event(
                "RESTORE",
                "SUCCESS",
                "LEDGER",
                None,
                f"Clean verified ledger restored ({len(self.blocks)} blocks intact)",
            )
            return {
                "restored": True,
                "chain_valid": is_valid,
                "block_count": len(self.blocks),
                "errors": errors,
            }

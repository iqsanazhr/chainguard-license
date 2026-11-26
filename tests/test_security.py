from __future__ import annotations

from pathlib import Path
import secrets

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi.testclient import TestClient

from client_app.secure_note_vault import (
    EncryptedNoteVault,
    verify_signed_server_envelope,
)
from server.crypto_service import sha256_hex
from server.main import create_app


def make_client(tmp_path: Path) -> TestClient:
    app = create_app(data_dir=tmp_path / "data", seed_demo_data=True)
    return TestClient(app)


def test_chain_integrity_and_seeded_genesis(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    res = client.get("/api/chain")
    assert res.status_code == 200
    body = res.json()
    assert body["chain_valid"] is True
    assert body["block_count"] >= 6
    assert body["broken_blocks"] == []
    for block in body["blocks"]:
        assert block["hash"].startswith("000")
        assert block["is_valid"] is True


def test_issue_activate_and_ed25519_signed_verification(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    crypto = client.app.state.crypto

    # 1. Issue new license
    issue_res = client.post(
        "/api/licenses/issue",
        json={
            "holder_name": "Iqsan Nuryadi",
            "holder_email": "iqsan@unsoed.ac.id",
            "product": "SecureNote Vault Pro",
        },
    )
    assert issue_res.status_code == 200
    key = issue_res.json()["license_key"]

    # 2. Activate on Device-A with anti-replay nonce
    device_a = sha256_hex("LAPTOP-IQSAN-A|Windows|AMD64|112233")
    nonce = secrets.token_hex(12)
    act_res = client.post(
        "/api/activate",
        json={
            "license_key": key,
            "device_hash": device_a,
            "device_label": "Laptop-Iqsan",
            "client_nonce": nonce,
        },
    )
    assert act_res.status_code == 200
    envelope = act_res.json()

    ok, msg, payload = verify_signed_server_envelope(
        envelope=envelope,
        expected_nonce=nonce,
        trusted_pub_key=crypto._public_key,
    )
    assert ok is True, msg
    assert payload["license_key"] == key
    assert payload["device_hash"] == device_a

    # 3. Verify AES-256-GCM EncryptedNoteVault works with bound key + device
    vault = EncryptedNoteVault(key, device_a, vault_path=tmp_path / "vault.enc.json")
    vault.save_notes([{"title": "Secret", "body": "Top Secret Payload"}])
    assert vault.load_notes() == [{"title": "Secret", "body": "Top Secret Payload"}]


def test_fake_keygen_rejected_without_mining(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    before_blocks = client.get("/api/chain").json()["block_count"]

    res = client.post(
        "/api/activate",
        json={
            "license_key": "CG-FAKE-9999-0000",
            "device_hash": sha256_hex("ATTACKER-PC"),
            "client_nonce": "nonce1234",
        },
    )
    assert res.status_code == 403
    assert res.json()["payload"]["valid"] is False
    assert res.json()["payload"]["code"] == "KEY_NOT_FOUND"

    # Ensure DoS guard: no block mined for invalid keygen attempt
    after_blocks = client.get("/api/chain").json()["block_count"]
    assert after_blocks == before_blocks


def test_device_cloning_rejected_by_node_locking(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    # Seeded active key CG-9F4A-2C8E-7B1D is bound to Demo Laptop Dina
    clone_device = sha256_hex("CLONED-LAPTOP-B|Linux|x86_64|999999")
    res = client.post(
        "/api/verify",
        json={
            "license_key": "CG-9F4A-2C8E-7B1D",
            "device_hash": clone_device,
            "client_nonce": "clone-nonce-01",
        },
    )
    assert res.status_code == 403
    assert res.json()["payload"]["code"] == "DEVICE_MISMATCH"


def test_revocation_kill_switch_locks_previously_active_device(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    device_a = sha256_hex("DEMO-LAPTOP-DINA|Windows|AMD64|001122334455")

    # Initially valid
    v1 = client.post(
        "/api/verify",
        json={
            "license_key": "CG-9F4A-2C8E-7B1D",
            "device_hash": device_a,
            "client_nonce": "nonce-01",
        },
    )
    assert v1.status_code == 200
    assert v1.json()["payload"]["valid"] is True

    # Vendor revokes on-chain
    rev = client.post(
        "/api/licenses/revoke",
        json={
            "license_key": "CG-9F4A-2C8E-7B1D",
            "reason": "Simulated leak kill-switch",
        },
    )
    assert rev.status_code == 200

    # Same device now blocked immediately
    v2 = client.post(
        "/api/verify",
        json={
            "license_key": "CG-9F4A-2C8E-7B1D",
            "device_hash": device_a,
            "client_nonce": "nonce-02",
        },
    )
    assert v2.status_code == 403
    assert v2.json()["payload"]["code"] == "LICENSE_REVOKED"


def test_tamper_detection_triggers_fail_closed_and_restore_recovers(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    device_a = sha256_hex("DEMO-LAPTOP-DINA|Windows|AMD64|001122334455")

    # Tamper block #2 directly on disk
    tamper = client.post("/api/attack/tamper", json={"block_index": 2})
    assert tamper.status_code == 200
    assert tamper.json()["chain_valid"] is False

    # Verification must fail-closed while ledger is corrupted
    v_corrupt = client.post(
        "/api/verify",
        json={
            "license_key": "CG-9F4A-2C8E-7B1D",
            "device_hash": device_a,
            "client_nonce": "n-corrupt",
        },
    )
    assert v_corrupt.status_code == 403
    assert v_corrupt.json()["payload"]["code"] == "CHAIN_CORRUPTED"

    # Restore clean ledger -> valid again
    restore = client.post("/api/attack/restore")
    assert restore.status_code == 200
    assert restore.json()["chain_valid"] is True

    v_ok = client.post(
        "/api/verify",
        json={
            "license_key": "CG-9F4A-2C8E-7B1D",
            "device_hash": device_a,
            "client_nonce": "n-ok",
        },
    )
    assert v_ok.status_code == 200
    assert v_ok.json()["payload"]["valid"] is True


def test_client_rejects_spoofed_mitm_server_signature(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    authority_pub = client.app.state.crypto._public_key

    # Attacker stands up a fake server with attacker's own Ed25519 key returning valid=True
    attacker_priv = Ed25519PrivateKey.generate()
    fake_payload = {
        "valid": True,
        "code": "VERIFIED",
        "license_key": "CG-FAKE-0000-0000",
        "client_nonce": "expected-nonce",
    }
    from client_app.secure_note_vault import canonical_json_bytes

    fake_sig = attacker_priv.sign(canonical_json_bytes(fake_payload)).hex()
    ok, msg, _ = verify_signed_server_envelope(
        envelope={"payload": fake_payload, "response_signature": fake_sig},
        expected_nonce="expected-nonce",
        trusted_pub_key=authority_pub,
    )
    assert ok is False
    assert "SPOOFING_DETECTED" in msg

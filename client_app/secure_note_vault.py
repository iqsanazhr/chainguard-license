"""
SecureNote Vault Pro — Example Software Protected by ChainGuard License
=======================================================================
Aplikasi klien nyata dengan jendela Desktop Frameless bergaya macOS (3 tombol
traffic light merah-kuning-hijau di kiri atas) menggunakan pywebview:
1. Menghitung Hardware Device Fingerprint (SHA-256) lokal secara otomatis.
2. Melakukan aktivasi & verifikasi lisensi ke ChainGuard Blockchain API.
3. Memverifikasi tanda tangan Ed25519 & anti-replay client_nonce pada respons server
   menggunakan Authority Public Key (mencegah spoofing / crack server lokal).
4. Menyimpan catatan rahasia secara lokal terenkripsi dengan AES-256-GCM.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import platform
import secrets
import sys
import threading
import uuid
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import requests
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SERVER_URL = "http://127.0.0.1:8000"
DEFAULT_CLIENT_PORT = 8011
DEFAULT_PUBKEY_PEM = BASE_DIR / "data" / "keys" / "vendor_public.pem"
STATE_FILE = Path(__file__).resolve().parent / "client_license_state.json"
VAULT_FILE = Path(__file__).resolve().parent / "vault_notes.enc.json"


def canonical_json_bytes(data: Any) -> bytes:
    return json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def compute_local_device_fingerprint() -> tuple[str, str]:
    """Computes deterministic SHA-256 hardware fingerprint without leaking raw identifiers."""
    host = platform.node() or os.environ.get("COMPUTERNAME") or "local-workstation"
    system = platform.system() or "Windows"
    machine = platform.machine() or "AMD64"
    mac_node = uuid.getnode()
    raw = f"{host}|{system}|{machine}|{mac_node}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    label = f"{host} ({system} {machine})"
    return digest, label


def load_trusted_public_key(public_key_hex: str | None = None) -> Ed25519PublicKey:
    """Loads the vendor authority Ed25519 public key (trust anchor)."""
    if public_key_hex:
        return Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key_hex))
    if DEFAULT_PUBKEY_PEM.exists():
        pub = serialization.load_pem_public_key(DEFAULT_PUBKEY_PEM.read_bytes())
        if isinstance(pub, Ed25519PublicKey):
            return pub
    raise FileNotFoundError(
        "Authority public key tidak ditemukan. Pastikan server ChainGuard sudah pernah dijalankan."
    )


def verify_signed_server_envelope(
    envelope: dict[str, Any],
    expected_nonce: str,
    trusted_pub_key: Ed25519PublicKey,
) -> tuple[bool, str, dict[str, Any]]:
    """
    Strictly verifies:
      1) Ed25519 digital signature over canonical payload using hardcoded/trusted public key
      2) Anti-replay client_nonce match
      3) Authorized validity flag
    """
    payload = envelope.get("payload")
    sig_hex = envelope.get("response_signature")
    if not isinstance(payload, dict) or not isinstance(sig_hex, str):
        return False, "MALFORMED_ENVELOPE: Respons server tidak memiliki amplop tanda tangan.", {}

    try:
        trusted_pub_key.verify(bytes.fromhex(sig_hex), canonical_json_bytes(payload))
    except (ValueError, InvalidSignature):
        return (
            False,
            "SPOOFING_DETECTED: Tanda tangan Ed25519 respons TIDAK VALID terhadap kunci publik otoritas!",
            payload,
        )

    if payload.get("client_nonce") != expected_nonce:
        return (
            False,
            "REPLAY_ATTACK_DETECTED: client_nonce pada respons tidak cocok!",
            payload,
        )

    if not payload.get("valid"):
        code = payload.get("code", "DENIED")
        msg = payload.get("message", "License rejected by blockchain ledger.")
        return False, f"{code}: {msg}", payload

    return True, payload.get("message", "Verified"), payload


class EncryptedNoteVault:
    """AES-256-GCM local encrypted notes unlocked only with valid (license_key + device_hash)."""

    def __init__(self, license_key: str, device_hash: str, vault_path: Path = VAULT_FILE) -> None:
        self.vault_path = vault_path
        key_material = f"{license_key.upper()}|{device_hash.lower()}|CHAINGUARD-VAULT-V1"
        self._aes_key = hashlib.sha256(key_material.encode("utf-8")).digest()
        self._aad = f"SecureNoteVault:{device_hash[:16]}".encode("utf-8")

    def load_notes(self) -> list[dict[str, str]]:
        if not self.vault_path.exists():
            return []
        try:
            raw = json.loads(self.vault_path.read_text(encoding="utf-8"))
            nonce = base64.b64decode(raw["nonce"])
            ct = base64.b64decode(raw["ciphertext"])
            aes = AESGCM(self._aes_key)
            plaintext = aes.decrypt(nonce, ct, self._aad)
            return json.loads(plaintext.decode("utf-8"))
        except Exception:
            return []

    def save_notes(self, notes: list[dict[str, str]]) -> None:
        nonce = os.urandom(12)
        aes = AESGCM(self._aes_key)
        plaintext = json.dumps(notes, ensure_ascii=False).encode("utf-8")
        ct = aes.encrypt(nonce, plaintext, self._aad)
        blob = {
            "cipher": "AES-256-GCM",
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "ciphertext": base64.b64encode(ct).decode("ascii"),
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        self.vault_path.write_text(json.dumps(blob, indent=2), encoding="utf-8")


class ChainGuardClient:
    def __init__(
        self,
        server_url: str = DEFAULT_SERVER_URL,
        public_key_hex: str | None = None,
    ) -> None:
        self.server_url = server_url.rstrip("/")
        self.public_key_hex = public_key_hex
        self.device_hash, self.device_label = compute_local_device_fingerprint()

    def _get_pub_key(self) -> Ed25519PublicKey:
        return load_trusted_public_key(self.public_key_hex)

    def activate(self, license_key: str) -> tuple[bool, str, dict[str, Any]]:
        nonce = secrets.token_hex(12)
        try:
            pub_key = self._get_pub_key()
            resp = requests.post(
                f"{self.server_url}/api/activate",
                json={
                    "license_key": license_key.strip().upper(),
                    "device_hash": self.device_hash,
                    "device_label": self.device_label,
                    "client_nonce": nonce,
                },
                timeout=8,
            )
            envelope = resp.json()
        except Exception as exc:
            return False, f"FAIL-CLOSED (Network/Key Error): {exc}", {}

        ok, msg, payload = verify_signed_server_envelope(envelope, nonce, pub_key)
        if ok:
            STATE_FILE.write_text(
                json.dumps(
                    {
                        "license_key": license_key.strip().upper(),
                        "holder_name": payload.get("holder_name", "Licensed User"),
                        "product": payload.get("product", "SecureNote Vault Pro"),
                        "block_index": payload.get("block_index"),
                        "device_hash": self.device_hash,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
        return ok, msg, payload

    def verify_live(self, license_key: str) -> tuple[bool, str, dict[str, Any]]:
        nonce = secrets.token_hex(12)
        try:
            pub_key = self._get_pub_key()
            resp = requests.post(
                f"{self.server_url}/api/verify",
                json={
                    "license_key": license_key.strip().upper(),
                    "device_hash": self.device_hash,
                    "client_nonce": nonce,
                },
                timeout=8,
            )
            envelope = resp.json()
        except Exception as exc:
            return False, f"FAIL-CLOSED (Server Unreachable): {exc}", {}

        return verify_signed_server_envelope(envelope, nonce, pub_key)


APP_HTML = """<!doctype html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SecureNote Vault Pro</title>
  <style>
    :root {
      --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
      --canvas: #f7f6f3;
      --surface: #ffffff;
      --tonal: #fafaf9;
      --border: #e7e5e4;
      --border-soft: #f0efec;
      --ink: #1c1917;
      --muted: #57534e;
      --faint: #78716c;
    }
    * {
      box-sizing: border-box;
      scrollbar-width: thin;
      scrollbar-color: #d6d3d1 transparent;
    }
    *::-webkit-scrollbar { width: 6px; height: 6px; }
    *::-webkit-scrollbar-button { display: none; }
    *::-webkit-scrollbar-thumb { background: rgba(120,113,108,0.28); border-radius: 9999px; }

    html, body {
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", Roboto, sans-serif;
      background: var(--canvas);
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
    }

    .mono {
      font-family: ui-monospace, "SF Mono", "JetBrains Mono", Consolas, monospace;
      font-variant-numeric: tabular-nums;
    }

    /* Full-bleed single native macOS app shell (NO double window!) */
    .app-shell {
      width: 100vw;
      height: 100vh;
      display: flex;
      flex-direction: column;
      background: var(--canvas);
      border: 1px solid rgba(28, 25, 23, 0.12);
      overflow: hidden;
    }

    /* macOS Native-style Titlebar with 3 Traffic Light Dots on Left */
    .mac-titlebar {
      height: 44px;
      flex-shrink: 0;
      background: #f2f1ed;
      border-bottom: 1px solid var(--border);
      padding: 0 16px;
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      user-select: none;
    }

    .traffic-lights {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      justify-self: start;
      -webkit-app-region: no-drag;
    }

    .dot-btn {
      width: 13px;
      height: 13px;
      border-radius: 9999px;
      border: 0.5px solid rgba(0, 0, 0, 0.14);
      padding: 0;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 9px;
      font-weight: 700;
      line-height: 1;
      color: transparent;
      transition: transform 120ms var(--ease-out), color 120ms ease, filter 120ms ease;
    }
    .dot-btn:active { transform: scale(0.92); }
    .traffic-lights:hover .dot-btn { color: rgba(0, 0, 0, 0.58); }

    .dot-close { background: #ff5f56; }
    .dot-min   { background: #ffbd2e; }
    .dot-max   { background: #27c93f; }

    .title-center {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--ink);
      letter-spacing: -0.01em;
    }
    .title-icon {
      width: 18px;
      height: 18px;
      border-radius: 5px;
      background: #1c1917;
      color: #fafaf9;
      font-size: 9px;
      font-weight: 700;
      display: inline-flex;
      align-items: center;
      justify-content: center;
    }

    .title-right {
      justify-self: end;
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }

    .status-pill {
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 10.5px;
      font-weight: 600;
      border: 1px solid transparent;
    }
    .pill-locked { background: #fff1f2; color: #be123c; border-color: #fecdd3; }
    .pill-ok     { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }

    /* Main Content Area */
    .workspace {
      flex: 1;
      min-height: 0;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }

    /* LOCKED VIEW — Centered clean editorial gate */
    .locked-wrap {
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 28px;
      overflow-y: auto;
    }

    .gate-container {
      width: 100%;
      max-width: 620px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .alert-box {
      padding: 14px 16px;
      border-radius: 12px;
      background: #fff1f2;
      border: 1px solid #fecdd3;
      color: #be123c;
      font-size: 12.5px;
      line-height: 1.5;
    }

    .surface-card {
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 22px;
      box-shadow: 0 2px 12px rgba(28, 25, 23, 0.03);
    }

    label {
      display: block;
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
      margin-bottom: 6px;
    }

    .fp-box {
      background: var(--tonal);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 11.5px;
      color: var(--ink);
      word-break: break-all;
      margin-bottom: 16px;
    }

    .input-row {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    input[type="text"], textarea {
      width: 100%;
      padding: 10px 13px;
      font-size: 13px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: #ffffff;
      color: var(--ink);
      outline: none;
      transition: border-color 140ms ease;
    }
    input[type="text"]:focus, textarea:focus { border-color: #1c1917; }

    button.btn {
      cursor: pointer;
      border: none;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      padding: 10px 18px;
      white-space: nowrap;
      flex-shrink: 0;
      transition: transform 140ms var(--ease-out), background-color 140ms ease, border-color 140ms ease;
    }
    button.btn:active:not(:disabled) { transform: scale(0.97); }

    .btn-primary { background: #1c1917; color: #ffffff; }
    .btn-primary:hover { background: #292524; }
    .btn-soft { background: #f5f5f4; color: #1c1917; border: 1px solid var(--border); }
    .btn-soft:hover { background: #eeece7; }
    .btn-danger { background: #fff1f2; color: #be123c; border: 1px solid #fecdd3; }
    .btn-danger:hover { background: #ffe4e6; }

    /* UNLOCKED VIEW — Full-height macOS Notes style split view */
    .vault-layout {
      flex: 1;
      min-height: 0;
      display: flex;
      flex-direction: column;
    }

    .vault-toolbar {
      padding: 10px 18px;
      background: #ffffff;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 10px;
      font-size: 12px;
    }

    .vault-split {
      flex: 1;
      min-height: 0;
      display: grid;
      grid-template-columns: 245px 1fr;
    }

    .vault-sidebar {
      background: var(--canvas);
      border-right: 1px solid var(--border);
      padding: 14px;
      display: flex;
      flex-direction: column;
      min-height: 0;
    }

    .notes-scroll {
      flex: 1;
      overflow-y: auto;
      margin-top: 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .note-item {
      width: 100%;
      text-align: left;
      padding: 10px 12px;
      border-radius: 10px;
      background: transparent;
      border: 1px solid transparent;
      color: var(--muted);
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 120ms ease, color 120ms ease;
    }
    .note-item:hover { background: #eeece7; color: var(--ink); }
    .note-item.active {
      background: #ffffff;
      border-color: var(--border);
      color: var(--ink);
      font-weight: 600;
      box-shadow: 0 1px 3px rgba(28, 25, 23, 0.04);
    }

    .vault-editor {
      background: #ffffff;
      padding: 20px 24px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      min-height: 0;
    }

    .vault-editor textarea {
      flex: 1;
      resize: none;
      line-height: 1.6;
      background: var(--tonal);
    }

    /* Bottom Statusbar */
    .statusbar {
      height: 30px;
      flex-shrink: 0;
      background: #f2f1ed;
      border-top: 1px solid var(--border);
      padding: 0 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 10.5px;
      color: var(--faint);
    }

    .hidden { display: none !important; }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- macOS Frameless Titlebar (Draggable via pywebview-drag-region) -->
    <div class="mac-titlebar pywebview-drag-region" ondblclick="winAction('toggle_maximize')">
      <div class="traffic-lights">
        <button class="dot-btn dot-close" title="Close" onclick="winAction('close')">×</button>
        <button class="dot-btn dot-min" title="Minimize" onclick="winAction('minimize')">−</button>
        <button class="dot-btn dot-max" title="Maximize / Restore" onclick="winAction('toggle_maximize')">+</button>
      </div>

      <div class="title-center">
        <span class="title-icon mono">SN</span>
        <span>SecureNote Vault Pro</span>
      </div>

      <div class="title-right">
        <span id="header-pill" class="status-pill pill-locked mono">LOCKED</span>
      </div>
    </div>

    <div class="workspace">
      <!-- VIEW 1: LOCKED GATE -->
      <div id="view-locked" class="locked-wrap">
        <div class="gate-container">
          <div class="alert-box">
            <strong>Software Terkunci — Lisensi Blockchain Diperlukan</strong><br/>
            <span id="locked-msg">Masukkan License Key sah dari ChainGuard Authority untuk memverifikasi tanda tangan Ed25519 dan mengikat perangkat ini via SHA-256.</span>
          </div>

          <div class="surface-card">
            <label>Hardware Device Fingerprint (Auto-Computed SHA-256)</label>
            <div id="fp-val" class="fp-box mono">Loading...</div>

            <label for="key-input">License Key <span style="font-weight:400;color:#78716c;">(Demo siap pakai: CG-3C11-8B50-9E02)</span></label>
            <div class="input-row">
              <input id="key-input" class="mono" type="text" value="CG-3C11-8B50-9E02" placeholder="CG-XXXX-XXXX-XXXX" />
              <button class="btn btn-primary" onclick="doActivate()">Activate &amp; Unlock</button>
            </div>

            <div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap;">
              <button class="btn btn-soft" style="padding:7px 14px;font-size:11.5px;" onclick="document.getElementById('key-input').value='CG-FAKE-9999-0000';doActivate()">Tes Fake Keygen</button>
              <button class="btn btn-soft" style="padding:7px 14px;font-size:11.5px;" onclick="document.getElementById('key-input').value='CG-8A77-4F02-1D44';doActivate()">Tes Revoked Key</button>
            </div>
          </div>
        </div>
      </div>

      <!-- VIEW 2: UNLOCKED VAULT -->
      <div id="view-unlocked" class="vault-layout hidden">
        <div class="vault-toolbar">
          <div style="color:#047857;">
            <strong>✓ Licensed to <span id="holder-name">-</span></strong>
            <span style="color:#78716c;margin:0 6px;">•</span>
            <span id="active-key" class="mono" style="color:#1c1917;">-</span>
            <span style="color:#78716c;margin:0 6px;">•</span>
            <span class="mono" style="color:#57534e;">Block #<span id="active-block">-</span></span>
          </div>
          <div style="display:flex;gap:8px;">
            <button class="btn btn-soft" style="padding:6px 13px;font-size:11.5px;" onclick="doReverify()">Re-Verify Live (Check Revoke)</button>
            <button class="btn btn-danger" style="padding:6px 13px;font-size:11.5px;" onclick="doLockLocal()">Lock Vault</button>
          </div>
        </div>

        <div class="vault-split">
          <aside class="vault-sidebar">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span class="mono" style="font-size:10px;color:#78716c;text-transform:uppercase;letter-spacing:0.06em;">Encrypted Notes</span>
              <button class="btn btn-soft" style="padding:4px 10px;font-size:11px;" onclick="newNote()">+ New</button>
            </div>
            <div id="notes-list" class="notes-scroll"></div>
          </aside>

          <section class="vault-editor">
            <div>
              <label>Judul Catatan Rahasia</label>
              <input id="note-title" type="text" placeholder="Contoh: API Credentials Production" />
            </div>
            <div style="flex:1;display:flex;flex-direction:column;min-height:0;">
              <label>Isi Catatan <span style="font-weight:400;color:#78716c;">(AES-256-GCM Encrypted Locally)</span></label>
              <textarea id="note-body" class="mono" placeholder="Tulis catatan sensitif Anda di sini..."></textarea>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
              <span id="save-status" class="mono" style="font-size:11px;color:#047857;"></span>
              <button class="btn btn-primary" onclick="saveNote()">Save Encrypted Note</button>
            </div>
          </section>
        </div>
      </div>
    </div>

    <footer class="statusbar mono">
      <span id="meta-server">Authority: -</span>
      <span id="meta-device">Device: -</span>
    </footer>
  </div>

  <script>
    let currentNotes = [];
    let selectedTitle = null;

    function winAction(action) {
      if (window.pywebview && window.pywebview.api && window.pywebview.api[action]) {
        window.pywebview.api[action]();
      } else if (action === "close") {
        window.close();
      }
    }

    async function loadState() {
      const res = await fetch("/local/state");
      const data = await res.json();
      document.getElementById("fp-val").textContent = data.device_hash;
      document.getElementById("meta-server").textContent = "Authority: " + data.server_url;
      document.getElementById("meta-device").textContent = "Device: " + data.device_label;
      if (data.prefill_key) document.getElementById("key-input").value = data.prefill_key;
      renderState(data);
    }

    function renderState(data) {
      const pill = document.getElementById("header-pill");
      const locked = document.getElementById("view-locked");
      const unlocked = document.getElementById("view-unlocked");
      if (data.unlocked) {
        locked.classList.add("hidden");
        unlocked.classList.remove("hidden");
        pill.className = "status-pill pill-ok mono";
        pill.textContent = "VERIFIED • BLOCK #" + (data.block_index ?? "?");
        document.getElementById("holder-name").textContent = data.holder_name || "Licensed User";
        document.getElementById("active-key").textContent = data.license_key || "";
        document.getElementById("active-block").textContent = data.block_index ?? "-";
        currentNotes = data.notes || [];
        renderNotesList();
      } else {
        unlocked.classList.add("hidden");
        locked.classList.remove("hidden");
        pill.className = "status-pill pill-locked mono";
        pill.textContent = "LOCKED";
        if (data.message) {
          document.getElementById("locked-msg").textContent = data.message;
        }
      }
    }

    function renderNotesList() {
      const box = document.getElementById("notes-list");
      box.innerHTML = "";
      if (currentNotes.length === 0) {
        box.innerHTML = '<div style="font-size:11.5px;color:#78716c;padding:8px 4px;">Belum ada catatan. Klik + New untuk membuat catatan terenkripsi.</div>';
        return;
      }
      currentNotes.forEach(n => {
        const b = document.createElement("button");
        b.className = "note-item" + (selectedTitle === n.title ? " active" : "");
        b.textContent = n.title;
        b.onclick = () => {
          selectedTitle = n.title;
          document.getElementById("note-title").value = n.title;
          document.getElementById("note-body").value = n.body;
          renderNotesList();
        };
        box.appendChild(b);
      });
    }

    function newNote() {
      selectedTitle = null;
      document.getElementById("note-title").value = "";
      document.getElementById("note-body").value = "";
      document.getElementById("note-title").focus();
      renderNotesList();
    }

    async function doActivate() {
      const key = document.getElementById("key-input").value.trim();
      const res = await fetch("/local/activate", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ license_key: key })
      });
      renderState(await res.json());
    }

    async function doReverify() {
      const res = await fetch("/local/reverify", { method: "POST" });
      const data = await res.json();
      if (data.unlocked) {
        document.getElementById("save-status").textContent = "✓ Live Ed25519 & Blockchain check PASSED!";
        setTimeout(() => document.getElementById("save-status").textContent = "", 2500);
      } else {
        renderState(data);
      }
    }

    async function doLockLocal() {
      const res = await fetch("/local/lock", { method: "POST" });
      renderState(await res.json());
    }

    async function saveNote() {
      const title = document.getElementById("note-title").value.trim();
      const body = document.getElementById("note-body").value;
      if (!title) return;
      const res = await fetch("/local/notes", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ title, body })
      });
      const data = await res.json();
      if (data.unlocked) {
        selectedTitle = title;
        currentNotes = data.notes || [];
        renderNotesList();
        document.getElementById("save-status").textContent = "✓ Terenkripsi AES-256-GCM ke vault_notes.enc.json";
        setTimeout(() => document.getElementById("save-status").textContent = "", 2600);
      } else {
        renderState(data);
      }
    }

    loadState();
  </script>
</body>
</html>
"""


def run_desktop_app(
    server_url: str,
    client_port: int = DEFAULT_CLIENT_PORT,
    no_window: bool = False,
) -> None:
    client = ChainGuardClient(server_url=server_url)
    session: dict[str, Any] = {
        "unlocked": False,
        "license_key": None,
        "holder_name": None,
        "block_index": None,
        "message": None,
        "vault": None,
    }

    # Auto-check saved license state on launch (strict fail-closed)
    if STATE_FILE.exists():
        try:
            saved = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            saved_key = saved.get("license_key", "")
            ok, msg, payload = client.verify_live(saved_key)
            if ok:
                session.update(
                    {
                        "unlocked": True,
                        "license_key": saved_key,
                        "holder_name": payload.get("holder_name", saved.get("holder_name")),
                        "block_index": payload.get("block_index", saved.get("block_index")),
                        "message": msg,
                        "vault": EncryptedNoteVault(saved_key, client.device_hash),
                    }
                )
            else:
                session["message"] = f"Verifikasi otomatis ditolak — {msg}"
                session["license_key"] = saved_key
        except Exception:
            pass

    def build_state_payload() -> dict[str, Any]:
        notes = session["vault"].load_notes() if (session["unlocked"] and session["vault"]) else []
        return {
            "unlocked": session["unlocked"],
            "license_key": session["license_key"],
            "prefill_key": session["license_key"] or "CG-3C11-8B50-9E02",
            "holder_name": session["holder_name"],
            "block_index": session["block_index"],
            "message": session["message"],
            "server_url": client.server_url,
            "device_hash": client.device_hash,
            "device_label": client.device_label,
            "notes": notes,
        }

    class LocalVaultHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, payload: dict[str, Any], code: int = 200) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path == "/" or self.path.startswith("/?"):
                raw = APP_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            elif self.path == "/local/state":
                self._send_json(build_state_payload())
            else:
                self.send_error(404)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length) if length > 0 else b"{}"
            try:
                body = json.loads(raw_body.decode("utf-8"))
            except json.JSONDecodeError:
                body = {}

            if self.path == "/local/activate":
                key = str(body.get("license_key", "")).strip().upper()
                ok, msg, payload = client.activate(key)
                if ok:
                    session.update(
                        {
                            "unlocked": True,
                            "license_key": key,
                            "holder_name": payload.get("holder_name", "Licensed User"),
                            "block_index": payload.get("block_index"),
                            "message": msg,
                            "vault": EncryptedNoteVault(key, client.device_hash),
                        }
                    )
                else:
                    session.update(
                        {
                            "unlocked": False,
                            "license_key": key,
                            "message": f"AKSES DITOLAK — {msg}",
                            "vault": None,
                        }
                    )
                self._send_json(build_state_payload())
            elif self.path == "/local/reverify":
                key = session.get("license_key") or ""
                ok, msg, _ = client.verify_live(key)
                if not ok:
                    session.update(
                        {
                            "unlocked": False,
                            "message": f"LIVE KILL-SWITCH TRIGGERED — {msg}",
                            "vault": None,
                        }
                    )
                else:
                    session["message"] = msg
                self._send_json(build_state_payload())
            elif self.path == "/local/lock":
                session.update(
                    {
                        "unlocked": False,
                        "message": "Aplikasi dikunci manual. Masukkan License Key untuk membuka kembali.",
                        "vault": None,
                    }
                )
                self._send_json(build_state_payload())
            elif self.path == "/local/notes":
                if not session["unlocked"] or not session["vault"]:
                    session["message"] = "Sesi terkunci — tidak dapat menyimpan catatan."
                    self._send_json(build_state_payload(), code=403)
                    return
                title = str(body.get("title", "")).strip()
                note_body = str(body.get("body", ""))
                notes = session["vault"].load_notes()
                for n in notes:
                    if n["title"] == title:
                        n["body"] = note_body
                        break
                else:
                    notes.append({"title": title, "body": note_body})
                session["vault"].save_notes(notes)
                self._send_json(build_state_payload())
            else:
                self.send_error(404)

    httpd = ThreadingHTTPServer(("127.0.0.1", client_port), LocalVaultHandler)
    app_url = f"http://127.0.0.1:{client_port}"

    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()

    print("============================================================")
    print("  SecureNote Vault Pro v1.0 — macOS Frameless Desktop App")
    print("============================================================")
    print(f"  Authority Server : {client.server_url}")
    print(f"  Device Label     : {client.device_label}")
    print(f"  Device SHA-256   : {client.device_hash}")
    print(f"  Local UI Endpoint: {app_url}", flush=True)

    if no_window:
        print(f"  Status           : Headless UI server ready at {app_url}", flush=True)
        try:
            server_thread.join()
        except KeyboardInterrupt:
            pass
        finally:
            httpd.shutdown()
            httpd.server_close()
        return

    try:
        import webview

        class WindowControlsAPI:
            def __init__(self) -> None:
                self.window: Any = None
                self._maximized = False

            def close(self) -> None:
                if self.window:
                    self.window.destroy()

            def minimize(self) -> None:
                if self.window:
                    self.window.minimize()

            def toggle_maximize(self) -> None:
                if not self.window:
                    return
                if self._maximized:
                    self.window.restore()
                    self._maximized = False
                else:
                    self.window.maximize()
                    self._maximized = True

        api = WindowControlsAPI()
        window = webview.create_window(
            title="SecureNote Vault Pro",
            url=app_url,
            js_api=api,
            width=900,
            height=640,
            min_size=(760, 520),
            frameless=True,
            easy_drag=False,
            background_color="#F7F6F3",
        )
        api.window = window
        print("  Status           : Jendela frameless macOS dibuka! (Tutup lewat tombol merah kiri atas)", flush=True)
        webview.start()
    except Exception as exc:
        print(f"  [Info] Fallback ke browser ({exc}). Buka {app_url} (Ctrl+C untuk berhenti)", flush=True)
        webbrowser.open(app_url)
        try:
            server_thread.join()
        except KeyboardInterrupt:
            pass
    finally:
        httpd.shutdown()
        httpd.server_close()
        print("  SecureNote Vault ditutup dengan aman.")


def run_cli(server_url: str, key: str | None = None) -> int:
    client = ChainGuardClient(server_url=server_url)
    print("=== SecureNote Vault Pro (CLI Mode) ===")
    print(f"Device Fingerprint (SHA-256): {client.device_hash}")
    print(f"Server URL                  : {client.server_url}")
    license_key = key or input("Masukkan License Key: ").strip().upper()
    ok, msg, payload = client.activate(license_key)
    print(f"Status  : {'UNLOCKED (VALID)' if ok else 'LOCKED (DENIED)'}")
    print(f"Detail  : {msg}")
    if ok:
        print(f"Holder  : {payload.get('holder_name')} | Block #{payload.get('block_index')}")
        return 0
    return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SecureNote Vault Pro (ChainGuard Client)")
    parser.add_argument("--server", default=DEFAULT_SERVER_URL, help="ChainGuard API base URL")
    parser.add_argument("--port", type=int, default=DEFAULT_CLIENT_PORT, help="Local client app port")
    parser.add_argument("--cli", action="store_true", help="Jalankan dalam mode CLI terminal")
    parser.add_argument("--no-window", action="store_true", help="Jalankan local UI server tanpa popup window")
    parser.add_argument("--key", default=None, help="License key (khusus mode --cli)")
    args = parser.parse_args()

    if args.cli:
        sys.exit(run_cli(server_url=args.server, key=args.key))
    run_desktop_app(server_url=args.server, client_port=args.port, no_window=args.no_window)

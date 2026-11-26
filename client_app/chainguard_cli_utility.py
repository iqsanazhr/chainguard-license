"""
ChainGuard CLI Utility — Example Software #2 Protected by ChainGuard License
============================================================================
Aplikasi klien nyata ke-2 dengan jendela Desktop Frameless bergaya macOS
(3 tombol traffic light merah-kuning-hijau di kiri atas) menggunakan pywebview:
1. Menghitung Hardware Device Fingerprint (SHA-256) lokal.
2. Memverifikasi lisensi blockchain + tanda tangan Ed25519 + anti-replay nonce.
3. Menegakkan Product-Scoped Entitlement (hanya menerima lisensi untuk
   "ChainGuard CLI Utility", menolak lisensi produk lain!).
4. Setelah terbuka, menyediakan macOS Cryptographic Security Terminal nyata
   (hash SHA-256/512, generate keypair Ed25519, inspect blockchain, live revoke check).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import requests
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

_ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from client_app.secure_note_vault import (
    ChainGuardClient,
    DEFAULT_SERVER_URL,
)

EXPECTED_PRODUCT = "ChainGuard CLI Utility"
DEFAULT_CLI_APP_PORT = 8012
STATE_FILE = Path(__file__).resolve().parent / "cli_utility_license_state.json"


def execute_crypto_command(
    raw_cmd: str,
    server_url: str,
    license_info: dict[str, Any],
    device_hash: str,
) -> tuple[str, bool]:
    """Executes real local Python cryptographic utility commands inside the unlocked terminal."""
    cmd = raw_cmd.strip()
    if not cmd:
        return "", False

    parts = cmd.split(" ", 1)
    verb = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""

    if verb == "help":
        return (
            "Perintah tersedia di ChainGuard CLI Utility:\n"
            "  hash <teks>     Hitung digest SHA-256 & SHA-512 secara lokal\n"
            "  keygen          Generate pasangan kunci Ed25519 baru (32-byte pub/priv)\n"
            "  inspect-chain   Audit integritas rantai blok langsung dari Authority Server\n"
            "  whoami          Tampilkan detail lisensi & hardware fingerprint aktif\n"
            "  verify          Jalankan Live Ed25519 Re-Verify (uji Kill-Switch revoke)\n"
            "  clear           Bersihkan layar terminal"
        ), False

    if verb == "hash":
        if not arg:
            return "Usage: hash <teks yang ingin di-hash>", False
        s256 = hashlib.sha256(arg.encode("utf-8")).hexdigest()
        s512 = hashlib.sha512(arg.encode("utf-8")).hexdigest()
        return f"INPUT   : {arg}\nSHA-256 : {s256}\nSHA-512 : {s512}", False

    if verb == "keygen":
        priv = Ed25519PrivateKey.generate()
        pub = priv.public_key()
        priv_hex = priv.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        ).hex()
        pub_hex = pub.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        ).hex()
        return (
            "Generated fresh Ed25519 Keypair (RFC 8032):\n"
            f"  PUBLIC  (32B): {pub_hex}\n"
            f"  PRIVATE (32B): {priv_hex}"
        ), False

    if verb == "whoami":
        return (
            f"Product         : {EXPECTED_PRODUCT}\n"
            f"Licensed Holder : {license_info.get('holder_name')}\n"
            f"License Key     : {license_info.get('license_key')}\n"
            f"Activated Block : #{license_info.get('block_index')}\n"
            f"Device SHA-256  : {device_hash}"
        ), False

    if verb == "inspect-chain":
        try:
            resp = requests.get(f"{server_url.rstrip('/')}/api/chain", timeout=6).json()
            status = "VALID ✓" if resp.get("chain_valid") else "TAMPER DETECTED ✕"
            lines = [
                f"Authority Chain Status : {status}",
                f"Total Blocks           : {resp.get('block_count')}",
                f"PoW Difficulty         : {'0' * int(resp.get('difficulty', 3))}...",
            ]
            for b in resp.get("blocks", [])[-4:]:
                lines.append(
                    f"  Block #{b['index']} | {b['tx_type']:<17} | {b['hash'][:16]}..."
                )
            return "\n".join(lines), False
        except Exception as exc:
            return f"ERROR: Tidak dapat menghubungi server ({exc})", False

    if verb == "verify":
        return "__TRIGGER_REVERIFY__", True

    return f"Unknown command '{verb}'. Ketik 'help' untuk melihat daftar perintah.", False


CLI_APP_HTML = """<!doctype html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ChainGuard CLI Utility</title>
  <style>
    :root {
      --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
      --canvas: #f7f6f3;
      --surface: #ffffff;
      --tonal: #fafaf9;
      --border: #e7e5e4;
      --ink: #1c1917;
      --muted: #57534e;
      --faint: #78716c;
    }
    * { box-sizing: border-box; scrollbar-width: thin; scrollbar-color: #d6d3d1 transparent; }
    *::-webkit-scrollbar { width: 6px; height: 6px; }
    *::-webkit-scrollbar-button { display: none; }
    *::-webkit-scrollbar-thumb { background: rgba(120,113,108,0.3); border-radius: 9999px; }

    html, body {
      margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", sans-serif;
      background: var(--canvas); color: var(--ink);
      -webkit-font-smoothing: antialiased;
    }

    .mono { font-family: ui-monospace, "SF Mono", "JetBrains Mono", Consolas, monospace; font-variant-numeric: tabular-nums; }

    /* Single Full-Bleed Frameless macOS Window (NO double window!) */
    .app-shell {
      width: 100vw; height: 100vh;
      display: flex; flex-direction: column;
      background: var(--canvas);
      border: 1px solid rgba(28, 25, 23, 0.12);
      overflow: hidden;
    }

    /* macOS Titlebar with 3 Traffic Light Dots on Left */
    .mac-titlebar {
      height: 44px; flex-shrink: 0;
      background: #f2f1ed;
      border-bottom: 1px solid var(--border);
      padding: 0 16px;
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      user-select: none;
    }

    .traffic-lights {
      display: inline-flex; align-items: center; gap: 8px; justify-self: start;
      -webkit-app-region: no-drag;
    }

    .dot-btn {
      width: 13px; height: 13px; border-radius: 9999px;
      border: 0.5px solid rgba(0, 0, 0, 0.14); padding: 0;
      display: inline-flex; align-items: center; justify-content: center;
      cursor: pointer; font-size: 9px; font-weight: 700; line-height: 1;
      color: transparent;
      transition: transform 120ms var(--ease-out), color 120ms ease;
    }
    .dot-btn:active { transform: scale(0.92); }
    .traffic-lights:hover .dot-btn { color: rgba(0, 0, 0, 0.58); }
    .dot-close { background: #ff5f56; }
    .dot-min   { background: #ffbd2e; }
    .dot-max   { background: #27c93f; }

    .title-center {
      display: inline-flex; align-items: center; gap: 7px;
      font-size: 12.5px; font-weight: 600; color: var(--ink);
    }
    .title-icon {
      width: 18px; height: 18px; border-radius: 5px;
      background: #1c1917; color: #fafaf9;
      font-size: 9px; font-weight: 700;
      display: inline-flex; align-items: center; justify-content: center;
    }

    .title-right { justify-self: end; display: inline-flex; align-items: center; gap: 8px; }
    .status-pill {
      padding: 3px 10px; border-radius: 999px; font-size: 10.5px; font-weight: 600; border: 1px solid transparent;
    }
    .pill-locked { background: #fff1f2; color: #be123c; border-color: #fecdd3; }
    .pill-ok     { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }

    .workspace { flex: 1; min-height: 0; display: flex; flex-direction: column; overflow: hidden; }

    /* LOCKED GATE */
    .locked-wrap {
      flex: 1; display: flex; align-items: center; justify-content: center; padding: 28px; overflow-y: auto;
    }
    .gate-container { width: 100%; max-width: 620px; display: flex; flex-direction: column; gap: 14px; }
    .alert-box {
      padding: 14px 16px; border-radius: 12px;
      background: #fff1f2; border: 1px solid #fecdd3; color: #be123c;
      font-size: 12.5px; line-height: 1.5;
    }
    .surface-card {
      background: #ffffff; border: 1px solid var(--border); border-radius: 16px;
      padding: 22px; box-shadow: 0 2px 12px rgba(28, 25, 23, 0.03);
    }
    label { display: block; font-size: 12px; font-weight: 600; color: var(--muted); margin-bottom: 6px; }
    .fp-box {
      background: var(--tonal); border: 1px solid var(--border); border-radius: 10px;
      padding: 10px 12px; font-size: 11.5px; word-break: break-all; margin-bottom: 16px;
    }
    .input-row { display: flex; align-items: center; gap: 8px; }
    input[type="text"] {
      width: 100%; padding: 10px 13px; font-size: 13px; border-radius: 10px;
      border: 1px solid var(--border); background: #ffffff; color: var(--ink); outline: none;
    }
    input[type="text"]:focus { border-color: #1c1917; }
    button.btn {
      cursor: pointer; border: none; border-radius: 999px; font-size: 12px; font-weight: 600;
      padding: 10px 18px; white-space: nowrap; flex-shrink: 0;
      transition: transform 140ms var(--ease-out), background-color 140ms ease;
    }
    button.btn:active { transform: scale(0.97); }
    .btn-primary { background: #1c1917; color: #ffffff; }
    .btn-primary:hover { background: #292524; }
    .btn-soft { background: #f5f5f4; color: #1c1917; border: 1px solid var(--border); }
    .btn-soft:hover { background: #eeece7; }
    .btn-danger { background: #fff1f2; color: #be123c; border: 1px solid #fecdd3; }

    /* UNLOCKED MACOS TERMINAL UTILITY */
    .term-layout { flex: 1; min-height: 0; display: flex; flex-direction: column; }
    .term-toolbar {
      padding: 10px 18px; background: #ffffff; border-bottom: 1px solid var(--border);
      display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; font-size: 12px;
    }
    .quick-chips {
      padding: 10px 18px; background: var(--canvas); border-bottom: 1px solid var(--border);
      display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
    }
    .chip {
      padding: 5px 11px; border-radius: 999px; font-size: 11px; font-weight: 500;
      background: #ffffff; border: 1px solid var(--border); color: var(--ink); cursor: pointer;
      transition: transform 120ms var(--ease-out), border-color 120ms ease;
    }
    .chip:hover { border-color: #1c1917; }
    .chip:active { transform: scale(0.97); }

    .terminal-screen {
      flex: 1; min-height: 0;
      background: #141312; color: #e7e5e4;
      padding: 16px 20px; overflow-y: auto;
      font-size: 12px; line-height: 1.65;
      white-space: pre-wrap; word-break: break-word;
    }
    .terminal-screen::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.2); }

    .terminal-prompt {
      background: #1c1917; border-top: 1px solid rgba(255,255,255,0.08);
      padding: 10px 16px; display: flex; align-items: center; gap: 10px;
    }
    .terminal-prompt input {
      background: transparent; border: none; color: #fafaf9; font-size: 12.5px; padding: 4px 0;
    }
    .terminal-prompt input:focus { border: none; }

    .statusbar {
      height: 30px; flex-shrink: 0; background: #f2f1ed; border-top: 1px solid var(--border);
      padding: 0 16px; display: flex; align-items: center; justify-content: space-between;
      font-size: 10.5px; color: var(--faint);
    }
    .hidden { display: none !important; }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- macOS Frameless Titlebar -->
    <div class="mac-titlebar pywebview-drag-region" ondblclick="winAction('toggle_maximize')">
      <div class="traffic-lights">
        <button class="dot-btn dot-close" title="Close" onclick="winAction('close')">×</button>
        <button class="dot-btn dot-min" title="Minimize" onclick="winAction('minimize')">−</button>
        <button class="dot-btn dot-max" title="Maximize / Restore" onclick="winAction('toggle_maximize')">+</button>
      </div>

      <div class="title-center">
        <span class="title-icon mono">&gt;_</span>
        <span>ChainGuard CLI Utility</span>
      </div>

      <div class="title-right">
        <span id="header-pill" class="status-pill pill-locked mono">LOCKED</span>
      </div>
    </div>

    <div class="workspace">
      <!-- LOCKED GATE -->
      <div id="view-locked" class="locked-wrap">
        <div class="gate-container">
          <div class="alert-box">
            <strong>CLI Utility Terkunci — Lisensi Khusus "ChainGuard CLI Utility" Diperlukan</strong><br/>
            <span id="locked-msg">Terbitkan lisensi untuk produk "ChainGuard CLI Utility" dari Web Dashboard (+ New License), lalu masukkan kunci di bawah. Kunci milik produk lain akan otomatis ditolak (Product-Scoped Entitlement).</span>
          </div>

          <div class="surface-card">
            <label>Hardware Device Fingerprint (Auto-Computed SHA-256)</label>
            <div id="fp-val" class="fp-box mono">Loading...</div>

            <label for="key-input">License Key (Target: ChainGuard CLI Utility)</label>
            <div class="input-row">
              <input id="key-input" class="mono" type="text" placeholder="CG-XXXX-XXXX-XXXX" />
              <button class="btn btn-primary" onclick="doActivate()">Activate &amp; Unlock</button>
            </div>

            <div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap;">
              <button class="btn btn-soft" style="padding:7px 14px;font-size:11.5px;" onclick="document.getElementById('key-input').value='CG-3C11-8B50-9E02';doActivate()">Tes Kunci Produk Lain (Ditolak)</button>
              <button class="btn btn-soft" style="padding:7px 14px;font-size:11.5px;" onclick="document.getElementById('key-input').value='CG-FAKE-9999-0000';doActivate()">Tes Fake Keygen</button>
            </div>
          </div>
        </div>
      </div>

      <!-- UNLOCKED TERMINAL -->
      <div id="view-unlocked" class="term-layout hidden">
        <div class="term-toolbar">
          <div style="color:#047857;">
            <strong>✓ Licensed to <span id="holder-name">-</span></strong>
            <span style="color:#78716c;margin:0 6px;">•</span>
            <span id="active-key" class="mono" style="color:#1c1917;">-</span>
            <span style="color:#78716c;margin:0 6px;">•</span>
            <span class="mono" style="color:#57534e;">Block #<span id="active-block">-</span></span>
          </div>
          <div style="display:flex;gap:8px;">
            <button class="btn btn-soft" style="padding:6px 13px;font-size:11.5px;" onclick="doReverify()">Re-Verify Live (Check Revoke)</button>
            <button class="btn btn-danger" style="padding:6px 13px;font-size:11.5px;" onclick="doLockLocal()">Lock CLI</button>
          </div>
        </div>

        <div class="quick-chips mono">
          <span style="font-size:10px;color:#78716c;margin-right:4px;">QUICK CMD:</span>
          <button class="chip" onclick="runCmd('whoami')">whoami</button>
          <button class="chip" onclick="runCmd('keygen')">keygen (Ed25519)</button>
          <button class="chip" onclick="runCmd('hash Keamanan Informasi Unsoed')">hash &lt;teks&gt;</button>
          <button class="chip" onclick="runCmd('inspect-chain')">inspect-chain</button>
          <button class="chip" onclick="runCmd('verify')">verify (Live)</button>
          <button class="chip" onclick="runCmd('help')">help</button>
        </div>

        <div id="term-out" class="terminal-screen mono">ChainGuard Cryptographic CLI Utility v1.0 — Ed25519 License Verified.
Ketik 'help' atau klik salah satu Quick Command di atas.
</div>

        <form class="terminal-prompt mono" onsubmit="event.preventDefault(); const i=document.getElementById('cmd-in'); runCmd(i.value); i.value='';">
          <span style="color:#10b981;font-weight:700;">chainguard@vault ~ %</span>
          <input id="cmd-in" class="mono" type="text" placeholder="Ketik perintah (mis. keygen, hash hello, inspect-chain, verify)..." autocomplete="off" />
        </form>
      </div>
    </div>

    <footer class="statusbar mono">
      <span id="meta-server">Authority: -</span>
      <span id="meta-device">Device: -</span>
    </footer>
  </div>

  <script>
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
      } else {
        unlocked.classList.add("hidden");
        locked.classList.remove("hidden");
        pill.className = "status-pill pill-locked mono";
        pill.textContent = "LOCKED";
        if (data.message) document.getElementById("locked-msg").textContent = data.message;
      }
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
        appendOut("verify", "✓ Live Ed25519 Signature & Blockchain check PASSED!");
      } else {
        renderState(data);
      }
    }

    async function doLockLocal() {
      const res = await fetch("/local/lock", { method: "POST" });
      renderState(await res.json());
    }

    function appendOut(cmd, text) {
      const out = document.getElementById("term-out");
      out.textContent += `\nchainguard@vault ~ % ${cmd}\n${text}\n`;
      out.scrollTop = out.scrollHeight;
    }

    async function runCmd(cmd) {
      const clean = cmd.trim();
      if (!clean) return;
      if (clean.toLowerCase() === "clear") {
        document.getElementById("term-out").textContent = "";
        return;
      }
      const res = await fetch("/local/exec", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ command: clean })
      });
      const data = await res.json();
      if (data.reverify) {
        await doReverify();
        return;
      }
      if (!data.unlocked) {
        renderState(data);
        return;
      }
      appendOut(clean, data.output);
    }

    loadState();
  </script>
</body>
</html>
"""


def run_cli_utility_app(
    server_url: str,
    client_port: int = DEFAULT_CLI_APP_PORT,
    no_window: bool = False,
) -> None:
    client = ChainGuardClient(server_url=server_url)
    session: dict[str, Any] = {
        "unlocked": False,
        "license_key": None,
        "holder_name": None,
        "block_index": None,
        "message": None,
    }

    def enforce_product_scope(payload: dict[str, Any]) -> tuple[bool, str]:
        prod = str(payload.get("product", ""))
        if prod != EXPECTED_PRODUCT:
            return (
                False,
                f"PRODUCT_MISMATCH: Kunci ini terdaftar untuk '{prod}', bukan '{EXPECTED_PRODUCT}'.",
            )
        return True, "OK"

    # Auto-check saved license state on launch
    if STATE_FILE.exists():
        try:
            saved = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            saved_key = saved.get("license_key", "")
            ok, msg, payload = client.verify_live(saved_key)
            if ok:
                prod_ok, prod_msg = enforce_product_scope(payload)
                if prod_ok:
                    session.update(
                        {
                            "unlocked": True,
                            "license_key": saved_key,
                            "holder_name": payload.get("holder_name", saved.get("holder_name")),
                            "block_index": payload.get("block_index", saved.get("block_index")),
                            "message": msg,
                        }
                    )
                else:
                    session["message"] = prod_msg
            else:
                session["message"] = f"Verifikasi otomatis ditolak — {msg}"
                session["license_key"] = saved_key
        except Exception:
            pass

    def build_state_payload() -> dict[str, Any]:
        return {
            "unlocked": session["unlocked"],
            "license_key": session["license_key"],
            "prefill_key": session["license_key"] or "",
            "holder_name": session["holder_name"],
            "block_index": session["block_index"],
            "message": session["message"],
            "server_url": client.server_url,
            "device_hash": client.device_hash,
            "device_label": client.device_label,
        }

    class LocalCliHandler(BaseHTTPRequestHandler):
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
                raw = CLI_APP_HTML.encode("utf-8")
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
                    prod_ok, prod_msg = enforce_product_scope(payload)
                    if not prod_ok:
                        session.update(
                            {
                                "unlocked": False,
                                "license_key": key,
                                "message": f"AKSES DITOLAK — {prod_msg}",
                            }
                        )
                    else:
                        STATE_FILE.write_text(
                            json.dumps(
                                {
                                    "license_key": key,
                                    "holder_name": payload.get("holder_name", "Licensed User"),
                                    "product": EXPECTED_PRODUCT,
                                    "block_index": payload.get("block_index"),
                                    "device_hash": client.device_hash,
                                },
                                indent=2,
                            ),
                            encoding="utf-8",
                        )
                        session.update(
                            {
                                "unlocked": True,
                                "license_key": key,
                                "holder_name": payload.get("holder_name", "Licensed User"),
                                "block_index": payload.get("block_index"),
                                "message": msg,
                            }
                        )
                else:
                    session.update(
                        {
                            "unlocked": False,
                            "license_key": key,
                            "message": f"AKSES DITOLAK — {msg}",
                        }
                    )
                self._send_json(build_state_payload())
            elif self.path == "/local/reverify":
                key = session.get("license_key") or ""
                ok, msg, payload = client.verify_live(key)
                prod_ok, prod_msg = enforce_product_scope(payload) if ok else (False, msg)
                if not ok or not prod_ok:
                    session.update(
                        {
                            "unlocked": False,
                            "message": f"LIVE KILL-SWITCH TRIGGERED — {prod_msg if ok else msg}",
                        }
                    )
                else:
                    session["message"] = msg
                self._send_json(build_state_payload())
            elif self.path == "/local/lock":
                session.update(
                    {
                        "unlocked": False,
                        "message": "CLI Utility dikunci manual. Masukkan License Key untuk membuka kembali.",
                    }
                )
                self._send_json(build_state_payload())
            elif self.path == "/local/exec":
                if not session["unlocked"]:
                    self._send_json(build_state_payload(), code=403)
                    return
                cmd = str(body.get("command", ""))
                output, trigger_reverify = execute_crypto_command(
                    cmd,
                    server_url=client.server_url,
                    license_info=session,
                    device_hash=client.device_hash,
                )
                self._send_json(
                    {
                        "unlocked": True,
                        "output": output,
                        "reverify": trigger_reverify,
                    }
                )
            else:
                self.send_error(404)

    httpd = ThreadingHTTPServer(("127.0.0.1", client_port), LocalCliHandler)
    app_url = f"http://127.0.0.1:{client_port}"
    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()

    print("============================================================")
    print("  ChainGuard CLI Utility v1.0 — macOS Frameless Desktop App")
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
            title="ChainGuard CLI Utility",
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
        print("  Status           : Jendela frameless macOS dibuka!", flush=True)
        webview.start()
    except Exception as exc:
        print(f"  [Info] Fallback ke browser ({exc}). Buka {app_url}", flush=True)
        webbrowser.open(app_url)
        try:
            server_thread.join()
        except KeyboardInterrupt:
            pass
    finally:
        httpd.shutdown()
        httpd.server_close()
        print("  ChainGuard CLI Utility ditutup dengan aman.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ChainGuard CLI Utility (Protected Client #2)")
    parser.add_argument("--server", default=DEFAULT_SERVER_URL, help="ChainGuard API base URL")
    parser.add_argument("--port", type=int, default=DEFAULT_CLI_APP_PORT, help="Local client app port")
    parser.add_argument("--no-window", action="store_true", help="Jalankan local UI server tanpa popup window")
    args = parser.parse_args()
    run_cli_utility_app(server_url=args.server, client_port=args.port, no_window=args.no_window)

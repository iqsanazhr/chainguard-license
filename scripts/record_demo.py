"""
Automated HD Demo Video Recorder for ChainGuard License + 2 Example Software Apps
=================================================================================
Meremote browser nyata (Playwright Chromium) terhadap:
  1. ChainGuard Web Dashboard & Blockchain Engine (FastAPI + React)
  2. Example Software #1: SecureNote Vault Pro (macOS Frameless UI + AES-256-GCM)
  3. Example Software #2: ChainGuard CLI Utility (macOS Frameless UI + Ed25519)

Dilengkapi injeksi Kursor Visual macOS (SVG + animasi glide + click ripple ring)
sehingga setiap gerakan dan klik terlihat sangat jelas di seluruh rekaman MP4!
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, Page, sync_playwright

PROJECT_ROOT = Path(r"D:\chainguard-license")
VENV_PYTHON = PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"
VENV_UVICORN = PROJECT_ROOT / ".venv" / "Scripts" / "uvicorn.exe"
OUT_DIR = PROJECT_ROOT / "demo_videos"
RAW_DIR = OUT_DIR / "_raw_webm"

SERVER_PORT = 8015
VAULT_PORT = 8016
CLI_PORT = 8017

SERVER_URL = f"http://127.0.0.1:{SERVER_PORT}"
VAULT_URL = f"http://127.0.0.1:{VAULT_PORT}"
CLI_URL = f"http://127.0.0.1:{CLI_PORT}"

VIEWPORT = {"width": 1440, "height": 900}

CURSOR_INIT_SCRIPT = r"""
(() => {
  if (window.__cgCursorInstalled) return;
  window.__cgCursorInstalled = true;

  const install = () => {
    if (document.getElementById('cg-demo-cursor')) return;
    const style = document.createElement('style');
    style.textContent = `
      #cg-demo-cursor {
        position: fixed;
        top: 0;
        left: 0;
        width: 28px;
        height: 28px;
        pointer-events: none;
        z-index: 2147483647;
        transform: translate3d(-100px, -100px, 0);
        filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.35));
        will-change: transform;
      }
      .cg-demo-ripple {
        position: fixed;
        width: 34px;
        height: 34px;
        margin-left: -17px;
        margin-top: -17px;
        border-radius: 9999px;
        border: 2.5px solid #1c1917;
        background: rgba(28, 25, 23, 0.14);
        pointer-events: none;
        z-index: 2147483646;
        transform: scale(0.35);
        opacity: 0.95;
        animation: cgRippleOut 420ms cubic-bezier(0.23, 1, 0.32, 1) forwards;
      }
      @keyframes cgRippleOut {
        to {
          transform: scale(1.65);
          opacity: 0;
        }
      }
    `;
    document.head.appendChild(style);

    const cursor = document.createElement('div');
    cursor.id = 'cg-demo-cursor';
    cursor.innerHTML = `
      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4.5 2.5L19.5 12.2L12.6 13.7L9.3 20.5L4.5 2.5Z"
              fill="#111111" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
      </svg>
    `;
    document.body.appendChild(cursor);

    window.addEventListener('mousemove', (e) => {
      cursor.style.transform = `translate3d(${e.clientX - 3}px, ${e.clientY - 2}px, 0)`;
    }, true);

    window.addEventListener('mousedown', (e) => {
      cursor.style.transform = `translate3d(${e.clientX - 3}px, ${e.clientY - 2}px, 0) scale(0.86)`;
      const r = document.createElement('div');
      r.className = 'cg-demo-ripple';
      r.style.left = e.clientX + 'px';
      r.style.top = e.clientY + 'px';
      document.body.appendChild(r);
      setTimeout(() => r.remove(), 460);
    }, true);

    window.addEventListener('mouseup', (e) => {
      cursor.style.transform = `translate3d(${e.clientX - 3}px, ${e.clientY - 2}px, 0) scale(1)`;
    }, true);
  };

  if (document.body) install();
  else window.addEventListener('DOMContentLoaded', install);
})();
"""


def find_ffmpeg() -> Path:
    venv_ff = sorted(
        (PROJECT_ROOT / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries").glob(
            "ffmpeg*.exe"
        )
    )
    if venv_ff:
        return venv_ff[-1]
    try:
        import imageio_ffmpeg

        return Path(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception:
        pass
    env_ff = shutil.which("ffmpeg")
    if env_ff:
        return Path(env_ff)
    raise FileNotFoundError("Full H.264 ffmpeg tidak ditemukan!")


def wait_http(url: str, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.3)
    raise RuntimeError(f"Service timeout at {url}")


class SmoothPointer:
    """Drives Playwright mouse along an eased trajectory so the cursor glides naturally."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.x = 720.0
        self.y = 450.0
        self.page.mouse.move(self.x, self.y)

    def move_to(self, tx: float, ty: float, duration_ms: int = 420) -> None:
        steps = max(12, duration_ms // 16)
        sx, sy = self.x, self.y
        for i in range(1, steps + 1):
            t = i / steps
            # Ease-out cubic
            eased = 1 - math.pow(1 - t, 3)
            nx = sx + (tx - sx) * eased
            ny = sy + (ty - sy) * eased
            self.page.mouse.move(nx, ny)
            time.sleep(0.014)
        self.x, self.y = tx, ty

    def click_locator(self, selector_or_loc: Any, pause_after: float = 0.65) -> None:
        loc = (
            self.page.locator(selector_or_loc).first
            if isinstance(selector_or_loc, str)
            else selector_or_loc.first
        )
        loc.scroll_into_view_if_needed()
        box = loc.bounding_box()
        if not box:
            loc.click()
            time.sleep(pause_after)
            return
        tx = box["x"] + box["width"] / 2
        ty = box["y"] + box["height"] / 2
        self.move_to(tx, ty)
        time.sleep(0.12)
        self.page.mouse.down()
        time.sleep(0.07)
        self.page.mouse.up()
        time.sleep(pause_after)

    def hover_locator(self, selector_or_loc: Any, pause_after: float = 0.5) -> None:
        loc = (
            self.page.locator(selector_or_loc).first
            if isinstance(selector_or_loc, str)
            else selector_or_loc.first
        )
        loc.scroll_into_view_if_needed()
        box = loc.bounding_box()
        if box:
            self.move_to(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        time.sleep(pause_after)

    def fill_human(self, selector_or_loc: Any, text: str, pause_after: float = 0.35) -> None:
        loc = (
            self.page.locator(selector_or_loc).first
            if isinstance(selector_or_loc, str)
            else selector_or_loc.first
        )
        self.click_locator(loc, pause_after=0.15)
        self.page.keyboard.press("Control+A")
        self.page.keyboard.press("Backspace")
        self.page.keyboard.type(text, delay=28)
        time.sleep(pause_after)


def record_scene(
    browser: Browser,
    scene_name: str,
    action_fn: Any,
    size: dict[str, int] | None = None,
) -> tuple[Path, Any]:
    vp = size or VIEWPORT
    ctx = browser.new_context(
        viewport=vp,
        record_video_dir=str(RAW_DIR),
        record_video_size=vp,
        device_scale_factor=1,
    )
    ctx.add_init_script(CURSOR_INIT_SCRIPT)
    page = ctx.new_page()
    result = None
    try:
        result = action_fn(page)
        time.sleep(0.6)
    finally:
        video = page.video
        ctx.close()
        raw_path = Path(video.path())
    target_webm = RAW_DIR / f"{scene_name}.webm"
    if target_webm.exists():
        target_webm.unlink()
    raw_path.rename(target_webm)
    print(f"  [REC] Saved raw clip -> {target_webm.name}")
    return target_webm, result


def convert_to_mp4(ffmpeg: Path, webm_path: Path, mp4_path: Path) -> None:
    cmd = [
        str(ffmpeg),
        "-y",
        "-i",
        str(webm_path),
        "-vf",
        "scale=1440:900:force_original_aspect_ratio=decrease,pad=1440:900:(ow-iw)/2:(oh-ih)/2:color=#F7F6F3,fps=30",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg convert failed for {webm_path}: {res.stderr[-500:]}")
    print(f"  [MP4] Exported -> {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)")


def concat_master_mp4(ffmpeg: Path, mp4_clips: list[Path], master_path: Path) -> None:
    list_file = RAW_DIR / "concat_list.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in mp4_clips]
    list_file.write_text("\n".join(lines), encoding="utf-8")
    cmd = [
        str(ffmpeg),
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(list_file),
        "-c",
        "copy",
        "-movflags",
        "+faststart",
        str(master_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg concat failed: {res.stderr[-500:]}")
    print(f"\n[MASTER] Created {master_path} ({master_path.stat().st_size // 1024} KB)")


def reset_clean_demo_state() -> None:
    """Clears runtime demo state in D:\\chainguard-license so every scene starts clean."""
    data_dir = PROJECT_ROOT / "data"
    if data_dir.exists():
        shutil.rmtree(data_dir, ignore_errors=True)
    for fname in (
        "client_license_state.json",
        "cli_utility_license_state.json",
        "vault_notes.enc.json",
    ):
        p = PROJECT_ROOT / "client_app" / fname
        if p.exists():
            p.unlink()


def main() -> None:
    ffmpeg = find_ffmpeg()
    print(f"[*] Using FFmpeg: {ffmpeg}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if RAW_DIR.exists():
        shutil.rmtree(RAW_DIR, ignore_errors=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    reset_clean_demo_state()

    # Launch real backend + both real Python client apps in headless UI mode
    procs: list[subprocess.Popen[Any]] = []
    try:
        print(f"[*] Starting ChainGuard API Server on port {SERVER_PORT}...")
        p_server = subprocess.Popen(
            [
                str(VENV_UVICORN),
                "server.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(SERVER_PORT),
            ],
            cwd=str(PROJECT_ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        procs.append(p_server)
        wait_http(f"{SERVER_URL}/api/health", timeout=25)

        print(f"[*] Starting Example App #1 (SecureNote Vault Pro) on port {VAULT_PORT}...")
        p_vault = subprocess.Popen(
            [
                str(VENV_PYTHON),
                "client_app\\secure_note_vault.py",
                "--server",
                SERVER_URL,
                "--port",
                str(VAULT_PORT),
                "--no-window",
            ],
            cwd=str(PROJECT_ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        procs.append(p_vault)
        wait_http(f"{VAULT_URL}/local/state", timeout=15)

        print(f"[*] Starting Example App #2 (ChainGuard CLI Utility) on port {CLI_PORT}...")
        p_cli = subprocess.Popen(
            [
                str(VENV_PYTHON),
                "client_app\\chainguard_cli_utility.py",
                "--server",
                SERVER_URL,
                "--port",
                str(CLI_PORT),
                "--no-window",
            ],
            cwd=str(PROJECT_ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        procs.append(p_cli)
        wait_http(f"{CLI_URL}/local/state", timeout=15)

        print("[*] All 3 real processes ONLINE! Starting HD Playwright recording...\n")

        shared: dict[str, str] = {}
        raw_clips: list[tuple[str, Path]] = []

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)

            # ----------------------------------------------------------------
            # SCENE 1: Overview, Command Palette (⌘K), & Issue CLI License
            # ----------------------------------------------------------------
            def scene_01(page: Page) -> str:
                page.goto(SERVER_URL, wait_until="networkidle")
                time.sleep(0.9)
                ptr = SmoothPointer(page)

                # Inspect overview metrics & live snapshot
                ptr.hover_locator("text=Total Licenses", pause_after=0.5)
                ptr.hover_locator("text=Node-Locked Active", pause_after=0.5)
                ptr.hover_locator("text=Live Cryptographic Verification Snapshot", pause_after=0.8)

                # Open Command Palette via top Search bar
                ptr.click_locator("button:has-text('Search licenses, blocks, actions')", pause_after=0.9)
                ptr.hover_locator("text=Issue New License (Ed25519)", pause_after=0.5)
                # Click Issue New License from Command Palette -> opens IssueLicenseModal!
                ptr.click_locator("button:has-text('Issue New License (Ed25519)')", pause_after=0.7)

                # Fill Issue License Modal for ChainGuard CLI Utility
                ptr.fill_human("input[placeholder='Contoh: Iqsan Nuryadi']", "Iqsan Nuryadi")
                ptr.fill_human("input[placeholder='contoh@mhs.unsoed.ac.id']", "iqsan.nuryadi@mhs.unsoed.ac.id")

                # Open Custom Editorial Dropdown and select ChainGuard CLI Utility
                modal_combo = page.locator("div.cg-modal-enter button[role='combobox']")
                ptr.click_locator(modal_combo, pause_after=0.7)
                ptr.click_locator("button[role='option']:has-text('ChainGuard CLI Utility')", pause_after=0.6)

                # Submit -> mines new block!
                ptr.click_locator("div.cg-modal-enter button[type='submit']", pause_after=1.4)

                # Capture newly issued CLI license key
                issued_key = page.locator("div.cg-modal-enter span.font-mono-code.text-sm").first.inner_text().strip()
                ptr.click_locator("div.cg-modal-enter button:has-text('Copy')", pause_after=0.8)
                ptr.click_locator("div.cg-modal-enter button:has-text('Done')", pause_after=0.9)
                return issued_key

            clip1, cli_key = record_scene(browser, "01_Overview_dan_Issue_License", scene_01)
            shared["cli_key"] = cli_key
            print(f"    -> Captured newly issued CLI key: {cli_key}")
            raw_clips.append(("01_Overview_dan_Issue_License", clip1))

            # ----------------------------------------------------------------
            # SCENE 2: Licenses & Seats + Slide-Over Cryptographic Drawer
            # ----------------------------------------------------------------
            def scene_02(page: Page) -> None:
                page.goto(SERVER_URL, wait_until="networkidle")
                time.sleep(0.5)
                ptr = SmoothPointer(page)

                ptr.click_locator("aside button:has-text('Licenses & Seats')", pause_after=0.9)
                # Filter tabs demo
                ptr.click_locator("button:has-text('Active')", pause_after=0.6)
                ptr.click_locator("button:has-text('Issued')", pause_after=0.6)
                ptr.click_locator("button:has-text('All')", pause_after=0.7)

                # Reveal masked key on first row
                ptr.click_locator("button[title='Reveal key']", pause_after=0.7)
                # Open Slide-Over Cryptographic Inspector Drawer on CG-9F4A-2C8E-7B1D
                row_dina = page.locator("tr:has-text('Dina Kartika')")
                ptr.click_locator(row_dina.locator("button:has-text('Inspect')"), pause_after=1.4)
                ptr.hover_locator("text=Hardware Device Fingerprint (SHA-256)", pause_after=0.7)
                ptr.hover_locator("text=Latest Ed25519 Digital Signature", pause_after=0.8)
                ptr.click_locator("button:has-text('Done')", pause_after=0.6)

            clip2, _ = record_scene(browser, "02_Licenses_dan_Cryptographic_Inspector", scene_02)
            raw_clips.append(("02_Licenses_dan_Cryptographic_Inspector", clip2))

            # ----------------------------------------------------------------
            # SCENE 3: Example Software #1 — SecureNote Vault Pro (macOS UI)
            # ----------------------------------------------------------------
            def scene_03(page: Page) -> None:
                page.goto(VAULT_URL, wait_until="networkidle")
                time.sleep(0.9)
                ptr = SmoothPointer(page)

                # Show macOS traffic lights & Hardware Device Fingerprint
                ptr.hover_locator(".traffic-lights", pause_after=0.6)
                ptr.hover_locator("#fp-val", pause_after=0.7)

                # Case 1: Fake Keygen -> Denied
                ptr.click_locator("button:has-text('Tes Fake Keygen')", pause_after=1.3)
                # Case 2: Revoked Key -> Denied
                ptr.click_locator("button:has-text('Tes Revoked Key')", pause_after=1.3)

                # Case 3: Legitimate Activation with CG-3C11-8B50-9E02
                ptr.fill_human("#key-input", "CG-3C11-8B50-9E02")
                ptr.click_locator("button:has-text('Activate & Unlock')", pause_after=1.4)

                # Create & save AES-256-GCM Encrypted Note
                ptr.fill_human("#note-title", "Kredensial Server Produksi")
                ptr.fill_human(
                    "#note-body",
                    "DB_HOST=10.12.0.45\nAPI_KEY=sk_live_chainguard_verified_2026\nStatus: Terenkripsi AES-256-GCM lokal!",
                )
                ptr.click_locator("button:has-text('Save Encrypted Note')", pause_after=1.4)

            clip3, _ = record_scene(browser, "03_ExampleApp1_SecureNote_Vault", scene_03)
            raw_clips.append(("03_ExampleApp1_SecureNote_Vault", clip3))

            # ----------------------------------------------------------------
            # SCENE 4: Live Revocation Kill-Switch (Web -> Vault Auto-Locks!)
            # ----------------------------------------------------------------
            def scene_04(page: Page) -> None:
                # Step A: Revoke CG-3C11-8B50-9E02 on Web Dashboard
                page.goto(SERVER_URL, wait_until="networkidle")
                time.sleep(0.5)
                ptr = SmoothPointer(page)
                ptr.click_locator("aside button:has-text('Licenses & Seats')", pause_after=0.8)

                row_budi = page.locator("tr:has-text('Budi Santoso')")
                ptr.click_locator(row_budi.locator("button:has-text('Revoke')"), pause_after=0.8)
                ptr.click_locator("button:has-text('Mine LICENSE_REVOKED Block')", pause_after=1.3)

                # Step B: Jump to SecureNote Vault Pro & click Re-Verify Live -> LOCKED!
                page.goto(VAULT_URL, wait_until="networkidle")
                time.sleep(0.8)
                # Already auto-verified or click Re-Verify if still unlocked
                if page.locator("button:has-text('Re-Verify Live')").is_visible():
                    ptr.click_locator("button:has-text('Re-Verify Live')", pause_after=1.6)
                else:
                    ptr.hover_locator("#locked-msg", pause_after=1.8)

            clip4, _ = record_scene(browser, "04_Live_Revocation_KillSwitch", scene_04)
            raw_clips.append(("04_Live_Revocation_KillSwitch", clip4))

            # ----------------------------------------------------------------
            # SCENE 5: Example Software #2 — ChainGuard CLI Utility (macOS UI)
            # ----------------------------------------------------------------
            def scene_05(page: Page) -> None:
                page.goto(CLI_URL, wait_until="networkidle")
                time.sleep(0.9)
                ptr = SmoothPointer(page)

                ptr.hover_locator(".traffic-lights", pause_after=0.5)
                # Product-Scoped Rejection test (wrong product key)
                ptr.click_locator("button:has-text('Tes Kunci Produk Lain')", pause_after=1.4)

                # Activate with newly issued ChainGuard CLI Utility key
                ptr.fill_human("#key-input", shared["cli_key"])
                ptr.click_locator("button:has-text('Activate & Unlock')", pause_after=1.3)

                # Run real cryptographic terminal utilities
                ptr.click_locator("button.chip:has-text('whoami')", pause_after=1.0)
                ptr.click_locator("button.chip:has-text('keygen')", pause_after=1.1)
                ptr.click_locator("button.chip:has-text('hash')", pause_after=1.1)
                ptr.click_locator("button.chip:has-text('inspect-chain')", pause_after=1.4)

            clip5, _ = record_scene(browser, "05_ExampleApp2_ChainGuard_CLI_Utility", scene_05)
            raw_clips.append(("05_ExampleApp2_ChainGuard_CLI_Utility", clip5))

            # ----------------------------------------------------------------
            # SCENE 6: Red-Team Attack Playground (4 Live Attack Vectors)
            # ----------------------------------------------------------------
            def scene_06(page: Page) -> None:
                page.goto(SERVER_URL, wait_until="networkidle")
                time.sleep(0.5)
                ptr = SmoothPointer(page)

                ptr.click_locator("aside button:has-text('Attack Playground')", pause_after=0.8)
                ptr.click_locator("button:has-text('1. Legitimate Verification')", pause_after=1.2)
                ptr.click_locator("button:has-text('2. Fake Keygen Injection')", pause_after=1.2)
                ptr.click_locator("button:has-text('3. License Sharing / Device Cloning')", pause_after=1.3)
                ptr.click_locator("button:has-text('4. Revoked License Re-Use')", pause_after=1.3)
                ptr.hover_locator("text=Security Audit Feed", pause_after=1.0)

            clip6, _ = record_scene(browser, "06_RedTeam_Attack_Playground", scene_06)
            raw_clips.append(("06_RedTeam_Attack_Playground", clip6))

            # ----------------------------------------------------------------
            # SCENE 7: Blockchain Ledger Validation & Tamper Detection + Fail-Closed + Restore
            # ----------------------------------------------------------------
            def scene_07(page: Page) -> None:
                page.goto(SERVER_URL, wait_until="networkidle")
                time.sleep(0.5)
                ptr = SmoothPointer(page)

                ptr.click_locator("aside button:has-text('Blockchain Ledger')", pause_after=0.9)
                # Inspect valid blocks & prev_hash links (target .cg-block-card specifically!)
                ptr.click_locator("button.cg-block-card:has-text('Block #2')", pause_after=0.9)
                ptr.hover_locator("text=Current Block Hash (SHA-256)", pause_after=0.6)
                ptr.hover_locator("text=Ed25519 Verified", pause_after=0.7)

                # SIMULATE DIRECT DISK TAMPER ON BLOCK #2!
                ptr.click_locator("button:has-text('Simulate Tamper Block #2')", pause_after=1.8)
                ptr.hover_locator("text=TAMPER DETECTED", pause_after=0.9)
                ptr.hover_locator("text=SHA-256 block hash mismatch", pause_after=1.0)

                # Prove Fail-Closed on Example Software #2 (CLI Utility rejects even valid license while ledger is tampered!)
                page.goto(CLI_URL, wait_until="networkidle")
                time.sleep(0.7)
                if page.locator("button:has-text('Re-Verify Live')").is_visible():
                    ptr.click_locator("button:has-text('Re-Verify Live')", pause_after=1.5)
                else:
                    ptr.hover_locator("#locked-msg", pause_after=1.6)

                # Return to Blockchain Ledger & Restore Clean Ledger -> 100% VALID again!
                page.goto(SERVER_URL, wait_until="networkidle")
                time.sleep(0.5)
                ptr.click_locator("aside button:has-text('Blockchain Ledger')", pause_after=0.8)
                ptr.click_locator("button:has-text('Restore Clean Ledger')", pause_after=1.6)
                ptr.hover_locator("text=Ledger Integrity Verified", pause_after=1.0)

            clip7, _ = record_scene(browser, "07_Blockchain_Validation_dan_Tamper_Detection", scene_07)
            raw_clips.append(("07_Blockchain_Validation_dan_Tamper_Detection", clip7))

            browser.close()

        # Convert every clip to universal H.264 MP4 and concat into 1 master demo video
        print("\n[*] Converting clips to H.264 MP4 (1440x900 @ 30fps)...")
        mp4_paths: list[Path] = []
        for name, webm_path in raw_clips:
            mp4_path = OUT_DIR / f"{name}.mp4"
            convert_to_mp4(ffmpeg, webm_path, mp4_path)
            mp4_paths.append(mp4_path)

        master_mp4 = OUT_DIR / "00_FULL_DEMO_ChainGuard.mp4"
        concat_master_mp4(ffmpeg, mp4_paths, master_mp4)

        # Clean up temporary raw webm folder
        shutil.rmtree(RAW_DIR, ignore_errors=True)
        print("\n✅ ALL DEMO VIDEOS RECORDED & VERIFIED SUCCESSFULLY!")
        for p in [master_mp4, *mp4_paths]:
            print(f"   - {p} ({p.stat().st_size // 1024} KB)")

    finally:
        for p in procs:
            try:
                p.terminate()
                p.wait(timeout=4)
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass


if __name__ == "__main__":
    main()

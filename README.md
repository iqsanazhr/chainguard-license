<div align="center">

  <img src="assets/logo-cg.svg" alt="ChainGuard License Logo" width="104" height="104"/>

  # 🔐 ChainGuard License — Blockchain Anti-Crack Software Licensing

  **Sistem lisensi perangkat lunak anti-crack berbasis Blockchain `SHA-256` Proof-of-Work, tanda tangan digital kurva eliptik `Ed25519` (RFC 8032), deteksi manipulasi data *fail-closed* 4-lapis, konsol web React *Warm Editorial*, serta dua aplikasi klien desktop nyata berenkripsi `AES-256-GCM`.**

  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
    <img src="https://img.shields.io/badge/FastAPI-REST_Engine-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
    <img src="https://img.shields.io/badge/React_19-TypeScript-3178C6?style=for-the-badge&logo=react&logoColor=white" alt="React TypeScript"/>
    <img src="https://img.shields.io/badge/Tailwind_CSS-v4.0-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind CSS"/>
    <img src="https://img.shields.io/badge/Crypto-Ed25519_%2B_SHA--256-0F766E?style=for-the-badge" alt="Ed25519 SHA-256"/>
    <img src="https://img.shields.io/badge/Client_Apps-pywebview_AES--256--GCM-1C1917?style=for-the-badge" alt="AES-256-GCM"/>
  </p>

  <br/>

  <img src="docs/screenshots/hero_showcase.png" alt="ChainGuard License Hero Showcase" width="100%"/>

</div>

---

## 🎬 Keynote Video & Live Demo Showcase

<div align="center">

  <img src="docs/motion/chainguard_keynote_preview.gif" alt="ChainGuard License Apple 2026 Keynote Video Demo Preview" width="100%"/>

  <sub><b>ChainGuard Apple 2026 Keynote Demo (02:44 Full HD 1080p)</b> — Diedit di <b>FilmCraft</b> dengan bingkai <i>1:1 macOS Sequoia &amp; Safari</i>: penerbitan lisensi <code>Ed25519</code>, aktivasi <i>SecureNote Vault Pro</i> (<code>AES-256-GCM</code>), <i>Live Revocation Kill-Switch</i>, <i>ChainGuard CLI Utility</i>, <i>Red-Team Attack Playground</i>, hingga deteksi manipulasi paksa Blok #2 &amp; <i>Clean Restore</i>.</sub>

</div>

---

## 🖥️ Galeri Tampilan Sistem

Seluruh tangkapan layar berikut diambil langsung dari eksekusi *live* server otoritas ChainGuard, konsol web React, dan kedua aplikasi klien desktop nyata (`pywebview` frameless bergaya macOS).

### 1. Web Portal Vendor & Manajemen Lisensi

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/01_overview_dashboard.jpg" alt="Overview Dashboard" width="440"/><br/>
      <b>Licensing &amp; Verification Overview</b><br/>
      <sub>KPI real-time, status integritas ledger &amp; <i>Quick Issue</i></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/02_issue_license_modal.jpg" alt="Issue New License Modal" width="440"/><br/>
      <b>Command Palette (<code>⌘K</code>) &amp; Issue License</b><br/>
      <sub>Penandatanganan privat <code>Ed25519</code> + penambangan PoW</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/03_licenses_table.jpg" alt="Licenses & Bound Devices" width="440"/><br/>
      <b>Licenses &amp; Bound Devices</b><br/>
      <sub>Filter status, masking kunci &amp; kendali <i>Revoke</i></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/04_provenance_inspector.jpg" alt="Cryptographic Provenance Inspector" width="440"/><br/>
      <b>Cryptographic Provenance Inspector</b><br/>
      <sub>Hardware fingerprint <code>SHA-256</code>, tanda tangan <code>Ed25519</code> &amp; riwayat blok</sub>
    </td>
  </tr>
</table>

### 2. Dua Aplikasi Klien Desktop Nyata (*Example Software*)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/05_vault_locked.jpg" alt="SecureNote Vault Locked" width="440"/><br/>
      <b>App #1: SecureNote Vault Pro (Terkunci)</b><br/>
      <sub>Penolakan otomatis <i>Fake Keygen</i> &amp; <i>Revoked Key</i></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/06_vault_unlocked_aes.jpg" alt="SecureNote Vault Unlocked AES-256-GCM" width="440"/><br/>
      <b>App #1: SecureNote Vault Pro (Terbuka)</b><br/>
      <sub>Catatan lokal terenkripsi <code>AES-256-GCM</code> terikat perangkat</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/07_killswitch_revoked.jpg" alt="Live Revocation Kill-Switch" width="440"/><br/>
      <b>Live Revocation Kill-Switch</b><br/>
      <sub>Klien langsung terkunci ulang saat <code>LICENSE_REVOKED</code> on-chain</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/08_cli_utility.jpg" alt="ChainGuard CLI Utility" width="440"/><br/>
      <b>App #2: ChainGuard CLI Utility</b><br/>
      <sub><i>Product-Scoped Entitlement</i> + terminal <code>keygen</code>, <code>hash</code> &amp; <code>inspect-chain</code></sub>
    </td>
  </tr>
</table>

### 3. Red-Team Attack Lab, Validasi 4-Lapis & Deteksi Manipulasi Data

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/09_attack_playground.jpg" alt="Red-Team Attack Playground" width="440"/><br/>
      <b>Red-Team Attack Playground &amp; Audit Feed</b><br/>
      <sub>4 skenario uji serangan + trace respons bertanda tangan <code>Ed25519</code></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/10_explorer_valid.jpg" alt="Blockchain Explorer Valid" width="440"/><br/>
      <b>Blockchain Ledger Explorer (100% Valid)</b><br/>
      <sub>Audit rantai blok vertikal <code>prev_hash</code> &amp; target PoW <code>000...</code></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/11_explorer_tampered.jpg" alt="Tamper Block #2 Detected" width="440"/><br/>
      <b>Deteksi Manipulasi Paksa Blok #2 (Fail-Closed)</b><br/>
      <sub><code>SHA-256 hash mismatch</code> + <code>Ed25519 failed</code> menolak semua klien</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/12_explorer_restored.jpg" alt="Clean Ledger Restored" width="440"/><br/>
      <b>Clean Ledger Restore (Pulih 100% Valid)</b><br/>
      <sub>Pemulihan snapshot terverifikasi mengaktifkan ulang layanan</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>🔐 Spesifikasi Kriptografi &amp; Hasil Pengukuran Benchmark Nyata</b></summary>
<br/>

| Parameter Keamanan / Benchmark | Nilai Terukur / Standar | Keterangan Implementasi |
| :--- | :--- | :--- |
| **Fungsi Hash Rantai Blok** | `SHA-256` (`FIPS 180-4`) | Dihitung atas `canonical_json` (`sort_keys=True, separators=(",",":")`) |
| **Target Proof-of-Work** | Prefix `000` (`difficulty = 3`, 12-bit zeros) | Ekspektasi teoretis `16³ = 4.096` iterasi nonce per blok |
| **Tanda Tangan Digital** | `Ed25519` (`RFC 8032`, 32B pub / 64B sig) | Deterministik, tahan *weak RNG nonce* & *timing attack* |
| **Enkripsi Data Klien** | `AES-256-GCM` (`NIST SP 800-38D`, AEAD) | Kunci turunan `SHA-256(key \| device_hash \| salt)` + nonce 96-bit |
| **Rata-rata Waktu Mining (10 Blok Uji)** | **`41.87 ms`** (`min 11.24 ms`, `max 139.24 ms`) | Rata-rata `4.148` iterasi nonce — 11,9× lebih cepat dari target 500 ms |
| **Waktu Validasi Penuh (17 Blok)** | **`1.82 ms`** *(rata-rata 50× eksekusi)* | Audit 4-lapis: Indeks/SHA-256, PoW, `prev_hash`, dan 16 sig `Ed25519` |
| **Waktu Deteksi Tamper Blok #2** | **`1.86 ms`** *(mode Fail-Closed instan)* | Mengembalikan HTTP `403 CHAIN_CORRUPTED` ke seluruh klien |
| **Automated Security Suite (`pytest`)** | **`7 / 7 PASSED`** (`8.31 dtk`) | Mencakup Genesis, Ed25519+AES, Keygen Anti-DoS, Clone, Revoke, Tamper, MITM |

</details>

---

## ✨ Fitur Utama

- **Immutable Blockchain Ledger & Deterministic State Replay**: Seluruh siklus hidup lisensi (`LICENSE_ISSUED`, `LICENSE_ACTIVATED`, `LICENSE_REVOKED`) dicatat pada blok berantai persisten (`data/ledger.json`) tanpa pernah menimpa riwayat lama; status mutakhir setiap kunci diturunkan murni dari *replay* blok `1..N`.
- **Validasi 4-Lapis & Deteksi Manipulasi Fail-Closed (`validate_chain`)**: Memeriksa urutan indeks & rekomputasi `SHA-256`, target PoW `000...`, tautan kriptografis `prev_hash`, serta verifikasi tanda tangan `Ed25519` pada setiap permintaan krusial. Begitu satu bit diubah di disk, seluruh aktivasi, verifikasi, penerbitan, dan pencabutan langsung diblokir (`HTTP 403/409`).
- **Signed Verification Envelope (Anti-MITM & Anti-Replay)**: Setiap respons `/api/activate` dan `/api/verify` menyertakan gema `client_nonce` acak 12-byte dan `server_time` UTC yang ditandatangani kunci privat `Ed25519`, lalu diverifikasi mandiri oleh klien menggunakan kunci publik otoritas lokal (`vendor_public.pem`).
- **Hardware Node-Locking Berprivasi**: Aplikasi klien membentuk *Hardware Device Fingerprint* satu arah `SHA-256(hostname|OS|arch|MAC)` tanpa pernah mengirim identitas mesin mentah ke server, menolak upaya *device cloning* dengan kode `DEVICE_MISMATCH`.
- **Proteksi Anti-DoS `O(1)`**: Permintaan *fake keygen*, kunci tercabut, atau perangkat kloning ditolak di memori dalam waktu konstan tanpa memicu komputasi penambangan PoW.
- **Live Revocation Kill-Switch**: Pencabutan lisensi dari portal vendor menambang blok `LICENSE_REVOKED` permanen; verifikasi ulang langsung mengunci kembali aplikasi desktop yang sebelumnya aktif.
- **Dua Aplikasi Klien Desktop Nyata (`pywebview` macOS Frameless)**:
  - **SecureNote Vault Pro**: Brankas catatan lokal terenkripsi `AES-256-GCM` yang hanya dapat didekripsi pada perangkat berlisensi sah.
  - **ChainGuard CLI Utility**: Terminal utilitas kriptografi (`whoami`, `keygen`, `hash`, `inspect-chain`, `verify`) dengan penegakan *Product-Scoped Entitlement* ketat.
- **Red-Team Attack Playground & Ledger Tamper Simulator**: Uji satu klik untuk 4 skenario serangan nyata, simulasi manipulasi paksa Blok #2 langsung di disk, dan *Clean Ledger Restore* dari snapshot terverifikasi.

---

## 🏗️ Arsitektur 3-Lapis & Kontrak REST API

Sistem memisahkan lapisan antarmuka web (**React 19 + TypeScript**), lapisan otoritas kriptografi & blockchain (**FastAPI + `BlockchainLedger` + `CryptoService`**), serta lapisan aplikasi klien desktop (**`SecureNote Vault Pro` & `ChainGuard CLI Utility`**) yang memegang *Embedded Trust Anchor* (`vendor_public.pem`).

| Metode | Endpoint (`server/main.py`) | Fungsi Utama | Respons & Proteksi |
| :---: | :--- | :--- | :--- |
| `GET` | `/api/health` | Status server, integritas rantai & kunci publik otoritas | `{status, chain_valid, block_count, public_key_hex}` |
| `GET` | `/api/stats` | Agregasi KPI dasbor & 8 transaksi blok terbaru | `{total, active, issued, revoked, blocked_attempts}` |
| `GET` | `/api/licenses` | Daftar seluruh lisensi hasil *deterministic state replay* | `{chain_valid, count, licenses[]}` |
| `POST` | `/api/licenses/issue` | Terbitkan kunci baru (`Ed25519` sign + PoW mine) | `200 OK` atau `409 Conflict` jika ledger rusak |
| `POST` | `/api/licenses/revoke` | Cabut lisensi permanen (`LICENSE_REVOKED` on-chain) | `200 OK`, `404 Not Found`, atau `409 Conflict` |
| `POST` | `/api/activate` | Aktivasi & *node-locking* `device_hash` + Signed Envelope | `200 OK` / `403 Forbidden` (Anti-DoS tanpa mining) |
| `POST` | `/api/verify` | Verifikasi live status, `device_hash` & `client_nonce` | `200 OK` / `403 Forbidden` + `response_signature` |
| `GET` | `/api/chain` | Seluruh rantai blok + diagnosis error per-blok | `{chain_valid, broken_blocks[], blocks[]}` |
| `POST` | `/api/attack/tamper` | Simulasi manipulasi paksa payload Blok #2 di disk | `{tampered_block, chain_valid: false, errors[]}` |
| `POST` | `/api/attack/restore` | Pulihkan snapshot ledger bersih terverifikasi | `{restored: true, chain_valid: true}` |
| `GET` | `/api/audit-events` | Log 100 peristiwa audit keamanan terbaru | `{count, events[]}` |

---

## 🗺️ Struktur Direktori

```text
chainguard-license/
├── assets/
│   └── logo-cg.svg                         # Logo Isometric Glass Block ChainGuard
├── docs/
│   ├── motion/
│   │   └── chainguard_keynote_preview.gif  # Preview GIF animasi Keynote demo
│   └── screenshots/                        # Hero showcase + 12 tangkapan layar asli
├── server/
│   ├── crypto_service.py                   # Manajemen kunci Ed25519 (RFC 8032) & canonical SHA-256
│   ├── blockchain.py                       # BlockchainLedger, PoW (000), 4-layer validate_chain, replay
│   ├── models.py                           # Skema validasi Pydantic v2
│   └── main.py                             # FastAPI 11 endpoint REST, Signed Envelope, host React SPA
├── frontend/
│   └── src/
│       ├── api.ts                          # Klien REST API & Web Crypto SHA-256 helper
│       ├── components/                     # CommandPalette (⌘K), IssueLicenseModal, InspectorDrawer, CustomSelect
│       └── pages/                          # Overview, Licenses, Explorer (Tamper/Restore), AttackLab, ClientGuide
├── client_app/
│   ├── secure_note_vault.py                # Example App #1: pywebview macOS + AES-256-GCM Vault (Port 8011)
│   └── chainguard_cli_utility.py           # Example App #2: pywebview macOS + Product-Scoped CLI (Port 8012)
├── tests/
│   └── test_security.py                    # 7 kasus uji keamanan otomatis end-to-end (pytest)
├── requirements.txt                        # Dependensi Python (FastAPI, cryptography, pywebview, pytest)
└── pytest.ini                              # Konfigurasi runner pytest
```

---

## ⚡ Quick Start & Pengujian Keamanan

```powershell
# 1. Kloning repositori & siapkan virtual environment Python 3.12+
git clone https://github.com/iqsanazhr/chainguard-license.git
cd chainguard-license
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt

# 2. Build bundel produksi antarmuka web React + TypeScript
cd frontend
npm install
npm run build
cd ..

# 3. Jalankan ChainGuard Authority Server & Web Portal (http://127.0.0.1:8010)
#    (Pasangan kunci Ed25519 & 7 blok demo awal otomatis dibuat saat pertama dijalankan)
.\.venv\Scripts\uvicorn.exe server.main:app --host 127.0.0.1 --port 8010

# 4. Jalankan kedua aplikasi klien desktop nyata di terminal terpisah
.\.venv\Scripts\python.exe client_app\secure_note_vault.py --server http://127.0.0.1:8010
.\.venv\Scripts\python.exe client_app\chainguard_cli_utility.py --server http://127.0.0.1:8010

# 5. Jalankan 7 pengujian keamanan otomatis (Keygen, Cloning, Revoke, Tamper Fail-Closed, MITM)
.\.venv\Scripts\pytest.exe -v
```

> **Kunci Lisensi Demo Auto-Seeded saat Startup Awal:**
> `CG-9F4A-2C8E-7B1D` (**ACTIVE** — Dina Kartika, uji *Valid* & *Device Cloning*) ·
> `CG-3C11-8B50-9E02` (**ISSUED** — Budi Santoso, siap aktivasi di *SecureNote Vault Pro*) ·
> `CG-8A77-4F02-1D44` (**REVOKED** — uji penolakan kunci tercabut) ·
> `CG-FAKE-9999-0000` (**INVALID** — uji penolakan *Fake Keygen* tanpa mining).

---

## 👥 Tim Pengembang

Proyek ini disusun untuk memenuhi **Tugas Proyek Blockchain — Mata Kuliah Keamanan Informasi A (Pertemuan 15)**, Program Studi Informatika, Fakultas Teknik, **Universitas Jenderal Soedirman (Unsoed)**, Tahun 2026.  
**Dosen Pengampu:** Dr. M. Agus Syamsul Arifin, S.St., M.Kom.

| Nama Anggota | NIM | Institusi |
| :--- | :---: | :--- |
| **Iqsan Azhar Nuryadi** | `H1D024009` | Informatika — Universitas Jenderal Soedirman |
| **Muhammad Fathan Ramdani** | `H1D024026` | Informatika — Universitas Jenderal Soedirman |
| **Muhammad Yazid Nugraha** | `H1D024040` | Informatika — Universitas Jenderal Soedirman |

<div align="center">

<img src="assets/logo-cg.svg" alt="ChainGuard License Logo" width="88" height="88" />

# ChainGuard License

**Sistem Lisensi Perangkat Lunak & Aktivasi Anti-Crack Berbasis Blockchain (`Ed25519` + `SHA-256` PoW)**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4.0-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Cryptography](https://img.shields.io/badge/Ed25519%20%2B%20AES--256--GCM-Security-1C1917?style=for-the-badge)](https://cryptography.io/)

*Tugas Individu — Mata Kuliah Keamanan Informasi A (Pertemuan 15: Tugas Blockchain)*  
*Informatika — Universitas Jenderal Soedirman (Unsoed)*

</div>

---

## Peta Arsitektur Ekosistem

```text
chainguard-license/
├── server/                             # Backend FastAPI & Blockchain Engine (Port 8000 / 8010)
│   ├── main.py                         # REST API, Signed Envelope (Ed25519 + Nonce), SPA static host
│   ├── blockchain.py                   # SHA-256 Hash Chaining, PoW (000...), State Replay, Tamper/Restore
│   ├── crypto_service.py               # Ed25519 Keypair Authority (auto-generated on first boot)
│   └── models.py                       # Pydantic request/response schemas
├── frontend/                           # Web Portal React + TypeScript + Vite (Warm Editorial Console)
│   └── src/
│       ├── App.tsx                     # Seamless Sidebar, Ledger Integrity Meter, ⌘K Command Palette
│       ├── components/                 # IssueLicenseModal, LicenseInspectorDrawer, CustomSelect
│       └── pages/                      # Overview, Licenses & Seats, Blockchain Explorer, Attack Lab, Client Guide
├── client_app/                         # 2 Example Software Nyata (macOS Frameless Window via pywebview)
│   ├── secure_note_vault.py            # Example App #1: Vault Catatan Terenkripsi AES-256-GCM (Port 8011)
│   └── chainguard_cli_utility.py       # Example App #2: Terminal Kriptografi + Product-Scoped Check (Port 8012)
└── tests/
    └── test_security.py                # 7 Automated Security Tests (Keygen, Clone, Revoke, Tamper, MITM)
```

---

## Ringkasan Modul & Port Layanan

| No | Modul | Teknologi | Port Lokal | URL / Akses |
| :---: | :--- | :--- | :---: | :--- |
| 1 | **ChainGuard API & Web Portal** | Python FastAPI + React Build | `8000` / `8010` | `http://127.0.0.1:8010` |
| 2 | **Frontend Dev Server *(Opsional)*** | Vite + React + Tailwind v4 | `5173` | `http://localhost:5173` |
| 3 | **Example App #1: SecureNote Vault Pro** | Python + `pywebview` + AES-256-GCM | `8011` | Jendela Frameless macOS |
| 4 | **Example App #2: ChainGuard CLI Utility** | Python + `pywebview` + Ed25519 | `8012` | Jendela Frameless macOS |

---

## Quick Start

### 1. Instalasi Dependensi Backend & Client
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
```

### 2. Build Frontend React
```powershell
cd frontend
npm install
npm run build
cd ..
```

### 3. Jalankan Server Blockchain & Web Portal
```powershell
.\.venv\Scripts\uvicorn.exe server.main:app --host 127.0.0.1 --port 8010
```
Buka browser di **`http://127.0.0.1:8010`** *(kunci Ed25519 & ledger demo otomatis digenerate saat pertama kali dijalankan)*.

### 4. Jalankan Kedua Example Software (Terminal Baru)
```powershell
# Example Software #1 — SecureNote Vault Pro
.\.venv\Scripts\python.exe client_app\secure_note_vault.py --server http://127.0.0.1:8010

# Example Software #2 — ChainGuard CLI Utility
.\.venv\Scripts\python.exe client_app\chainguard_cli_utility.py --server http://127.0.0.1:8010
```

### 5. Jalankan Automated Security Test Suite (7 Skenario Serangan)
```powershell
.\.venv\Scripts\pytest.exe -v
```

---

## Kunci Lisensi Uji Default (Auto-Seeded pada Startup Awal)

| License Key | Produk Target | Pemegang | Status Awal | Kegunaan Demo |
| :--- | :--- | :--- | :---: | :--- |
| `CG-9F4A-2C8E-7B1D` | SecureNote Vault Pro | Dina Kartika | `ACTIVE` | Demo *Valid Check* & *Device Cloning Rejection* |
| `CG-3C11-8B50-9E02` | SecureNote Vault Pro | Budi Santoso | `ISSUED` | Demo *Aktivasi Awal* pada `SecureNote Vault Pro` |
| `CG-8A77-4F02-1D44` | SecureNote Vault Pro | Forum Piracy Sample | `REVOKED` | Demo *Revoked License Rejection* |
| `CG-FAKE-9999-0000` | — *(Tidak Terdaftar)* | — | `INVALID` | Demo *Fake Keygen Injection Rejection* |

---

## Pengembang

| Nama | Program Studi / Institusi | Mata Kuliah | Peran |
| :--- | :--- | :--- | :--- |
| **Iqsan Nuryadi** | Informatika — Universitas Jenderal Soedirman | Keamanan Informasi A | Full-Stack, Cryptography & Blockchain Architecture |

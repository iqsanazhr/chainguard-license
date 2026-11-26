import React, { useState } from "react";
import { Check, Copy, Lock, ShieldCheck, TerminalSquare } from "lucide-react";
import type { LicenseItem } from "../types";

interface ClientGuidePageProps {
  licenses: LicenseItem[];
  publicKeyHex: string;
}

export const ClientGuidePage: React.FC<ClientGuidePageProps> = ({
  licenses,
  publicKeyHex,
}) => {
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const origin = window.location.origin;
  const vaultLicense = licenses.find(
    (l) => l.status === "ISSUED" && l.product === "SecureNote Vault Pro"
  );
  const cliLicense = licenses.find(
    (l) => l.status === "ISSUED" && l.product === "ChainGuard CLI Utility"
  );

  const vaultCmd = `.\\.venv\\Scripts\\python.exe client_app\\secure_note_vault.py --server ${origin}`;
  const cliCmd = `.\\.venv\\Scripts\\python.exe -m client_app.chainguard_cli_utility --server ${origin}`;

  function copyText(id: string, text: string) {
    navigator.clipboard?.writeText(text).catch(() => {});
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 1400);
  }

  return (
    <div className="cg-panel-enter space-y-5">
      {/* App 1: SecureNote Vault Pro */}
      <div className="rounded-2xl border border-[#E7E5E4] bg-[#FCFCFB] p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-base font-medium text-[#1C1917]">
              Example Software #1: <span className="font-mono-code">SecureNote Vault Pro</span>
            </h2>
            <p className="text-xs text-[#78716C] mt-1 max-w-2xl">
              Aplikasi desktop frameless bergaya macOS (3 tombol traffic light kiri atas) untuk menyimpan catatan rahasia terenkripsi AES-256-GCM yang terikat pada Hardware Fingerprint &amp; Blockchain.
            </p>
          </div>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white border border-[#E7E5E4] font-mono-code text-[11px] text-[#1C1917]">
            <TerminalSquare className="w-3.5 h-3.5" />
            <span>client_app/secure_note_vault.py</span>
          </span>
        </div>

        <div className="rounded-2xl bg-[#1C1917] text-[#FAFAF9] p-4 border border-[#292524]">
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-[11px] font-mono-code text-[#A8A29E]">
              Jalankan SecureNote Vault Pro (macOS Frameless Window)
            </span>
            <button
              onClick={() => copyText("vault-cmd", vaultCmd)}
              className="cg-btn inline-flex items-center gap-1 text-[11px] font-mono-code text-white hover:underline"
            >
              {copiedId === "vault-cmd" ? (
                <Check className="w-3 h-3 text-emerald-400" />
              ) : (
                <Copy className="w-3 h-3" />
              )}
              <span>{copiedId === "vault-cmd" ? "Copied" : "Copy Command"}</span>
            </button>
          </div>
          <code className="font-mono-code text-xs text-emerald-400 break-all">{vaultCmd}</code>
        </div>

        <div className="p-3.5 rounded-xl bg-white border border-[#E7E5E4] flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs">
            <Lock className="w-3.5 h-3.5 text-[#B45309]" />
            <span className="text-[#57534E]">Kunci ISSUED siap aktivasi:</span>
            <span className="font-mono-code font-semibold text-[#1C1917]">
              {vaultLicense ? vaultLicense.license_key : "Terbitkan baru via + New License"}
            </span>
          </div>
          {vaultLicense && (
            <button
              onClick={() => copyText("vault-key", vaultLicense.license_key)}
              className="cg-btn px-3 py-1 rounded-full bg-[#F5F5F4] text-[11px] font-mono-code text-[#1C1917]"
            >
              {copiedId === "vault-key" ? "Copied ✓" : "Copy Key"}
            </button>
          )}
        </div>
      </div>

      {/* App 2: ChainGuard CLI Utility */}
      <div className="rounded-2xl border border-[#E7E5E4] bg-[#FCFCFB] p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-base font-medium text-[#1C1917]">
              Example Software #2: <span className="font-mono-code">ChainGuard CLI Utility</span>
            </h2>
            <p className="text-xs text-[#78716C] mt-1 max-w-2xl">
              Aplikasi terminal kriptografi bergaya macOS frameless (SHA-256/512 hashing, Ed25519 keygen, audit rantai blok) dengan <strong>Product-Scoped Entitlement</strong> (menolak kunci milik SecureNote Vault Pro!).
            </p>
          </div>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white border border-[#E7E5E4] font-mono-code text-[11px] text-[#1C1917]">
            <TerminalSquare className="w-3.5 h-3.5" />
            <span>client_app/chainguard_cli_utility.py</span>
          </span>
        </div>

        <div className="rounded-2xl bg-[#1C1917] text-[#FAFAF9] p-4 border border-[#292524]">
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-[11px] font-mono-code text-[#A8A29E]">
              Jalankan ChainGuard CLI Utility (macOS Frameless Window)
            </span>
            <button
              onClick={() => copyText("cli-cmd", cliCmd)}
              className="cg-btn inline-flex items-center gap-1 text-[11px] font-mono-code text-white hover:underline"
            >
              {copiedId === "cli-cmd" ? (
                <Check className="w-3 h-3 text-emerald-400" />
              ) : (
                <Copy className="w-3 h-3" />
              )}
              <span>{copiedId === "cli-cmd" ? "Copied" : "Copy Command"}</span>
            </button>
          </div>
          <code className="font-mono-code text-xs text-emerald-400 break-all">{cliCmd}</code>
        </div>

        <div className="p-3.5 rounded-xl bg-white border border-[#E7E5E4] flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs">
            <ShieldCheck className="w-3.5 h-3.5 text-[#047857]" />
            <span className="text-[#57534E]">Kunci ISSUED khusus CLI Utility:</span>
            <span className="font-mono-code font-semibold text-[#1C1917]">
              {cliLicense ? cliLicense.license_key : "Klik + New License → pilih ChainGuard CLI Utility"}
            </span>
          </div>
          {cliLicense && (
            <button
              onClick={() => copyText("cli-key", cliLicense.license_key)}
              className="cg-btn px-3 py-1 rounded-full bg-[#F5F5F4] text-[11px] font-mono-code text-[#1C1917]"
            >
              {copiedId === "cli-key" ? "Copied ✓" : "Copy Key"}
            </button>
          )}
        </div>

        <div className="pt-2 border-t border-[#F0EFEC] text-[11px] font-mono-code text-[#78716C] break-all">
          Authority Ed25519 Public Key: {publicKeyHex || "Loading..."}
        </div>
      </div>
    </div>
  );
};

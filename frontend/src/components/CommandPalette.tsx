import React, { useEffect, useMemo, useRef, useState } from "react";
import { Blocks, Copy, KeyRound, LayoutDashboard, Plus, RotateCcw, Search, ShieldAlert, TerminalSquare } from "lucide-react";
import type { LicenseItem } from "../types";

export type PageId = "overview" | "licenses" | "explorer" | "attacklab" | "client";

interface CommandPaletteProps {
  open: boolean;
  onClose: () => void;
  licenses: LicenseItem[];
  onNavigate: (page: PageId) => void;
  onOpenIssueModal: () => void;
  onInspectLicense: (license: LicenseItem) => void;
  onCopyPubKey: () => void;
  onTamperDemo: () => void;
  onRestoreDemo: () => void;
  chainValid: boolean;
}

export const CommandPalette: React.FC<CommandPaletteProps> = ({
  open,
  onClose,
  licenses,
  onNavigate,
  onOpenIssueModal,
  onInspectLicense,
  onCopyPubKey,
  onTamperDemo,
  onRestoreDemo,
  chainValid,
}) => {
  const [query, setQuery] = useState("");
  const inputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (open) {
      setQuery("");
      inputRef.current?.focus();
    }
  }, [open]);

  const matchingLicenses = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return licenses.slice(0, 3);
    return licenses
      .filter(
        (l) =>
          l.license_key.toLowerCase().includes(q) ||
          l.holder_name.toLowerCase().includes(q) ||
          l.status.toLowerCase().includes(q)
      )
      .slice(0, 5);
  }, [licenses, query]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 bg-[#1C1917]/25 flex items-start justify-center pt-16 p-4"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-[520px] bg-white rounded-2xl border border-[#E7E5E4] shadow-2xl overflow-hidden">
        <div className="px-4 py-3.5 border-b border-[#F0EFEC] flex items-center gap-2.5">
          <Search className="w-4 h-4 text-[#78716C] shrink-0" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Cari license key, pemegang lisensi, atau jalankan perintah…"
            className="w-full text-xs text-[#1C1917] placeholder:text-[#A8A29E] focus:outline-none bg-transparent"
          />
          <span className="font-mono-code text-[10px] px-1.5 py-0.5 rounded bg-[#F5F5F4] text-[#78716C]">
            ESC
          </span>
        </div>

        <div className="p-2.5 max-h-[420px] overflow-y-auto space-y-2.5 text-xs">
          <div>
            <div className="px-2.5 py-1 text-[10px] font-mono-code uppercase tracking-wider text-[#A8A29E]">
              Quick Security Actions
            </div>
            <div className="space-y-0.5">
              <button
                onClick={() => {
                  onClose();
                  onOpenIssueModal();
                }}
                className="w-full flex items-center justify-between px-2.5 py-2 rounded-lg text-[#1C1917] hover:bg-[#F5F5F4]"
              >
                <span className="flex items-center gap-2">
                  <Plus className="w-3.5 h-3.5 text-[#1C1917]" />
                  <span className="font-medium">Issue New License (Ed25519)</span>
                </span>
                <span className="font-mono-code text-[10px] text-[#A8A29E]">NEW</span>
              </button>

              <button
                onClick={() => {
                  onCopyPubKey();
                  onClose();
                }}
                className="w-full flex items-center justify-between px-2.5 py-2 rounded-lg text-[#1C1917] hover:bg-[#F5F5F4]"
              >
                <span className="flex items-center gap-2">
                  <Copy className="w-3.5 h-3.5 text-[#78716C]" />
                  <span>Copy Authority Ed25519 Public Key</span>
                </span>
                <span className="font-mono-code text-[10px] text-[#A8A29E]">PUBKEY</span>
              </button>

              {chainValid ? (
                <button
                  onClick={() => {
                    onTamperDemo();
                    onClose();
                  }}
                  className="w-full flex items-center justify-between px-2.5 py-2 rounded-lg text-[#BE123C] hover:bg-[#FFF1F2]"
                >
                  <span className="flex items-center gap-2">
                    <ShieldAlert className="w-3.5 h-3.5" />
                    <span>Simulate Direct Disk Tamper on Block #2</span>
                  </span>
                  <span className="font-mono-code text-[10px]">LAB</span>
                </button>
              ) : (
                <button
                  onClick={() => {
                    onRestoreDemo();
                    onClose();
                  }}
                  className="w-full flex items-center justify-between px-2.5 py-2 rounded-lg text-[#047857] hover:bg-[#ECFDF5]"
                >
                  <span className="flex items-center gap-2">
                    <RotateCcw className="w-3.5 h-3.5" />
                    <span>Restore Clean Verified Ledger</span>
                  </span>
                  <span className="font-mono-code text-[10px]">FIX</span>
                </button>
              )}
            </div>
          </div>

          <div>
            <div className="px-2.5 py-1 text-[10px] font-mono-code uppercase tracking-wider text-[#A8A29E]">
              Navigation
            </div>
            <div className="space-y-0.5">
              {[
                { id: "overview" as const, label: "Overview & Quick Issue", icon: LayoutDashboard, k: "G O" },
                { id: "licenses" as const, label: "Licenses & Seats", icon: KeyRound, k: "G L" },
                { id: "explorer" as const, label: "Blockchain Ledger", icon: Blocks, k: "G E" },
                { id: "attacklab" as const, label: "Attack Playground", icon: ShieldAlert, k: "G A" },
                { id: "client" as const, label: "SecureNote Vault Client", icon: TerminalSquare, k: "G C" },
              ].map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.id}
                    onClick={() => {
                      onNavigate(item.id);
                      onClose();
                    }}
                    className="w-full flex items-center justify-between px-2.5 py-2 rounded-lg text-[#1C1917] hover:bg-[#F5F5F4]"
                  >
                    <span className="flex items-center gap-2">
                      <Icon className="w-3.5 h-3.5 text-[#78716C]" />
                      <span>{item.label}</span>
                    </span>
                    <span className="font-mono-code text-[10px] text-[#A8A29E]">{item.k}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {matchingLicenses.length > 0 && (
            <div>
              <div className="px-2.5 py-1 text-[10px] font-mono-code uppercase tracking-wider text-[#A8A29E]">
                Inspect License Provenance
              </div>
              <div className="space-y-0.5">
                {matchingLicenses.map((lic) => (
                  <button
                    key={lic.license_key}
                    onClick={() => {
                      onInspectLicense(lic);
                      onClose();
                    }}
                    className="w-full flex items-center justify-between px-2.5 py-2 rounded-lg hover:bg-[#F5F5F4]"
                  >
                    <div className="text-left">
                      <span className="font-mono-code font-medium text-[#1C1917]">
                        {lic.license_key}
                      </span>
                      <span className="ml-2 text-[#78716C]">{lic.holder_name}</span>
                    </div>
                    <span className="font-mono-code text-[10px] text-[#78716C]">
                      {lic.status}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

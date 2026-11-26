import React, { useState } from "react";
import { Check, Copy, ShieldCheck, ShieldOff, X } from "lucide-react";
import type { LicenseItem } from "../types";
import { StatusBadge } from "./StatusBadge";

interface LicenseInspectorDrawerProps {
  license: LicenseItem | null;
  onClose: () => void;
  onRevoke?: (licenseKey: string) => void;
  chainValid: boolean;
}

export const LicenseInspectorDrawer: React.FC<LicenseInspectorDrawerProps> = ({
  license,
  onClose,
  onRevoke,
  chainValid,
}) => {
  const [copied, setCopied] = useState<string | null>(null);

  if (!license) return null;

  function copyValue(val: string, label: string) {
    navigator.clipboard?.writeText(val).catch(() => {});
    setCopied(label);
    setTimeout(() => setCopied(null), 1300);
  }

  return (
    <div
      className="fixed inset-0 z-40 bg-[#1C1917]/20 flex justify-end"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="cg-drawer-enter w-full max-w-[420px] h-full bg-white border-l border-[#E7E5E4] shadow-2xl p-6 flex flex-col justify-between overflow-y-auto">
        <div className="space-y-5">
          {/* Drawer Header */}
          <div className="flex items-start justify-between gap-3 pb-4 border-b border-[#F0EFEC]">
            <div>
              <div className="text-[11px] text-[#78716C] uppercase tracking-wider font-mono-code">
                Cryptographic Provenance
              </div>
              <div className="mt-1 flex items-center gap-2">
                <span className="font-mono-code text-sm font-semibold text-[#1C1917]">
                  {license.license_key}
                </span>
                <button
                  onClick={() => copyValue(license.license_key, "key")}
                  className="cg-btn p-1 rounded-md hover:bg-[#F5F5F4] text-[#78716C]"
                  title="Copy License Key"
                >
                  {copied === "key" ? (
                    <Check className="w-3.5 h-3.5 text-[#047857]" />
                  ) : (
                    <Copy className="w-3.5 h-3.5" />
                  )}
                </button>
              </div>
            </div>
            <button
              onClick={onClose}
              className="cg-btn p-1.5 rounded-full bg-[#F5F5F4] text-[#57534E] hover:text-[#1C1917]"
              aria-label="Close inspector"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {/* Holder & Status */}
          <div className="p-4 rounded-xl bg-[#FAFAF9] border border-[#F0EFEC] space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs text-[#78716C]">License Status</span>
              <StatusBadge status={license.status} />
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-[#78716C]">Holder</span>
              <span className="font-medium text-[#1C1917]">{license.holder_name}</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-[#78716C]">Email</span>
              <span className="text-[#57534E]">{license.holder_email || "—"}</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-[#78716C]">Software</span>
              <span className="text-[#1C1917]">{license.product}</span>
            </div>
          </div>

          {/* Device Fingerprint */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-medium text-[#57534E]">
                Hardware Device Fingerprint (SHA-256)
              </span>
              {license.device_hash && (
                <button
                  onClick={() => copyValue(license.device_hash!, "dev")}
                  className="cg-btn text-[11px] font-mono-code text-[#78716C] hover:text-[#1C1917]"
                >
                  {copied === "dev" ? "Copied ✓" : "Copy"}
                </button>
              )}
            </div>
            <div className="p-3 rounded-xl bg-[#FAFAF9] border border-[#E7E5E4] font-mono-code text-[11px] text-[#1C1917] break-all">
              {license.device_hash ?? "Belum terikat ke perangkat mana pun (0/1 seat)."}
            </div>
            {license.device_label && (
              <div className="text-[11px] text-[#78716C]">
                Device Label: <span className="font-mono-code text-[#57534E]">{license.device_label}</span>
              </div>
            )}
          </div>

          {/* Ed25519 Signature */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-medium text-[#57534E]">
                Latest Ed25519 Digital Signature
              </span>
              <span className="inline-flex items-center gap-1 text-[11px] font-mono-code text-[#047857]">
                <ShieldCheck className="w-3.5 h-3.5" />
                <span>Verified</span>
              </span>
            </div>
            <div className="p-3 rounded-xl bg-[#1C1917] text-[#E7E5E4] font-mono-code text-[11px] break-all leading-relaxed">
              {license.latest_signature}
            </div>
          </div>

          {/* On-Chain Provenance Timeline */}
          <div className="space-y-2">
            <div className="text-[11px] font-medium text-[#57534E]">
              Immutable Ledger History
            </div>
            <div className="space-y-2">
              {license.history.map((h) => (
                <div
                  key={`${h.block_index}-${h.tx_type}`}
                  className="p-3 rounded-xl bg-[#FAFAF9] border border-[#F0EFEC] flex items-center justify-between gap-2 text-xs"
                >
                  <div>
                    <div className="font-mono-code font-medium text-[#1C1917]">
                      Block #{h.block_index} • {h.tx_type.replace("LICENSE_", "")}
                    </div>
                    <div className="font-mono-code text-[10px] text-[#78716C] mt-0.5">
                      {h.block_hash.slice(0, 18)}…
                    </div>
                  </div>
                  <span className="font-mono-code text-[10px] text-[#78716C]">
                    {h.timestamp.slice(0, 19).replace("T", " ")}Z
                  </span>
                </div>
              ))}
            </div>
            {license.revoke_reason && (
              <div className="p-3 rounded-xl bg-[#FFF1F2] border border-[#FECDD3] text-xs text-[#BE123C]">
                <strong>Revoke Reason:</strong> {license.revoke_reason}
              </div>
            )}
          </div>
        </div>

        {/* Footer Actions */}
        <div className="pt-4 mt-6 border-t border-[#F0EFEC] flex items-center justify-between gap-2">
          {license.status !== "REVOKED" && onRevoke ? (
            <button
              disabled={!chainValid}
              onClick={() => {
                onRevoke(license.license_key);
                onClose();
              }}
              className="cg-btn inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-[#FFF1F2] border border-[#FECDD3] text-xs font-medium text-[#BE123C] disabled:opacity-40"
            >
              <ShieldOff className="w-3.5 h-3.5" />
              <span>Revoke License</span>
            </button>
          ) : (
            <span className="text-[11px] font-mono-code text-[#78716C]">Read-only terminal state</span>
          )}
          <button
            onClick={onClose}
            className="cg-btn px-4 py-2 rounded-full bg-[#1C1917] text-white text-xs font-medium"
          >
            Done
          </button>
        </div>
      </div>
    </div>
  );
};

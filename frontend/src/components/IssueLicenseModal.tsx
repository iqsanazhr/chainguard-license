import React, { useEffect, useRef, useState } from "react";
import { Check, Copy, KeyRound, Loader2, X } from "lucide-react";
import { issueLicense } from "../api";
import type { IssueResponse } from "../types";
import { CustomSelect, type SelectOption } from "./CustomSelect";

const SOFTWARE_OPTIONS: SelectOption[] = [
  {
    value: "SecureNote Vault Pro",
    label: "SecureNote Vault Pro (v1.0)",
    description: "Desktop GUI Python • AES-256-GCM Encrypted Vault",
  },
  {
    value: "ChainGuard CLI Utility",
    label: "ChainGuard CLI Utility",
    description: "Headless Terminal Client • Ed25519 Signed Verify",
  },
];

interface IssueLicenseModalProps {
  open: boolean;
  chainValid: boolean;
  onClose: () => void;
  onIssued: (res: IssueResponse) => Promise<void>;
  onToast: (msg: string, tone?: "success" | "error") => void;
}

export const IssueLicenseModal: React.FC<IssueLicenseModalProps> = ({
  open,
  chainValid,
  onClose,
  onIssued,
  onToast,
}) => {
  const [holderName, setHolderName] = useState("");
  const [holderEmail, setHolderEmail] = useState("");
  const [product, setProduct] = useState("SecureNote Vault Pro");
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<IssueResponse | null>(null);
  const [copied, setCopied] = useState(false);
  const nameRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (open) {
      setResult(null);
      setCopied(false);
      setTimeout(() => nameRef.current?.focus(), 20);
    }
  }, [open]);

  if (!open) return null;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!holderName.trim() || !holderEmail.trim()) return;
    setSubmitting(true);
    try {
      const res = await issueLicense({
        holder_name: holderName.trim(),
        holder_email: holderEmail.trim(),
        product,
      });
      setResult(res);
      await onIssued(res);
      setHolderName("");
      setHolderEmail("");
    } catch (err) {
      onToast(err instanceof Error ? err.message : "Gagal menerbitkan lisensi", "error");
    } finally {
      setSubmitting(false);
    }
  }

  function handleCopy() {
    if (!result) return;
    navigator.clipboard?.writeText(result.license_key).catch(() => {});
    setCopied(true);
    setTimeout(() => setCopied(false), 1400);
  }

  return (
    <div
      className="fixed inset-0 z-50 bg-[#1C1917]/25 flex items-center justify-center p-4"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="cg-modal-enter w-full max-w-[460px] bg-white rounded-2xl border border-[#E7E5E4] shadow-2xl overflow-visible">
        {/* Header */}
        <div className="px-5 py-4 border-b border-[#F0EFEC] flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-[#FAFAF9] border border-[#E7E5E4] flex items-center justify-center">
              <KeyRound className="w-4 h-4 text-[#1C1917]" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-[#1C1917]">Issue New License</h2>
              <p className="text-[11px] text-[#78716C]">
                Ed25519 Signed &amp; Mined into Blockchain Ledger
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="cg-btn p-1.5 rounded-full bg-[#F5F5F4] text-[#57534E] hover:text-[#1C1917]"
            aria-label="Close modal"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Body */}
        <div className="p-5">
          {result ? (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-[#ECFDF5] border border-[#A7F3D0] space-y-2">
                <div className="text-xs font-semibold text-[#047857]">
                  ✓ Lisensi Berhasil Ditambang di Block #{result.block_index} ({result.mining_ms}ms)
                </div>
                <div className="flex items-center justify-between gap-2 bg-white border border-[#A7F3D0] rounded-lg px-3 py-2">
                  <span className="font-mono-code text-sm font-semibold text-[#1C1917]">
                    {result.license_key}
                  </span>
                  <button
                    onClick={handleCopy}
                    className="cg-btn inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-[#1C1917] text-white text-[11px] font-mono-code"
                  >
                    {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                    <span>{copied ? "Copied" : "Copy"}</span>
                  </button>
                </div>
                <div className="font-mono-code text-[10px] text-[#047857] break-all">
                  Block Hash: {result.block_hash}
                </div>
              </div>

              <div className="flex items-center justify-end gap-2">
                <button
                  onClick={() => setResult(null)}
                  className="cg-btn px-3.5 py-2 rounded-full bg-[#F5F5F4] text-xs font-medium text-[#1C1917]"
                >
                  Issue Another
                </button>
                <button
                  onClick={onClose}
                  className="cg-btn px-4 py-2 rounded-full bg-[#1C1917] text-white text-xs font-medium"
                >
                  Done
                </button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-3.5">
              {!chainValid && (
                <div className="p-3 rounded-xl bg-[#FFF1F2] border border-[#FECDD3] text-xs text-[#BE123C]">
                  Ledger sedang dalam status <strong>TAMPERED</strong>. Pulihkan ledger di Blockchain Explorer sebelum menerbitkan lisensi baru.
                </div>
              )}

              <div>
                <label className="block text-xs font-medium text-[#57534E] mb-1">
                  Holder Name
                </label>
                <input
                  ref={nameRef}
                  type="text"
                  required
                  placeholder="Contoh: Iqsan Nuryadi"
                  value={holderName}
                  onChange={(e) => setHolderName(e.target.value)}
                  className="w-full px-3.5 py-2 text-xs bg-[#FAFAF9] border border-[#E7E5E4] rounded-xl text-[#1C1917] focus:outline-none focus:bg-white focus:border-[#1C1917]"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-[#57534E] mb-1">
                  Holder Email
                </label>
                <input
                  type="email"
                  required
                  placeholder="contoh@mhs.unsoed.ac.id"
                  value={holderEmail}
                  onChange={(e) => setHolderEmail(e.target.value)}
                  className="w-full px-3.5 py-2 text-xs bg-[#FAFAF9] border border-[#E7E5E4] rounded-xl text-[#1C1917] focus:outline-none focus:bg-white focus:border-[#1C1917]"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-[#57534E] mb-1">
                  Target Software
                </label>
                <CustomSelect
                  value={product}
                  onChange={setProduct}
                  options={SOFTWARE_OPTIONS}
                  surface="tonal"
                />
              </div>

              <div className="pt-2 flex items-center justify-end gap-2">
                <button
                  type="button"
                  onClick={onClose}
                  className="cg-btn px-4 py-2 rounded-full bg-[#F5F5F4] text-xs font-medium text-[#57534E]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting || !chainValid}
                  className="cg-btn px-4 py-2 rounded-full bg-[#1C1917] hover:bg-[#292524] disabled:opacity-50 text-white text-xs font-medium inline-flex items-center gap-2"
                >
                  {submitting && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                  <span>Sign &amp; Issue License</span>
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};

import React, { useState } from "react";
import { ArrowRight, Check, Copy, KeyRound, Loader2, ShieldCheck } from "lucide-react";
import { issueLicense } from "../api";
import type { IssueResponse, LicenseItem, StatsResponse } from "../types";
import type { PageId } from "../components/CommandPalette";
import { StatusBadge } from "../components/StatusBadge";
import { CustomSelect, type SelectOption } from "../components/CustomSelect";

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

interface OverviewPageProps {
  stats: StatsResponse | null;
  licenses: LicenseItem[];
  onRefresh: () => Promise<void>;
  onNavigate: (page: PageId) => void;
  onInspectLicense: (license: LicenseItem) => void;
  onToast: (msg: string, tone?: "success" | "error") => void;
}

export const OverviewPage: React.FC<OverviewPageProps> = ({
  stats,
  licenses,
  onRefresh,
  onNavigate,
  onInspectLicense,
  onToast,
}) => {
  const [holderName, setHolderName] = useState("Iqsan Nuryadi");
  const [holderEmail, setHolderEmail] = useState("iqsan.nuryadi@mhs.unsoed.ac.id");
  const [product, setProduct] = useState("SecureNote Vault Pro");
  const [submitting, setSubmitting] = useState(false);
  const [issuedResult, setIssuedResult] = useState<IssueResponse | null>(null);
  const [copiedKey, setCopiedKey] = useState(false);

  const featuredActive = licenses.find((l) => l.status === "ACTIVE") ?? licenses[0];

  async function handleIssue(e: React.FormEvent) {
    e.preventDefault();
    if (!holderName.trim() || !holderEmail.trim()) return;
    setSubmitting(true);
    try {
      const res = await issueLicense({
        holder_name: holderName.trim(),
        holder_email: holderEmail.trim(),
        product,
      });
      setIssuedResult(res);
      await onRefresh();
      onToast(`Lisensi ${res.license_key} ditambang di Blok #${res.block_index} (${res.mining_ms}ms)`);
    } catch (err) {
      onToast(err instanceof Error ? err.message : "Gagal menerbitkan lisensi", "error");
    } finally {
      setSubmitting(false);
    }
  }

  function handleCopyIssued() {
    if (!issuedResult) return;
    navigator.clipboard?.writeText(issuedResult.license_key).catch(() => {});
    setCopiedKey(true);
    setTimeout(() => setCopiedKey(false), 1400);
  }

  return (
    <div className="cg-panel-enter space-y-6">
      {/* Soft Tonal Editorial Metric Strip */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div className="p-4 rounded-xl bg-[#FAFAF9] border border-[#F0EFEC]">
          <div className="text-xs text-[#78716C]">Total Licenses</div>
          <div className="mt-1.5 text-2xl font-medium tracking-tight tabular text-[#1C1917]">
            {stats?.total_licenses ?? 0}
          </div>
          <div className="mt-1 text-[11px] text-[#78716C] font-mono-code">
            {stats?.block_count ?? 0} blocks chained
          </div>
        </div>

        <div className="p-4 rounded-xl bg-[#FAFAF9] border border-[#F0EFEC]">
          <div className="text-xs text-[#78716C]">Node-Locked Active</div>
          <div className="mt-1.5 text-2xl font-medium tracking-tight tabular text-[#047857]">
            {stats?.active_licenses ?? 0}
          </div>
          <div className="mt-1 text-[11px] text-[#78716C] font-mono-code">
            SHA-256 hardware bound
          </div>
        </div>

        <div className="p-4 rounded-xl bg-[#FAFAF9] border border-[#F0EFEC]">
          <div className="text-xs text-[#78716C]">Ready to Activate</div>
          <div className="mt-1.5 text-2xl font-medium tracking-tight tabular text-[#B45309]">
            {stats?.issued_licenses ?? 0}
          </div>
          <div className="mt-1 text-[11px] text-[#78716C] font-mono-code">
            Unbound (0/1 seats)
          </div>
        </div>

        <div className="p-4 rounded-xl bg-[#FAFAF9] border border-[#F0EFEC]">
          <div className="text-xs text-[#78716C]">Revoked / Blocked</div>
          <div className="mt-1.5 text-2xl font-medium tracking-tight tabular text-[#BE123C]">
            {stats?.revoked_licenses ?? 0}
          </div>
          <div className="mt-1 text-[11px] text-[#78716C] font-mono-code">
            {stats?.blocked_attempts ?? 0} piracy attempts denied
          </div>
        </div>
      </div>

      {/* Live Cryptographic Verification Highlight (ElevenLabs Playground Style) */}
      {featuredActive && (
        <div className="rounded-2xl border border-[#E7E5E4] p-5 bg-[#FCFCFB] space-y-3.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <div className="text-sm font-medium text-[#1C1917]">
                Live Cryptographic Verification Snapshot
              </div>
              <div className="text-xs text-[#78716C]">
                Entitas lisensi aktif terbaru yang terikat secara kriptografis pada rantai blok lokal.
              </div>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={() => onInspectLicense(featuredActive)}
                className="cg-btn text-xs text-[#57534E] hover:text-[#1C1917] underline underline-offset-4"
              >
                Inspect Provenance
              </button>
              <button
                onClick={() => onNavigate("attacklab")}
                className="cg-btn px-3 py-1.5 rounded-full bg-[#F5F5F4] hover:bg-[#EEECE7] text-xs font-medium text-[#1C1917]"
              >
                Open Attack Playground →
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div className="p-3.5 rounded-xl bg-white border border-[#E7E5E4]">
              <div className="text-[11px] text-[#78716C]">License Key</div>
              <div className="font-mono-code text-xs font-semibold text-[#1C1917] mt-1">
                {featuredActive.license_key}
              </div>
              <div className="text-[11px] text-[#78716C] mt-0.5">{featuredActive.holder_name}</div>
            </div>

            <div className="p-3.5 rounded-xl bg-white border border-[#E7E5E4]">
              <div className="text-[11px] text-[#78716C]">Bound Device (SHA-256)</div>
              <div className="font-mono-code text-xs text-[#57534E] mt-1 truncate">
                {featuredActive.device_hash
                  ? `${featuredActive.device_hash.slice(0, 12)}…${featuredActive.device_hash.slice(-8)}`
                  : "— Unbound"}
              </div>
              <div className="text-[11px] text-[#78716C] mt-0.5">
                {featuredActive.device_label ?? "Awaiting client activation"}
              </div>
            </div>

            <div
              className={`p-3.5 rounded-xl border flex items-center justify-between ${
                stats?.chain_valid
                  ? "bg-[#ECFDF5] border-[#A7F3D0]"
                  : "bg-[#FFF1F2] border-[#FECDD3]"
              }`}
            >
              <div>
                <div
                  className={`text-[11px] ${
                    stats?.chain_valid ? "text-[#047857]" : "text-[#BE123C]"
                  }`}
                >
                  Ed25519 Ledger Verdict
                </div>
                <div
                  className={`font-mono-code text-xs font-semibold mt-0.5 ${
                    stats?.chain_valid ? "text-[#047857]" : "text-[#BE123C]"
                  }`}
                >
                  {stats?.chain_valid ? "VERIFIED ✓" : "TAMPER DETECTED"}
                </div>
              </div>
              <ShieldCheck
                className={`w-5 h-5 ${
                  stats?.chain_valid ? "text-[#047857]" : "text-[#BE123C]"
                }`}
              />
            </div>
          </div>
        </div>
      )}

      {/* Main 2-Column Split: Ledger Activity + Quick Issue */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="lg:col-span-7 rounded-2xl border border-[#E7E5E4] bg-white overflow-hidden">
          <div className="px-5 py-3.5 border-b border-[#F0EFEC] flex items-center justify-between">
            <div>
              <h2 className="text-sm font-medium text-[#1C1917]">Recent Blockchain Transactions</h2>
              <p className="text-xs text-[#78716C]">Catatan transaksi bertanda tangan Ed25519 terbaru.</p>
            </div>
            <button
              onClick={() => onNavigate("explorer")}
              className="cg-btn inline-flex items-center gap-1 text-xs font-medium text-[#57534E] hover:text-[#1C1917]"
            >
              <span>Full Ledger</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-[#F0EFEC] bg-[#FAFAF9] text-[11px] font-medium uppercase tracking-wider text-[#78716C]">
                  <th className="py-2.5 px-5">Block</th>
                  <th className="py-2.5 px-3">Event</th>
                  <th className="py-2.5 px-3">License Key</th>
                  <th className="py-2.5 px-5 text-right">Hash</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#F5F5F4] text-xs">
                {(stats?.recent_blocks ?? []).map((b) => (
                  <tr key={b.index} className="cg-row-hover">
                    <td className="py-3 px-5 font-mono-code text-[#57534E]">#{b.index}</td>
                    <td className="py-3 px-3">
                      <StatusBadge status={b.tx_type} />
                    </td>
                    <td className="py-3 px-3 font-mono-code text-[#1C1917]">
                      {String(b.payload?.license_key ?? "—")}
                    </td>
                    <td className="py-3 px-5 text-right font-mono-code text-[#78716C]">
                      {b.hash.slice(0, 8)}…{b.hash.slice(-6)}
                    </td>
                  </tr>
                ))}
                {(!stats || stats.recent_blocks.length === 0) && (
                  <tr>
                    <td colSpan={4} className="py-8 text-center text-xs text-[#78716C]">
                      Belum ada transaksi lisensi.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Quick Issue License Studio Card */}
        <div
          id="quick-issue-card"
          className="lg:col-span-5 rounded-2xl border border-[#E7E5E4] bg-[#FCFCFB] p-5 flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center gap-2 mb-1">
              <KeyRound className="w-4 h-4 text-[#1C1917]" />
              <h2 className="text-sm font-medium text-[#1C1917]">Quick Issue License</h2>
            </div>
            <p className="text-xs text-[#78716C] mb-4">
              Tanda tangani payload dengan kunci privat Ed25519 dan tambang blok baru secara instan.
            </p>

            <form onSubmit={handleIssue} className="space-y-3">
              <div>
                <label className="block text-xs font-medium text-[#57534E] mb-1">
                  Holder Name
                </label>
                <input
                  type="text"
                  required
                  value={holderName}
                  onChange={(e) => setHolderName(e.target.value)}
                  className="w-full px-3.5 py-2 text-xs bg-white border border-[#E7E5E4] rounded-xl text-[#1C1917] focus:outline-none focus:border-[#1C1917]"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-[#57534E] mb-1">
                  Holder Email
                </label>
                <input
                  type="email"
                  required
                  value={holderEmail}
                  onChange={(e) => setHolderEmail(e.target.value)}
                  className="w-full px-3.5 py-2 text-xs bg-white border border-[#E7E5E4] rounded-xl text-[#1C1917] focus:outline-none focus:border-[#1C1917]"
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
                  surface="white"
                />
              </div>

              <button
                type="submit"
                disabled={submitting || stats?.chain_valid === false}
                className="cg-btn w-full py-2.5 px-4 rounded-full bg-[#1C1917] hover:bg-[#292524] disabled:opacity-50 text-white text-xs font-medium inline-flex items-center justify-center gap-2"
              >
                {submitting && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                <span>
                  {stats?.chain_valid === false
                    ? "Ledger Corrupted — Restore First"
                    : "Sign (Ed25519) & Issue License"}
                </span>
              </button>
            </form>
          </div>

          {issuedResult && (
            <div className="mt-4 p-3.5 rounded-xl bg-white border border-[#E7E5E4] space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-medium text-[#047857] font-mono-code">
                  ✓ Mined in Block #{issuedResult.block_index} ({issuedResult.mining_ms}ms)
                </span>
                <button
                  onClick={handleCopyIssued}
                  className="cg-btn inline-flex items-center gap-1 text-[11px] font-mono-code text-[#1C1917] hover:underline"
                >
                  {copiedKey ? (
                    <Check className="w-3 h-3 text-[#047857]" />
                  ) : (
                    <Copy className="w-3 h-3" />
                  )}
                  <span>{copiedKey ? "Copied" : "Copy Key"}</span>
                </button>
              </div>
              <div className="font-mono-code text-xs font-semibold text-[#1C1917]">
                {issuedResult.license_key}
              </div>
              <div className="font-mono-code text-[10px] text-[#78716C] truncate">
                Hash: {issuedResult.block_hash}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

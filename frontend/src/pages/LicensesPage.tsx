import React, { useMemo, useState } from "react";
import { Check, Copy, Eye, EyeOff, PanelRightOpen, Search, ShieldOff } from "lucide-react";
import { revokeLicense } from "../api";
import type { LicenseItem, LicenseStatus } from "../types";
import { StatusBadge } from "../components/StatusBadge";

interface LicensesPageProps {
  licenses: LicenseItem[];
  chainValid: boolean;
  onRefresh: () => Promise<void>;
  onOpenIssueModal: () => void;
  onInspectLicense: (license: LicenseItem) => void;
  onToast: (msg: string, tone?: "success" | "error") => void;
}

function maskKey(key: string): string {
  const parts = key.split("-");
  if (parts.length === 4) {
    return `${parts[0]}-${parts[1]}-••••-${parts[3]}`;
  }
  return key;
}

export const LicensesPage: React.FC<LicensesPageProps> = ({
  licenses,
  chainValid,
  onRefresh,
  onOpenIssueModal,
  onInspectLicense,
  onToast,
}) => {
  const [filter, setFilter] = useState<"ALL" | LicenseStatus>("ALL");
  const [query, setQuery] = useState("");
  const [revealed, setRevealed] = useState<Record<string, boolean>>({});
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [revokingKey, setRevokingKey] = useState<string | null>(null);
  const [revokeReason, setRevokeReason] = useState("Detected unauthorized sharing / key leak");

  const counts = useMemo(
    () => ({
      ALL: licenses.length,
      ACTIVE: licenses.filter((l) => l.status === "ACTIVE").length,
      ISSUED: licenses.filter((l) => l.status === "ISSUED").length,
      REVOKED: licenses.filter((l) => l.status === "REVOKED").length,
    }),
    [licenses]
  );

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return licenses.filter((item) => {
      if (filter !== "ALL" && item.status !== filter) return false;
      if (!q) return true;
      return (
        item.license_key.toLowerCase().includes(q) ||
        item.holder_name.toLowerCase().includes(q) ||
        item.product.toLowerCase().includes(q) ||
        (item.device_hash ?? "").toLowerCase().includes(q)
      );
    });
  }, [licenses, filter, query]);

  function handleCopy(key: string) {
    navigator.clipboard?.writeText(key).catch(() => {});
    setCopiedId(key);
    setTimeout(() => setCopiedId(null), 1300);
  }

  async function confirmRevoke(key: string) {
    try {
      const res = await revokeLicense({
        license_key: key,
        reason: revokeReason.trim() || "Revoked by vendor authority",
      });
      setRevokingKey(null);
      await onRefresh();
      onToast(`Lisensi ${key} berhasil di-REVOKE di Blok #${res.block_index}`);
    } catch (err) {
      onToast(err instanceof Error ? err.message : "Gagal mencabut lisensi", "error");
    }
  }

  return (
    <div className="cg-panel-enter space-y-4">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="inline-flex items-center bg-[#FAFAF9] border border-[#E7E5E4] rounded-full p-0.5 text-xs">
          {(["ALL", "ACTIVE", "ISSUED", "REVOKED"] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setFilter(tab)}
              className={`cg-btn px-3 py-1 rounded-full font-medium ${
                filter === tab
                  ? "bg-white text-[#1C1917] editorial-pill-card"
                  : "text-[#57534E] hover:text-[#1C1917]"
              }`}
            >
              {tab === "ALL" ? "All" : tab.charAt(0) + tab.slice(1).toLowerCase()}{" "}
              <span className="font-mono-code text-[11px] text-[#78716C] tabular">
                ({counts[tab]})
              </span>
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-[#78716C] absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search key, holder, or device hash..."
              className="w-60 pl-8 pr-3 py-1.5 text-xs bg-[#FAFAF9] border border-[#E7E5E4] rounded-full text-[#1C1917] focus:outline-none focus:bg-white focus:border-[#1C1917]"
            />
          </div>
          <button
            onClick={onOpenIssueModal}
            className="cg-btn px-3.5 py-1.5 rounded-full bg-[#1C1917] hover:bg-[#292524] text-white text-xs font-medium"
          >
            + Issue Key
          </button>
        </div>
      </div>

      {/* Inline Revoke Confirmation Bar */}
      {revokingKey && (
        <div className="bg-[#FFF1F2] border border-[#FECDD3] rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex-1 min-w-[240px]">
            <div className="text-xs font-semibold text-[#BE123C]">
              Konfirmasi Pencabutan Lisensi (Immutable Kill-Switch):{" "}
              <span className="font-mono-code">{revokingKey}</span>
            </div>
            <input
              type="text"
              value={revokeReason}
              onChange={(e) => setRevokeReason(e.target.value)}
              placeholder="Alasan pencabutan..."
              className="mt-1.5 w-full max-w-md px-3 py-1.5 text-xs bg-white border border-[#FECDD3] rounded-xl text-[#1C1917] focus:outline-none focus:border-[#BE123C]"
            />
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setRevokingKey(null)}
              className="cg-btn px-3.5 py-1.5 rounded-full bg-white border border-[#E7E5E4] text-xs text-[#57534E]"
            >
              Cancel
            </button>
            <button
              onClick={() => confirmRevoke(revokingKey)}
              className="cg-btn px-4 py-1.5 rounded-full bg-[#BE123C] text-white text-xs font-medium"
            >
              Mine LICENSE_REVOKED Block
            </button>
          </div>
        </div>
      )}

      {/* License Table */}
      <div className="rounded-2xl border border-[#E7E5E4] bg-white overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-[#F0EFEC] bg-[#FAFAF9] text-[11px] font-medium uppercase tracking-wider text-[#78716C]">
                <th className="py-3 px-5">License Key</th>
                <th className="py-3 px-3">Holder &amp; Product</th>
                <th className="py-3 px-3">Bound Device Hash (SHA-256)</th>
                <th className="py-3 px-3">Status</th>
                <th className="py-3 px-5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F5F5F4] text-xs">
              {filtered.map((item) => {
                const isRevealed = Boolean(revealed[item.license_key]);
                return (
                  <tr key={item.license_key} className="cg-row-hover">
                    <td className="py-3.5 px-5">
                      <div className="flex items-center gap-1.5">
                        <span
                          className={`font-mono-code font-medium ${
                            item.status === "REVOKED"
                              ? "line-through text-[#78716C]"
                              : "text-[#1C1917]"
                          }`}
                        >
                          {isRevealed ? item.license_key : maskKey(item.license_key)}
                        </span>
                        <button
                          onClick={() =>
                            setRevealed((prev) => ({
                              ...prev,
                              [item.license_key]: !prev[item.license_key],
                            }))
                          }
                          className="cg-btn p-1 text-[#78716C] hover:text-[#1C1917]"
                          title={isRevealed ? "Mask key" : "Reveal key"}
                        >
                          {isRevealed ? (
                            <EyeOff className="w-3.5 h-3.5" />
                          ) : (
                            <Eye className="w-3.5 h-3.5" />
                          )}
                        </button>
                        <button
                          onClick={() => handleCopy(item.license_key)}
                          className="cg-btn p-1 text-[#78716C] hover:text-[#1C1917]"
                          title="Copy license key"
                        >
                          {copiedId === item.license_key ? (
                            <Check className="w-3.5 h-3.5 text-[#047857]" />
                          ) : (
                            <Copy className="w-3.5 h-3.5" />
                          )}
                        </button>
                      </div>
                    </td>

                    <td className="py-3.5 px-3">
                      <div className="font-medium text-[#1C1917]">{item.holder_name}</div>
                      <div className="text-[11px] text-[#78716C]">{item.product}</div>
                    </td>

                    <td className="py-3.5 px-3 font-mono-code text-[#57534E]">
                      {item.device_hash ? (
                        <span title={item.device_hash}>
                          {item.device_hash.slice(0, 10)}…{item.device_hash.slice(-6)}
                        </span>
                      ) : (
                        <span className="text-[#78716C]">— Unbound (0/1 seat)</span>
                      )}
                    </td>

                    <td className="py-3.5 px-3">
                      <StatusBadge status={item.status} />
                    </td>

                    <td className="py-3.5 px-5 text-right">
                      <div className="inline-flex items-center gap-1.5">
                        <button
                          onClick={() => onInspectLicense(item)}
                          className="cg-btn inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-[#F5F5F4] hover:bg-[#EEECE7] text-[11px] font-medium text-[#1C1917]"
                        >
                          <PanelRightOpen className="w-3 h-3" />
                          <span>Inspect</span>
                        </button>
                        {item.status !== "REVOKED" ? (
                          <button
                            disabled={!chainValid}
                            onClick={() => setRevokingKey(item.license_key)}
                            className="cg-btn inline-flex items-center gap-1 px-2.5 py-1 rounded-full border border-[#FECDD3] bg-[#FFF1F2] text-[11px] font-medium text-[#BE123C] disabled:opacity-40"
                          >
                            <ShieldOff className="w-3 h-3" />
                            <span>Revoke</span>
                          </button>
                        ) : (
                          <span className="font-mono-code text-[11px] text-[#78716C] pl-1">
                            #{item.revoked_block}
                          </span>
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })}

              {filtered.length === 0 && (
                <tr>
                  <td colSpan={5} className="py-10 text-center text-xs text-[#78716C]">
                    Tidak ada lisensi yang cocok dengan filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

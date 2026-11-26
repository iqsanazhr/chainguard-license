import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowDown,
  CheckCircle2,
  Link2,
  RefreshCw,
  RotateCcw,
  ShieldAlert,
} from "lucide-react";
import { restoreCleanLedger, tamperBlock } from "../api";
import type { BlockRecord, ChainResponse } from "../types";
import { StatusBadge } from "../components/StatusBadge";

interface ExplorerPageProps {
  chain: ChainResponse | null;
  onRefresh: () => Promise<void>;
  onToast: (msg: string, tone?: "success" | "error") => void;
}

export const ExplorerPage: React.FC<ExplorerPageProps> = ({
  chain,
  onRefresh,
  onToast,
}) => {
  const [selectedIndex, setSelectedIndex] = useState<number>(0);
  const [newestFirst, setNewestFirst] = useState<boolean>(true);
  const [busy, setBusy] = useState(false);

  const blocks = chain?.blocks ?? [];

  useEffect(() => {
    if (blocks.length > 0 && selectedIndex >= blocks.length) {
      setSelectedIndex(blocks.length - 1);
    } else if (blocks.length > 0 && selectedIndex === 0) {
      setSelectedIndex(blocks.length - 1);
    }
  }, [blocks.length]);

  const displayedBlocks = newestFirst ? [...blocks].reverse() : blocks;
  const activeBlock: BlockRecord | undefined = blocks[selectedIndex] ?? blocks[0];

  async function handleTamper() {
    setBusy(true);
    try {
      const targetIdx = blocks.length > 2 ? 2 : 1;
      const res = await tamperBlock(targetIdx);
      await onRefresh();
      setSelectedIndex(res.tampered_block);
      onToast(
        `Simulasi Tamper pada Blok #${res.tampered_block} dijalankan — Integritas Rantai RUSAK terdeteksi!`,
        "error"
      );
    } catch (err) {
      onToast(err instanceof Error ? err.message : "Gagal menjalankan simulasi tamper", "error");
    } finally {
      setBusy(false);
    }
  }

  async function handleRestore() {
    setBusy(true);
    try {
      await restoreCleanLedger();
      await onRefresh();
      onToast("Ledger bersih berhasil dipulihkan — seluruh blok kembali VALID.");
    } catch (err) {
      onToast(err instanceof Error ? err.message : "Gagal memulihkan ledger", "error");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="cg-panel-enter space-y-5">
      {/* Integrity Audit Banner */}
      <div
        className={`rounded-2xl p-4 border flex flex-wrap items-center justify-between gap-3 ${
          chain?.chain_valid
            ? "bg-[#FAFAF9] border-[#E7E5E4]"
            : "bg-[#FFF1F2] border-[#FECDD3]"
        }`}
      >
        <div className="flex items-start gap-3">
          {chain?.chain_valid ? (
            <CheckCircle2 className="w-4 h-4 text-[#047857] shrink-0 mt-0.5" />
          ) : (
            <AlertTriangle className="w-4 h-4 text-[#BE123C] shrink-0 mt-0.5" />
          )}
          <div>
            <div
              className={`text-xs font-semibold ${
                chain?.chain_valid ? "text-[#047857]" : "text-[#BE123C]"
              }`}
            >
              {chain?.chain_valid
                ? `Ledger Integrity Verified — ${chain.block_count}/${chain.block_count} Blocks & Ed25519 Signatures Intact`
                : `TAMPER DETECTED — Broken Blocks: ${chain?.broken_blocks.map((i) => `#${i}`).join(", ")}`}
            </div>
            <div className="text-[11px] text-[#57534E] mt-0.5">
              {chain?.chain_valid
                ? `Seluruh blok memenuhi SHA-256 PoW (prefix "${"0".repeat(chain.difficulty)}"), prev_hash cocok, dan tanda tangan Ed25519 sah.`
                : "Server otomatis masuk mode fail-closed: seluruh permintaan aktivasi & verifikasi klien ditolak sampai ledger dipulihkan."}
            </div>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            disabled={busy}
            onClick={() => onRefresh()}
            className="cg-btn inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-white border border-[#E7E5E4] text-xs font-medium text-[#1C1917]"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Re-Verify</span>
          </button>
          <button
            disabled={busy}
            onClick={handleTamper}
            className="cg-btn inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-[#FECDD3] bg-[#FFF1F2] text-xs font-medium text-[#BE123C]"
          >
            <ShieldAlert className="w-3.5 h-3.5" />
            <span>Simulate Tamper Block #2</span>
          </button>
          {!chain?.chain_valid && (
            <button
              disabled={busy}
              onClick={handleRestore}
              className="cg-btn inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-[#1C1917] text-white text-xs font-medium"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Restore Clean Ledger</span>
            </button>
          )}
        </div>
      </div>

      {/* Master-Detail 2-Column Layout: Vertical Linked Chain (No horizontal scroll!) + Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* LEFT COLUMN (5/12): Vertical Linked Block Timeline */}
        <div className="lg:col-span-5 rounded-2xl border border-[#E7E5E4] bg-[#FCFCFB] p-4 space-y-3">
          <div className="flex items-center justify-between pb-2 border-b border-[#F0EFEC]">
            <div>
              <div className="text-xs font-semibold text-[#1C1917]">
                Immutable Block Chain ({blocks.length})
              </div>
              <div className="text-[11px] text-[#78716C]">
                Pilih blok untuk melihat header hash &amp; tanda tangan
              </div>
            </div>
            <button
              onClick={() => setNewestFirst((prev) => !prev)}
              className="cg-btn px-2.5 py-1 rounded-full bg-white border border-[#E7E5E4] font-mono-code text-[10px] text-[#57534E]"
            >
              {newestFirst ? "Newest ↓" : "Genesis ↓"}
            </button>
          </div>

          <div className="max-h-[540px] overflow-y-auto pr-1 space-y-0">
            {displayedBlocks.map((b, idx) => {
              const broken = b.is_valid === false;
              const isSelected = b.index === activeBlock?.index;
              const keyLabel = b.payload?.license_key ? String(b.payload.license_key) : null;

              return (
                <div key={b.index} className="flex flex-col">
                  <button
                    onClick={() => setSelectedIndex(b.index)}
                    className={`cg-block-card cg-btn w-full text-left p-3.5 rounded-xl border ${
                      broken
                        ? "bg-[#FFF1F2] border-[#BE123C]"
                        : isSelected
                        ? "bg-white border-[#1C1917] editorial-pill-card"
                        : "bg-white/75 border-[#E7E5E4]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2 min-w-0">
                        <span
                          className={`w-2 h-2 rounded-full shrink-0 ${
                            broken ? "bg-[#BE123C]" : "bg-[#10B981]"
                          }`}
                        />
                        <span
                          className={`font-mono-code text-xs font-semibold ${
                            broken ? "text-[#BE123C]" : "text-[#1C1917]"
                          }`}
                        >
                          Block #{b.index}
                        </span>
                        <StatusBadge status={b.tx_type} />
                      </div>
                      <span className="font-mono-code text-[10px] text-[#78716C] shrink-0">
                        {b.timestamp.slice(11, 19)}Z
                      </span>
                    </div>

                    <div className="mt-2 flex items-center justify-between gap-2 text-[11px]">
                      <span className="font-mono-code text-[#57534E] truncate">
                        {keyLabel ?? "Genesis Authority Anchor"}
                      </span>
                      <span className="font-mono-code text-[10px] text-[#78716C] shrink-0">
                        {b.hash.slice(0, 10)}…
                      </span>
                    </div>
                  </button>

                  {idx < displayedBlocks.length - 1 && (
                    <div className="flex items-center justify-center py-1">
                      <div
                        className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono-code ${
                          broken ? "text-[#BE123C]" : "text-[#A8A29E]"
                        }`}
                      >
                        <ArrowDown className="w-3 h-3" />
                        <span>{broken ? "hash link broken" : "prev_hash"}</span>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* RIGHT COLUMN (7/12): Cryptographic Block Inspector */}
        {activeBlock && (
          <div className="lg:col-span-7 space-y-4">
            <div className="bg-[#FAFAF9] border border-[#E7E5E4] rounded-2xl p-5 space-y-3">
              <div className="flex items-center justify-between pb-3 border-b border-[#E7E5E4]">
                <div className="flex items-center gap-2">
                  <Link2 className="w-4 h-4 text-[#57534E]" />
                  <span className="text-sm font-medium text-[#1C1917]">
                    Block #{activeBlock.index} Cryptographic Header
                  </span>
                </div>
                <StatusBadge status={activeBlock.is_valid === false ? "TAMPERED" : "VALID"} />
              </div>

              {activeBlock.validation_errors && activeBlock.validation_errors.length > 0 && (
                <div className="p-3 rounded-xl bg-[#FFF1F2] border border-[#FECDD3] text-xs text-[#BE123C] space-y-0.5">
                  {activeBlock.validation_errors.map((err, i) => (
                    <div key={i}>• {err}</div>
                  ))}
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                <div className="p-3 rounded-xl bg-white border border-[#F0EFEC]">
                  <div className="text-[10px] uppercase tracking-wider text-[#78716C]">Timestamp</div>
                  <div className="mt-1 font-mono-code text-[11px] text-[#1C1917]">
                    {activeBlock.timestamp}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-white border border-[#F0EFEC]">
                  <div className="text-[10px] uppercase tracking-wider text-[#78716C]">Tx Type</div>
                  <div className="mt-1 font-mono-code text-[11px] text-[#1C1917]">
                    {activeBlock.tx_type}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-white border border-[#F0EFEC]">
                  <div className="text-[10px] uppercase tracking-wider text-[#78716C]">PoW Nonce</div>
                  <div className="mt-1 font-mono-code text-[11px] text-[#1C1917] tabular">
                    {activeBlock.nonce}
                  </div>
                </div>
              </div>

              <div className="space-y-2 pt-1">
                <div className="p-3 rounded-xl bg-white border border-[#F0EFEC]">
                  <div className="text-[10px] uppercase tracking-wider text-[#78716C]">
                    Previous Block Hash (Chain Link)
                  </div>
                  <div className="font-mono-code text-[11px] text-[#57534E] break-all mt-1">
                    {activeBlock.prev_hash}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-white border border-[#E7E5E4]">
                  <div className="text-[10px] uppercase tracking-wider text-[#78716C]">
                    Current Block Hash (SHA-256)
                  </div>
                  <div className="font-mono-code text-[11px] text-[#1C1917] font-semibold break-all mt-1">
                    {activeBlock.hash}
                  </div>
                </div>
              </div>
            </div>

            <div className="rounded-2xl p-5 bg-[#1C1917] text-[#FAFAF9] border border-[#292524]">
              <div className="flex items-center justify-between mb-3 pb-2.5 border-b border-white/10">
                <span className="font-mono-code text-xs text-[#A8A29E]">
                  Canonical Payload &amp; Ed25519 Signature
                </span>
                <span
                  className={`font-mono-code text-[10px] px-2.5 py-0.5 rounded-full border ${
                    activeBlock.is_valid === false
                      ? "bg-rose-500/15 text-rose-400 border-rose-500/30"
                      : "bg-emerald-500/15 text-emerald-400 border-emerald-500/30"
                  }`}
                >
                  {activeBlock.index === 0
                    ? "Genesis Anchor"
                    : activeBlock.is_valid === false
                    ? "Ed25519 / Hash Mismatch"
                    : "Ed25519 Verified"}
                </span>
              </div>
              <pre className="dark-scroll font-mono-code text-[11px] leading-relaxed text-[#E7E5E4] max-h-[260px] overflow-auto whitespace-pre-wrap break-all">
                {JSON.stringify(
                  {
                    tx_type: activeBlock.tx_type,
                    payload: activeBlock.payload,
                    signature: activeBlock.signature,
                  },
                  null,
                  2
                )}
              </pre>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

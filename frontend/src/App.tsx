import React, { useCallback, useEffect, useState } from "react";
import {
  Blocks,
  Check,
  Copy,
  KeyRound,
  LayoutDashboard,
  Plus,
  Search,
  ShieldAlert,
  TerminalSquare,
} from "lucide-react";
import {
  fetchAuditEvents,
  fetchChain,
  fetchLicenses,
  fetchStats,
  restoreCleanLedger,
  revokeLicense,
  tamperBlock,
} from "./api";
import type {
  AuditEventItem,
  ChainResponse,
  IssueResponse,
  LicenseItem,
  StatsResponse,
} from "./types";
import { CommandPalette, type PageId } from "./components/CommandPalette";
import { IssueLicenseModal } from "./components/IssueLicenseModal";
import { LicenseInspectorDrawer } from "./components/LicenseInspectorDrawer";
import { OverviewPage } from "./pages/OverviewPage";
import { LicensesPage } from "./pages/LicensesPage";
import { ExplorerPage } from "./pages/ExplorerPage";
import { AttackLabPage } from "./pages/AttackLabPage";
import { ClientGuidePage } from "./pages/ClientGuidePage";

const PAGE_META: Record<PageId, { subtitle: string; title: string }> = {
  overview: {
    subtitle: "ChainGuard License Studio • Iqsan Nuryadi",
    title: "Licensing & Verification Overview",
  },
  licenses: {
    subtitle: "Entitlements & Hardware Node-Locking",
    title: "Licenses & Bound Devices",
  },
  explorer: {
    subtitle: "SHA-256 Hash Chaining & Ed25519 Audit",
    title: "Blockchain Ledger Explorer",
  },
  attacklab: {
    subtitle: "Interactive Red-Team Verification Workbench",
    title: "Activation & Attack Playground",
  },
  client: {
    subtitle: "2 Protected Desktop Apps (macOS Frameless + Ed25519)",
    title: "Example Client Software",
  },
};

export const App: React.FC = () => {
  const [page, setPage] = useState<PageId>("overview");
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [licenses, setLicenses] = useState<LicenseItem[]>([]);
  const [chain, setChain] = useState<ChainResponse | null>(null);
  const [auditEvents, setAuditEvents] = useState<AuditEventItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [errorBanner, setErrorBanner] = useState<string | null>(null);
  const [copiedPk, setCopiedPk] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [issueModalOpen, setIssueModalOpen] = useState(false);
  const [inspectedLicense, setInspectedLicense] = useState<LicenseItem | null>(null);
  const [toast, setToast] = useState<{ msg: string; tone: "success" | "error" } | null>(null);

  const showToast = useCallback((msg: string, tone: "success" | "error" = "success") => {
    setToast({ msg, tone });
    setTimeout(() => {
      setToast((curr) => (curr?.msg === msg ? null : curr));
    }, 3200);
  }, []);

  const refreshAll = useCallback(async () => {
    try {
      const [s, l, c, a] = await Promise.all([
        fetchStats(),
        fetchLicenses(),
        fetchChain(),
        fetchAuditEvents(),
      ]);
      setStats(s);
      setLicenses(l.licenses);
      setChain(c);
      setAuditEvents(a.events);
      setErrorBanner(null);
    } catch (err) {
      setErrorBanner(
        err instanceof Error
          ? `Tidak dapat terhubung ke ChainGuard API: ${err.message}`
          : "Tidak dapat terhubung ke ChainGuard API"
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  // High-frequency keyboard shortcuts (instant 0ms per Emil Kowalski rules)
  useEffect(() => {
    let gPressed = false;
    let timer: number | undefined;
    function onKeyDown(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCmdOpen((prev) => !prev);
        return;
      }
      if (e.key === "Escape") {
        setCmdOpen(false);
        setIssueModalOpen(false);
        setInspectedLicense(null);
        return;
      }
      const target = e.target as HTMLElement | null;
      if (target && ["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName)) return;
      const k = e.key.toLowerCase();
      if (k === "g") {
        gPressed = true;
        window.clearTimeout(timer);
        timer = window.setTimeout(() => {
          gPressed = false;
        }, 600);
        return;
      }
      if (gPressed) {
        gPressed = false;
        if (k === "o") setPage("overview");
        else if (k === "l") setPage("licenses");
        else if (k === "e") setPage("explorer");
        else if (k === "a") setPage("attacklab");
        else if (k === "c") setPage("client");
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const pubKey = stats?.public_key_hex ?? chain?.public_key_hex ?? "";
  const chainValid = stats?.chain_valid ?? true;
  const totalBlocks = stats?.block_count ?? 0;
  const brokenCount = stats?.errors?.length ?? 0;
  const integrityPct =
    totalBlocks > 0
      ? Math.max(0, Math.round(((totalBlocks - brokenCount) / totalBlocks) * 100))
      : 100;

  function copyPublicKey() {
    if (!pubKey) return;
    navigator.clipboard?.writeText(pubKey).catch(() => {});
    setCopiedPk(true);
    showToast("Authority Ed25519 Public Key disalin ke clipboard.");
    setTimeout(() => setCopiedPk(false), 1400);
  }

  async function handleModalIssued(res: IssueResponse) {
    await refreshAll();
    showToast(`Lisensi ${res.license_key} ditambang di Blok #${res.block_index} (${res.mining_ms}ms)`);
  }

  async function handleQuickTamper() {
    try {
      const targetIdx = totalBlocks > 2 ? 2 : 1;
      await tamperBlock(targetIdx);
      await refreshAll();
      setPage("explorer");
      showToast(`Simulasi Tamper Blok #${targetIdx} dijalankan — Chain Integrity BROKEN!`, "error");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Gagal simulasi tamper", "error");
    }
  }

  async function handleQuickRestore() {
    try {
      await restoreCleanLedger();
      await refreshAll();
      showToast("Ledger bersih berhasil dipulihkan — integritas 100% VALID.");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Gagal memulihkan ledger", "error");
    }
  }

  async function handleDrawerRevoke(key: string) {
    try {
      const res = await revokeLicense({
        license_key: key,
        reason: "Revoked via Cryptographic Inspector Drawer",
      });
      await refreshAll();
      showToast(`Lisensi ${key} di-REVOKE pada Blok #${res.block_index}`);
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Gagal mencabut lisensi", "error");
    }
  }

  const meta = PAGE_META[page];

  return (
    <div className="min-h-screen bg-[#F7F6F3] text-[#1C1917] flex flex-col md:flex-row p-2.5 md:p-3.5 gap-3">
      {/* Seamless Borderless Warm Editorial Sidebar */}
      <aside className="w-full md:w-[238px] shrink-0 px-2 py-2 flex flex-col justify-between">
        <div>
          {/* Brand */}
          <div className="flex items-center justify-between px-2.5 py-1.5 mb-5">
            <div className="flex items-center gap-2.5">
              <div className="w-7 h-7 rounded-lg bg-[#1C1917] text-[#FAFAF9] flex items-center justify-center font-mono-code text-xs font-semibold">
                CG
              </div>
              <div>
                <div className="text-sm font-semibold tracking-tight leading-none text-[#1C1917]">
                  ChainGuard
                </div>
                <div className="text-[11px] text-[#78716C] mt-0.5">License Studio</div>
              </div>
            </div>
            <span className="font-mono-code text-[10px] text-[#78716C]">v2.1</span>
          </div>

          {/* Nav Group 1 */}
          <div className="text-[10px] font-mono-code uppercase tracking-wider text-[#A8A29E] px-3 mb-1.5">
            Workspace
          </div>
          <nav className="space-y-1 text-[13px]">
            {[
              { id: "overview" as const, label: "Overview", icon: LayoutDashboard, count: null },
              {
                id: "licenses" as const,
                label: "Licenses & Seats",
                icon: KeyRound,
                count: stats?.total_licenses ?? 0,
              },
              {
                id: "explorer" as const,
                label: "Blockchain Ledger",
                icon: Blocks,
                count: stats?.block_count ?? 0,
              },
              {
                id: "attacklab" as const,
                label: "Attack Playground",
                icon: ShieldAlert,
                count: null,
              },
            ].map((item) => {
              const Icon = item.icon;
              const active = page === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setPage(item.id)}
                  className={`cg-nav-item w-full flex items-center justify-between px-3 py-2 rounded-xl text-left ${
                    active
                      ? "bg-white text-[#1C1917] font-medium editorial-pill-card"
                      : "text-[#57534E] cg-side-hover"
                  }`}
                >
                  <span className="flex items-center gap-2.5">
                    <Icon className="w-4 h-4 shrink-0" />
                    <span>{item.label}</span>
                  </span>
                  {item.count !== null ? (
                    <span className="font-mono-code text-[11px] text-[#A8A29E] tabular">
                      {item.count}
                    </span>
                  ) : active ? (
                    <span className="w-1.5 h-1.5 rounded-full bg-[#1C1917]" />
                  ) : null}
                </button>
              );
            })}
          </nav>

          {/* Nav Group 2 */}
          <div className="mt-5 pt-4 border-t border-[#E7E5E4]/80">
            <div className="text-[10px] font-mono-code uppercase tracking-wider text-[#A8A29E] px-3 mb-1.5">
              Client Binary
            </div>
            <button
              onClick={() => setPage("client")}
              className={`cg-nav-item w-full flex items-center justify-between px-3 py-2 rounded-xl text-[13px] ${
                page === "client"
                  ? "bg-white text-[#1C1917] font-medium editorial-pill-card"
                  : "text-[#57534E] cg-side-hover"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <TerminalSquare className="w-4 h-4 shrink-0" />
                <span>Example Software (2)</span>
              </span>
              <span className="font-mono-code text-[10px] text-[#A8A29E]">.py</span>
            </button>
          </div>
        </div>

        {/* Bottom Ledger Integrity Meter */}
        <div className="mt-6 space-y-2">
          <div className="p-3.5 rounded-2xl bg-[#EFEEE9] space-y-2">
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-[#1C1917]">Ledger Integrity</span>
              <span
                className={`font-mono-code text-[11px] font-semibold tabular ${
                  chainValid ? "text-[#047857]" : "text-[#BE123C]"
                }`}
              >
                {chainValid ? `${integrityPct}%` : "TAMPERED"}
              </span>
            </div>
            <div className="w-full h-1.5 rounded-full bg-[#E2E0D9] overflow-hidden">
              <div
                className={`h-full rounded-full ${
                  chainValid ? "bg-[#1C1917]" : "bg-[#BE123C]"
                }`}
                style={{ width: `${chainValid ? integrityPct : 35}%` }}
              />
            </div>
            <div className="flex items-center justify-between text-[11px] text-[#78716C]">
              <span>{totalBlocks} blocks • Ed25519</span>
              <button
                onClick={copyPublicKey}
                className="cg-btn inline-flex items-center gap-1 font-mono-code text-[10px] text-[#1C1917] hover:underline"
                title="Copy Authority Public Key"
              >
                {copiedPk ? <Check className="w-3 h-3 text-[#047857]" /> : <Copy className="w-3 h-3" />}
                <span>PubKey</span>
              </button>
            </div>
          </div>
        </div>
      </aside>

      {/* Floating Crisp White Main Workspace */}
      <main className="flex-1 bg-white rounded-2xl editorial-sheet p-5 md:p-7 flex flex-col min-w-0">
        {/* Editorial Page Header */}
        <header className="flex flex-wrap items-center justify-between gap-3 pb-5 mb-6 border-b border-[#F0EFEC]">
          <div>
            <div className="text-xs text-[#78716C]">{meta.subtitle}</div>
            <h1 className="text-xl font-normal tracking-tight text-[#1C1917] mt-0.5">
              {meta.title}
            </h1>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {/* Wider, proportionate Search Command Trigger Bar */}
            <button
              onClick={() => setCmdOpen(true)}
              className="cg-btn w-56 sm:w-64 md:w-72 inline-flex items-center justify-between gap-2 px-3.5 py-2 rounded-full bg-[#F5F5F4] hover:bg-[#EEECE7] border border-[#E7E5E4]/80 text-xs text-[#78716C]"
            >
              <span className="inline-flex items-center gap-2 truncate">
                <Search className="w-3.5 h-3.5 shrink-0 text-[#78716C]" />
                <span className="truncate">Search licenses, blocks, actions…</span>
              </span>
              <span className="font-mono-code text-[10px] px-1.5 py-0.5 rounded bg-white border border-[#E7E5E4] text-[#57534E] shrink-0">
                ⌘K
              </span>
            </button>

            <button
              onClick={() => setIssueModalOpen(true)}
              className="cg-btn inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-[#1C1917] hover:bg-[#292524] text-white text-xs font-medium"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>New License</span>
            </button>
          </div>
        </header>

        {errorBanner && (
          <div className="mb-5 p-3.5 rounded-xl bg-[#FFF1F2] border border-[#FECDD3] text-xs text-[#BE123C] flex items-center justify-between gap-3">
            <span>{errorBanner}</span>
            <button
              onClick={refreshAll}
              className="cg-btn px-3 py-1 rounded-full bg-white border border-[#FECDD3] text-[11px] font-medium"
            >
              Retry
            </button>
          </div>
        )}

        <div className="flex-1">
          {loading ? (
            <div className="py-16 text-center text-xs font-mono-code text-[#78716C]">
              Memverifikasi rantai blok dan memuat data ChainGuard…
            </div>
          ) : (
            <>
              {page === "overview" && (
                <OverviewPage
                  stats={stats}
                  licenses={licenses}
                  onRefresh={refreshAll}
                  onNavigate={setPage}
                  onInspectLicense={setInspectedLicense}
                  onToast={showToast}
                />
              )}
              {page === "licenses" && (
                <LicensesPage
                  licenses={licenses}
                  chainValid={chainValid}
                  onRefresh={refreshAll}
                  onOpenIssueModal={() => setIssueModalOpen(true)}
                  onInspectLicense={setInspectedLicense}
                  onToast={showToast}
                />
              )}
              {page === "explorer" && (
                <ExplorerPage
                  chain={chain}
                  onRefresh={refreshAll}
                  onToast={showToast}
                />
              )}
              {page === "attacklab" && (
                <AttackLabPage
                  licenses={licenses}
                  auditEvents={auditEvents}
                  onRefresh={refreshAll}
                  onToast={showToast}
                />
              )}
              {page === "client" && (
                <ClientGuidePage licenses={licenses} publicKeyHex={pubKey} />
              )}
            </>
          )}
        </div>
      </main>

      {/* Issue New License Modal (works from every page!) */}
      <IssueLicenseModal
        open={issueModalOpen}
        chainValid={chainValid}
        onClose={() => setIssueModalOpen(false)}
        onIssued={handleModalIssued}
        onToast={showToast}
      />

      {/* Instant 0ms Command Palette */}
      <CommandPalette
        open={cmdOpen}
        onClose={() => setCmdOpen(false)}
        licenses={licenses}
        onNavigate={setPage}
        onOpenIssueModal={() => setIssueModalOpen(true)}
        onInspectLicense={setInspectedLicense}
        onCopyPubKey={copyPublicKey}
        onTamperDemo={handleQuickTamper}
        onRestoreDemo={handleQuickRestore}
        chainValid={chainValid}
      />

      {/* Slide-Over Cryptographic Provenance Inspector */}
      <LicenseInspectorDrawer
        license={inspectedLicense}
        onClose={() => setInspectedLicense(null)}
        onRevoke={handleDrawerRevoke}
        chainValid={chainValid}
      />

      {/* Crisp Editorial Toast */}
      {toast && (
        <div
          className={`cg-toast-enter fixed bottom-5 right-5 z-50 max-w-sm px-4 py-2.5 rounded-full border text-xs font-medium shadow-lg ${
            toast.tone === "error"
              ? "bg-[#FFF1F2] border-[#FECDD3] text-[#BE123C]"
              : "bg-[#1C1917] border-[#292524] text-[#FAFAF9]"
          }`}
        >
          {toast.msg}
        </div>
      )}
    </div>
  );
};

export default App;

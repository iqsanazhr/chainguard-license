import React, { useState } from "react";
import { Play, ShieldCheck, ShieldX, Terminal } from "lucide-react";
import {
  activateLicense,
  randomNonceHex,
  sha256HexBrowser,
  verifyLicense,
} from "../api";
import type { AuditEventItem, LicenseItem, SignedVerificationResponse } from "../types";
import { StatusBadge } from "../components/StatusBadge";

interface AttackLabPageProps {
  licenses: LicenseItem[];
  auditEvents: AuditEventItem[];
  onRefresh: () => Promise<void>;
  onToast: (msg: string, tone?: "success" | "error") => void;
}

export const AttackLabPage: React.FC<AttackLabPageProps> = ({
  licenses,
  auditEvents,
  onRefresh,
  onToast,
}) => {
  const [licenseKey, setLicenseKey] = useState("CG-9F4A-2C8E-7B1D");
  const [deviceRaw, setDeviceRaw] = useState("DEMO-LAPTOP-DINA|Windows|AMD64|001122334455");
  const [running, setRunning] = useState(false);
  const [trace, setTrace] = useState<string>(
    `Siap menjalankan simulasi aktivasi atau skenario Red-Team Attack.\nPilih salah satu preset di sebelah kiri atau jalankan uji kustom.`
  );
  const [lastResult, setLastResult] = useState<SignedVerificationResponse | null>(null);

  async function executeRequest(
    mode: "verify" | "activate",
    key: string,
    rawDeviceOrHash: string,
    label: string,
    isPrehashed = false
  ) {
    setRunning(true);
    try {
      const devHash = isPrehashed
        ? rawDeviceOrHash
        : await sha256HexBrowser(rawDeviceOrHash);
      const nonce = randomNonceHex(8);

      const res =
        mode === "activate"
          ? await activateLicense({
              license_key: key,
              device_hash: devHash,
              device_label: label,
              client_nonce: nonce,
            })
          : await verifyLicense({
              license_key: key,
              device_hash: devHash,
              client_nonce: nonce,
            });

      setLastResult(res);
      const p = res.payload;
      const lines = [
        `[${mode === "activate" ? "ACTIVATE" : "VERIFY"}]  POST /api/${mode}`,
        `[CLIENT]  license_key  = ${key}`,
        `[CLIENT]  device_hash  = ${devHash.slice(0, 16)}…${devHash.slice(-8)} (${label})`,
        `[CLIENT]  client_nonce = ${nonce}`,
        ``,
        `[SERVER]  HTTP Status         = ${res.http_status}`,
        `[SERVER]  Code                = ${p.code}`,
        `[SERVER]  License State       = ${p.status}`,
        `[SERVER]  Message             = ${p.message}`,
        `[CRYPTO]  Nonce Echo Match    = ${p.client_nonce === nonce ? "PASS (Anti-Replay ✓)" : "FAIL"}`,
        `[CRYPTO]  Ed25519 Resp Sig    = ${res.response_signature.slice(0, 44)}…`,
        `[CRYPTO]  Authority PubKey    = ${res.public_key_hex.slice(0, 32)}…`,
        ``,
        `[VERDICT] ${
          p.valid
            ? "AUTHORIZED — Client app UNLOCKED safely."
            : "DENIED (FAIL-CLOSED) — Client app stays LOCKED."
        }`,
      ];
      setTrace(lines.join("\n"));
      await onRefresh();
    } catch (err) {
      onToast(err instanceof Error ? err.message : "Simulasi gagal", "error");
    } finally {
      setRunning(false);
    }
  }

  async function runPreset(preset: "valid" | "keygen" | "clone" | "revoked") {
    const activeDemo = licenses.find((l) => l.status === "ACTIVE" && l.device_hash);
    const revokedDemo = licenses.find((l) => l.status === "REVOKED");

    if (preset === "valid") {
      if (activeDemo && activeDemo.device_hash) {
        setLicenseKey(activeDemo.license_key);
        setDeviceRaw(activeDemo.device_hash);
        await executeRequest(
          "verify",
          activeDemo.license_key,
          activeDemo.device_hash,
          activeDemo.device_label ?? "Bound-Device",
          true
        );
      } else {
        onToast("Tidak ditemukan lisensi ACTIVE untuk preset valid.", "error");
      }
    } else if (preset === "keygen") {
      const fakeKey = "CG-FAKE-9999-0000";
      setLicenseKey(fakeKey);
      setDeviceRaw("ATTACKER-CRACK-PC|Windows|AMD64|deadbeef");
      await executeRequest(
        "activate",
        fakeKey,
        "ATTACKER-CRACK-PC|Windows|AMD64|deadbeef",
        "Attacker-Keygen-PC",
        false
      );
    } else if (preset === "clone") {
      const targetKey = activeDemo?.license_key ?? "CG-9F4A-2C8E-7B1D";
      setLicenseKey(targetKey);
      setDeviceRaw("UNAUTHORIZED-CLONE-LAPTOP-B|macOS|arm64|99887766");
      await executeRequest(
        "verify",
        targetKey,
        "UNAUTHORIZED-CLONE-LAPTOP-B|macOS|arm64|99887766",
        "Cloned-Laptop-B",
        false
      );
    } else if (preset === "revoked") {
      const targetKey = revokedDemo?.license_key ?? "CG-8A77-4F02-1D44";
      setLicenseKey(targetKey);
      const targetDev = revokedDemo?.device_hash ?? "LEAKED-PC-99|Linux|x86_64|aabbccddeeff";
      await executeRequest(
        "verify",
        targetKey,
        targetDev,
        "Revoked-Client-Node",
        Boolean(revokedDemo?.device_hash)
      );
    }
  }

  return (
    <div className="cg-panel-enter space-y-5">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Left: Presets + Manual Form */}
        <div className="lg:col-span-5 space-y-4">
          <div className="rounded-2xl border border-[#E7E5E4] bg-[#FCFCFB] p-5 space-y-2.5">
            <div className="text-sm font-medium text-[#1C1917]">Attack Playground Presets</div>
            <p className="text-xs text-[#78716C] pb-1">
              Jalankan 4 skenario uji serangan nyata langsung ke blockchain API:
            </p>

            {[
              {
                id: "valid" as const,
                title: "1. Legitimate Verification (Bound Device)",
                expect: "PASS",
                desc: "Kunci sah + Device Hash cocok + Nonce ditandatangani Ed25519.",
                good: true,
              },
              {
                id: "keygen" as const,
                title: "2. Fake Keygen Injection",
                expect: "BLOCK",
                desc: "Serial palsu CG-FAKE-9999-0000 ditolak O(1) tanpa mining.",
                good: false,
              },
              {
                id: "clone" as const,
                title: "3. License Sharing / Device Cloning",
                expect: "BLOCK",
                desc: "Kunci sah dicoba pada hardware fingerprint perangkat lain.",
                good: false,
              },
              {
                id: "revoked" as const,
                title: "4. Revoked License Re-Use",
                expect: "BLOCK",
                desc: "Kunci yang telah di-revoke di blockchain mencoba membuka aplikasi.",
                good: false,
              },
            ].map((item) => (
              <button
                key={item.id}
                disabled={running}
                onClick={() => runPreset(item.id)}
                className="cg-preset-btn cg-btn w-full text-left p-3 rounded-xl border border-[#E7E5E4] bg-white"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-medium text-[#1C1917]">{item.title}</span>
                  <span
                    className={`font-mono-code text-[10px] px-2 py-0.5 rounded-full ${
                      item.good
                        ? "bg-[#ECFDF5] text-[#047857]"
                        : "bg-[#FFF1F2] text-[#BE123C]"
                    }`}
                  >
                    {item.expect}
                  </span>
                </div>
                <div className="text-[11px] text-[#78716C] mt-1">{item.desc}</div>
              </button>
            ))}
          </div>

          {/* Custom Activation / Verification Input */}
          <div className="rounded-2xl border border-[#E7E5E4] bg-[#FCFCFB] p-5 space-y-3">
            <div className="text-xs font-semibold text-[#1C1917]">Custom Client Playground</div>
            <div>
              <label className="block text-[11px] text-[#57534E] mb-1">License Key</label>
              <input
                type="text"
                value={licenseKey}
                onChange={(e) => setLicenseKey(e.target.value)}
                className="w-full px-3 py-1.5 font-mono-code text-xs bg-white border border-[#E7E5E4] rounded-xl focus:outline-none focus:border-[#1C1917]"
              />
            </div>
            <div>
              <label className="block text-[11px] text-[#57534E] mb-1">
                Device Identifier (otomatis SHA-256)
              </label>
              <input
                type="text"
                value={deviceRaw}
                onChange={(e) => setDeviceRaw(e.target.value)}
                className="w-full px-3 py-1.5 font-mono-code text-xs bg-white border border-[#E7E5E4] rounded-xl focus:outline-none focus:border-[#1C1917]"
              />
            </div>
            <div className="flex gap-2 pt-1">
              <button
                disabled={running}
                onClick={() =>
                  executeRequest("activate", licenseKey, deviceRaw, "Web-Lab-Device", false)
                }
                className="cg-btn flex-1 py-2 px-3 rounded-full bg-[#1C1917] text-white text-xs font-medium inline-flex items-center justify-center gap-1.5"
              >
                <Play className="w-3 h-3" />
                <span>Activate</span>
              </button>
              <button
                disabled={running}
                onClick={() =>
                  executeRequest("verify", licenseKey, deviceRaw, "Web-Lab-Device", false)
                }
                className="cg-btn flex-1 py-2 px-3 rounded-full bg-white border border-[#E7E5E4] text-[#1C1917] text-xs font-medium"
              >
                Verify Live
              </button>
            </div>
          </div>
        </div>

        {/* Right: Cryptographic Verification Trace Console + Audit Feed */}
        <div className="lg:col-span-7 flex flex-col gap-4">
          <div className="rounded-2xl p-5 bg-[#1C1917] text-[#FAFAF9] border border-[#292524] flex-1 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between pb-3 mb-3 border-b border-white/10">
                <div className="flex items-center gap-2">
                  <Terminal className="w-4 h-4 text-[#A8A29E]" />
                  <span className="font-mono-code text-xs text-[#A8A29E]">
                    Cryptographic Verification Trace
                  </span>
                </div>
                {lastResult && (
                  <span
                    className={`inline-flex items-center gap-1 font-mono-code text-[11px] px-2.5 py-0.5 rounded-full border ${
                      lastResult.payload.valid
                        ? "bg-emerald-500/15 text-emerald-400 border-emerald-500/30"
                        : "bg-rose-500/15 text-rose-400 border-rose-500/30"
                    }`}
                  >
                    {lastResult.payload.valid ? (
                      <ShieldCheck className="w-3 h-3" />
                    ) : (
                      <ShieldX className="w-3 h-3" />
                    )}
                    <span>
                      {lastResult.http_status} • {lastResult.payload.code}
                    </span>
                  </span>
                )}
              </div>
              <pre className="font-mono-code text-[11px] leading-6 text-[#E7E5E4] whitespace-pre-wrap break-all">
                {trace}
              </pre>
            </div>

            <div className="mt-4 pt-3 border-t border-white/10 flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono-code text-[#A8A29E]">
              <span>Response Signature: Ed25519 (Anti-Spoofing)</span>
              <span>Fail-Closed Policy: ENABLED</span>
            </div>
          </div>

          <div className="rounded-2xl border border-[#E7E5E4] bg-white overflow-hidden">
            <div className="px-5 py-3 border-b border-[#F0EFEC] text-xs font-medium text-[#1C1917]">
              Security Audit Feed (Live Server Events)
            </div>
            <div className="max-h-[210px] overflow-y-auto divide-y divide-[#F5F5F4] text-xs">
              {auditEvents.slice(0, 12).map((evt) => (
                <div key={evt.id} className="px-5 py-2.5 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <StatusBadge status={evt.outcome} />
                      <span className="font-mono-code font-medium text-[#1C1917]">
                        {evt.license_key}
                      </span>
                    </div>
                    <div className="text-[11px] text-[#78716C] truncate mt-0.5">{evt.detail}</div>
                  </div>
                  <span className="font-mono-code text-[10px] text-[#78716C] shrink-0">
                    {evt.timestamp.slice(11, 19)}Z
                  </span>
                </div>
              ))}
              {auditEvents.length === 0 && (
                <div className="py-6 text-center text-xs text-[#78716C]">
                  Belum ada log audit. Jalankan simulasi di atas untuk mencatat peristiwa keamanan.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

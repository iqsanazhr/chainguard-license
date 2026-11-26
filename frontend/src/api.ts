import type {
  AuditEventItem,
  ChainResponse,
  IssueResponse,
  LicensesResponse,
  SignedVerificationResponse,
  StatsResponse,
} from "./types";

async function parseJson<T>(res: Response): Promise<T> {
  const data = await res.json();
  if (!res.ok) {
    const message =
      (data && typeof data.detail === "string" && data.detail) ||
      `Request failed (${res.status})`;
    throw new Error(message);
  }
  return data as T;
}

export async function fetchStats(): Promise<StatsResponse> {
  const res = await fetch("/api/stats");
  return parseJson<StatsResponse>(res);
}

export async function fetchLicenses(): Promise<LicensesResponse> {
  const res = await fetch("/api/licenses");
  return parseJson<LicensesResponse>(res);
}

export async function fetchChain(): Promise<ChainResponse> {
  const res = await fetch("/api/chain");
  return parseJson<ChainResponse>(res);
}

export async function fetchAuditEvents(): Promise<{ count: number; events: AuditEventItem[] }> {
  const res = await fetch("/api/audit-events");
  return parseJson(res);
}

export async function issueLicense(body: {
  holder_name: string;
  holder_email: string;
  product: string;
}): Promise<IssueResponse> {
  const res = await fetch("/api/licenses/issue", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return parseJson<IssueResponse>(res);
}

export async function revokeLicense(body: {
  license_key: string;
  reason: string;
}): Promise<{ success: boolean; block_index: number; mining_ms: number }> {
  const res = await fetch("/api/licenses/revoke", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return parseJson(res);
}

export async function activateLicense(body: {
  license_key: string;
  device_hash: string;
  device_label?: string;
  client_nonce: string;
}): Promise<SignedVerificationResponse> {
  const res = await fetch("/api/activate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  return {
    http_status: res.status,
    ...data,
  };
}

export async function verifyLicense(body: {
  license_key: string;
  device_hash: string;
  client_nonce: string;
}): Promise<SignedVerificationResponse> {
  const res = await fetch("/api/verify", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  return {
    http_status: res.status,
    ...data,
  };
}

export async function tamperBlock(blockIndex?: number): Promise<{
  tampered_block: number;
  chain_valid: boolean;
}> {
  const res = await fetch("/api/attack/tamper", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      block_index: blockIndex ?? null,
      tampered_reason: "ATTACKER_DIRECT_DISK_EDIT_SIMULATION",
    }),
  });
  return parseJson(res);
}

export async function restoreCleanLedger(): Promise<{
  restored: boolean;
  chain_valid: boolean;
  block_count: number;
}> {
  const res = await fetch("/api/attack/restore", {
    method: "POST",
  });
  return parseJson(res);
}

export async function sha256HexBrowser(input: string): Promise<string> {
  const data = new TextEncoder().encode(input);
  const hashBuffer = await crypto.subtle.digest("SHA-256", data);
  return Array.from(new Uint8Array(hashBuffer))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

export function randomNonceHex(bytes = 8): string {
  const arr = new Uint8Array(bytes);
  crypto.getRandomValues(arr);
  return Array.from(arr)
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

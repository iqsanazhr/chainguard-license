export type LicenseStatus = "ISSUED" | "ACTIVE" | "REVOKED";

export interface ValidationErrorItem {
  block_index: number;
  reasons: string[];
}

export interface BlockRecord {
  index: number;
  timestamp: string;
  tx_type: "GENESIS" | "LICENSE_ISSUED" | "LICENSE_ACTIVATED" | "LICENSE_REVOKED";
  payload: Record<string, unknown>;
  signature: string;
  prev_hash: string;
  nonce: number;
  hash: string;
  is_valid?: boolean;
  validation_errors?: string[];
}

export interface LicenseHistoryEntry {
  block_index: number;
  tx_type: string;
  timestamp: string;
  block_hash: string;
}

export interface LicenseItem {
  license_key: string;
  product: string;
  holder_name: string;
  holder_email: string;
  status: LicenseStatus;
  device_hash: string | null;
  device_label: string | null;
  issued_at: string;
  activated_at: string | null;
  revoked_at: string | null;
  revoke_reason: string | null;
  issued_block: number;
  activated_block: number | null;
  revoked_block: number | null;
  latest_signature: string;
  history: LicenseHistoryEntry[];
}

export interface StatsResponse {
  chain_valid: boolean;
  block_count: number;
  total_licenses: number;
  active_licenses: number;
  issued_licenses: number;
  revoked_licenses: number;
  blocked_attempts: number;
  public_key_hex: string;
  recent_blocks: BlockRecord[];
  errors: ValidationErrorItem[];
}

export interface LicensesResponse {
  chain_valid: boolean;
  count: number;
  licenses: LicenseItem[];
  errors: ValidationErrorItem[];
}

export interface ChainResponse {
  chain_valid: boolean;
  difficulty: number;
  block_count: number;
  broken_blocks: number[];
  errors: ValidationErrorItem[];
  public_key_hex: string;
  blocks: BlockRecord[];
}

export interface IssueResponse {
  success: boolean;
  license_key: string;
  block_index: number;
  block_hash: string;
  signature: string;
  mining_ms: number;
  block: BlockRecord;
}

export interface SignedVerificationResponse {
  http_status: number;
  payload: {
    valid: boolean;
    code: string;
    message: string;
    status: string;
    license_key?: string;
    product?: string;
    holder_name?: string;
    device_hash?: string;
    block_index?: number;
    mining_ms?: number;
    client_nonce?: string;
    server_time: string;
    expected_device_prefix?: string;
    revoked_block?: number;
    errors?: ValidationErrorItem[];
  };
  response_signature: string;
  public_key_hex: string;
}

export interface AuditEventItem {
  id: string;
  timestamp: string;
  event_type: string;
  outcome: string;
  license_key: string;
  device_hash: string | null;
  detail: string;
}

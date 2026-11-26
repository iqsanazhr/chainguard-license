import React from "react";

interface StatusBadgeProps {
  status: string;
}

const STYLES: Record<string, string> = {
  ACTIVE: "bg-[#ECFDF5] text-[#047857] border-[#A7F3D0]",
  LICENSE_ACTIVATED: "bg-[#ECFDF5] text-[#047857] border-[#A7F3D0]",
  VALID: "bg-[#ECFDF5] text-[#047857] border-[#A7F3D0]",
  SUCCESS: "bg-[#ECFDF5] text-[#047857] border-[#A7F3D0]",

  ISSUED: "bg-[#FFFBEB] text-[#B45309] border-[#FDE68A]",
  LICENSE_ISSUED: "bg-[#FFFBEB] text-[#B45309] border-[#FDE68A]",

  REVOKED: "bg-[#FFF1F2] text-[#BE123C] border-[#FECDD3]",
  LICENSE_REVOKED: "bg-[#FFF1F2] text-[#BE123C] border-[#FECDD3]",
  BLOCKED: "bg-[#FFF1F2] text-[#BE123C] border-[#FECDD3]",
  TAMPERED: "bg-[#FFF1F2] text-[#BE123C] border-[#FECDD3]",
  DETECTED: "bg-[#FFF1F2] text-[#BE123C] border-[#FECDD3]",

  GENESIS: "bg-[#F5F5F4] text-[#57534E] border-[#E7E5E4]",
};

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const normalized = status.toUpperCase();
  const label = normalized.replace("LICENSE_", "");
  const cls = STYLES[normalized] ?? "bg-[#F5F5F4] text-[#57534E] border-[#E7E5E4]";

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-mono-code font-medium border ${cls}`}
    >
      {label}
    </span>
  );
};

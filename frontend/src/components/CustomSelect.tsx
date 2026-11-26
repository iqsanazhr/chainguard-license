import React, { useEffect, useRef, useState } from "react";
import { Check, ChevronDown } from "lucide-react";

export interface SelectOption {
  value: string;
  label: string;
  description?: string;
}

interface CustomSelectProps {
  value: string;
  onChange: (value: string) => void;
  options: SelectOption[];
  surface?: "white" | "tonal";
}

export const CustomSelect: React.FC<CustomSelectProps> = ({
  value,
  onChange,
  options,
  surface = "white",
}) => {
  const [open, setOpen] = useState(false);
  const [focusedIdx, setFocusedIdx] = useState<number>(() =>
    Math.max(
      0,
      options.findIndex((o) => o.value === value)
    )
  );
  const containerRef = useRef<HTMLDivElement | null>(null);

  const selected = options.find((o) => o.value === value) ?? options[0];

  useEffect(() => {
    if (!open) return;
    function handleOutside(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleOutside);
    return () => document.removeEventListener("mousedown", handleOutside);
  }, [open]);

  function handleKeyDown(e: React.KeyboardEvent) {
    if (e.key === "Escape") {
      setOpen(false);
      return;
    }
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      if (!open) {
        setOpen(true);
      } else if (options[focusedIdx]) {
        onChange(options[focusedIdx].value);
        setOpen(false);
      }
      return;
    }
    if (e.key === "ArrowDown") {
      e.preventDefault();
      if (!open) setOpen(true);
      setFocusedIdx((prev) => (prev + 1) % options.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      if (!open) setOpen(true);
      setFocusedIdx((prev) => (prev - 1 + options.length) % options.length);
    }
  }

  return (
    <div ref={containerRef} className="relative">
      <button
        type="button"
        role="combobox"
        aria-expanded={open}
        onClick={() => setOpen((prev) => !prev)}
        onKeyDown={handleKeyDown}
        className={`cg-btn w-full px-3.5 py-2 text-xs rounded-xl border flex items-center justify-between gap-2 text-left focus:outline-none ${
          open
            ? "bg-white border-[#1C1917] text-[#1C1917]"
            : surface === "tonal"
            ? "bg-[#FAFAF9] border-[#E7E5E4] text-[#1C1917] hover:border-[#D6D3D1]"
            : "bg-white border-[#E7E5E4] text-[#1C1917] hover:border-[#D6D3D1]"
        }`}
      >
        <span className="truncate font-medium">{selected?.label}</span>
        <ChevronDown
          className={`w-3.5 h-3.5 text-[#78716C] shrink-0 cg-chevron ${
            open ? "rotate-180 text-[#1C1917]" : ""
          }`}
        />
      </button>

      {open && (
        <div
          role="listbox"
          className="cg-popover-enter absolute left-0 right-0 mt-1.5 z-40 bg-white rounded-xl border border-[#E7E5E4] shadow-xl p-1.5 space-y-0.5"
        >
          {options.map((opt, idx) => {
            const isSelected = opt.value === value;
            const isFocused = idx === focusedIdx;
            return (
              <button
                key={opt.value}
                type="button"
                role="option"
                aria-selected={isSelected}
                onMouseEnter={() => setFocusedIdx(idx)}
                onClick={() => {
                  onChange(opt.value);
                  setOpen(false);
                }}
                className={`w-full px-3 py-2 rounded-lg text-left flex items-center justify-between gap-2 ${
                  isSelected
                    ? "bg-[#F5F5F4] text-[#1C1917]"
                    : isFocused
                    ? "bg-[#FAFAF9] text-[#1C1917]"
                    : "text-[#57534E]"
                }`}
              >
                <div className="min-w-0">
                  <div className="text-xs font-medium text-[#1C1917] truncate">
                    {opt.label}
                  </div>
                  {opt.description && (
                    <div className="text-[11px] text-[#78716C] truncate mt-0.5">
                      {opt.description}
                    </div>
                  )}
                </div>
                {isSelected && <Check className="w-3.5 h-3.5 text-[#1C1917] shrink-0" />}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
};

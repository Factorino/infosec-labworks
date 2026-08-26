import { Check, Copy } from "lucide-react";
import { useState } from "react";

interface Props {
  value: string;
  className?: string;
  label?: string;
}

export function CopyButton({ value, className = "", label }: Props) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(value);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      /* clipboard blocked */
    }
  };
  return (
    <button
      type="button"
      onClick={copy}
      className={`btn-ghost btn-sm ${className}`}
      title="Скопировать"
    >
      {copied ? (
        <Check className="w-3.5 h-3.5 text-emerald-500" />
      ) : (
        <Copy className="w-3.5 h-3.5" />
      )}
      {label}
    </button>
  );
}

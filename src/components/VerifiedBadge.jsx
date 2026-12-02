import React from 'react';
import { ShieldCheck, ExternalLink } from 'lucide-react';

export default function VerifiedBadge({ source, note, compact = false }) {
  if (!source) return null;

  if (compact) {
    return (
      <span
        className="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300"
        title={`Dữ liệu xác thực từ ${source.source_name}`}
      >
        <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
        <span>{source.source_name}</span>
      </span>
    );
  }

  return (
    <div className="space-y-2 rounded-xl border border-emerald-500/25 bg-emerald-500/5 px-4 py-3 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-emerald-300">
          <ShieldCheck className="h-4 w-4 shrink-0" />
          <span>
            Dữ liệu xác thực 100% từ <strong>{source.source_name}</strong>
          </span>
        </div>
        {source.source_url && (
          <a
            href={source.source_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 font-semibold text-[#F3D97E] underline-offset-2 hover:underline"
          >
            <span>Kiểm chứng nguồn gốc</span>
            <ExternalLink className="h-3.5 w-3.5" />
          </a>
        )}
      </div>
      {note && <p className="text-[11px] leading-relaxed text-gray-400">{note}</p>}
    </div>
  );
}

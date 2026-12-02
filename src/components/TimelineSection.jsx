import React, { useState } from 'react';
import { Clock, CheckCircle2 } from 'lucide-react';
import { HISTORICAL_TIMELINE } from '../data/history';

const ERA_FILTERS = [
  { id: 'all', label: 'Toàn bộ (1956–2021)' },
  { id: 'early', label: 'Khởi nguồn & Giải A1 (1956–1995)' },
  { id: 'rebuild', label: 'Hạng Nhất & Thăng hạng (2007–2013)' },
  { id: 'vleague', label: 'Kỷ nguyên V.League 1 (2014–2021)' },
];

function matchEra(item, filter) {
  if (filter === 'all') return true;
  const startYr = parseInt(item.year.slice(0, 4), 10);
  if (filter === 'early') return startYr <= 1995;
  if (filter === 'rebuild') return startYr >= 2007 && startYr <= 2013;
  if (filter === 'vleague') return startYr >= 2014;
  return true;
}

export default function TimelineSection() {
  const [eraFilter, setEraFilter] = useState('all');
  const items = HISTORICAL_TIMELINE.filter((item) => matchEra(item, eraFilter));

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="rounded-3xl border border-white/10 bg-gradient-to-r from-[#003399]/30 via-[#16181D] to-[#121212] p-6 sm:p-8">
        <div className="inline-flex items-center gap-2 rounded-full border border-[#D4AF37]/40 bg-[#D4AF37]/10 px-3 py-1 text-xs font-semibold text-[#F3D97E]">
          <Clock className="h-3.5 w-3.5" />
          <span>Biên niên sử 65 năm bóng đá vùng Mỏ</span>
        </div>
        <h2 className="mt-3 font-display text-3xl font-extrabold tracking-wide text-white uppercase sm:text-4xl">
          Dòng Thời Gian Lịch Sử (1956 – 2021)
        </h2>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-gray-300">
          Từ những bước chạy đầu tiên của Đội bóng đá Thanh niên Hồng Quảng năm 1956 đến ánh đèn rực
          sáng trên Chảo lửa Cẩm Phả tại V.League 1 và dấu ấn khép lại năm 2021.
        </p>

        {/* Era Filters */}
        <div className="mt-5 flex flex-wrap gap-2">
          {ERA_FILTERS.map((f) => (
            <button
              key={f.id}
              type="button"
              onClick={() => setEraFilter(f.id)}
              className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                eraFilter === f.id
                  ? 'bg-[#003399] text-white ring-1 ring-[#D4AF37]/60'
                  : 'border border-white/10 bg-[#121212]/70 text-gray-300 hover:border-[#D4AF37]/40 hover:text-[#F3D97E]'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </div>

      {/* Vertical Timeline */}
      <div className="relative pl-6 sm:pl-10">
        {/* Spine */}
        <div
          className="absolute top-2 bottom-2 left-2.5 w-0.5 bg-gradient-to-b from-[#D4AF37] via-[#003399] to-[#D4AF37]/40 sm:left-4"
          aria-hidden="true"
        />

        <div className="space-y-6">
          {items.map((item) => (
            <article key={item.year} className="relative">
              {/* Node */}
              <div
                className="absolute top-6 -left-[1.45rem] flex h-4 w-4 items-center justify-center rounded-full border-2 border-[#D4AF37] bg-[#121212] shadow-[0_0_12px_rgba(212,175,55,0.8)] sm:-left-[2.05rem]"
                aria-hidden="true"
              >
                <div className="h-1.5 w-1.5 rounded-full bg-[#F3D97E]" />
              </div>

              <div className="miner-card rounded-2xl p-5 sm:p-6">
                <div className="flex flex-wrap items-center gap-2.5">
                  <span className="rounded-lg bg-[#003399] px-3 py-1 font-mono-num text-sm font-extrabold text-[#F3D97E] ring-1 ring-[#D4AF37]/40">
                    {item.year}
                  </span>
                  <span className="rounded-full border border-white/10 bg-white/5 px-3 py-0.5 text-xs font-semibold tracking-wider text-gray-300 uppercase">
                    {item.era}
                  </span>
                </div>

                <h3 className="mt-3 font-display text-xl font-bold text-white uppercase sm:text-2xl">
                  {item.title}
                </h3>

                <p className="mt-2 text-sm leading-relaxed text-gray-300">{item.summary}</p>

                {item.highlights && item.highlights.length > 0 && (
                  <ul className="mt-4 space-y-2 border-t border-white/10 pt-3.5">
                    {item.highlights.map((hl, i) => (
                      <li key={i} className="flex items-start gap-2 text-xs text-gray-300 sm:text-sm">
                        <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#D4AF37]" />
                        <span>{hl}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </article>
          ))}
        </div>
      </div>
    </div>
  );
}

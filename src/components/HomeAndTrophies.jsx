import React from 'react';
import {
  Trophy,
  ArrowRight,
  Database,
  Clock,
  ShieldCheck,
  Flame,
  Calendar,
  ChevronRight,
} from 'lucide-react';
import ClubCrest from './ClubCrest';
import { CLUB_INFO, TROPHIES, SEASON_STANDINGS } from '../data/history';
import {
  ALL_COMPETITION_MATCHES,
  COMPETITIONS_CATALOG,
  SEASONS_BY_YEAR,
  SEASON_YEARS,
  computeRecord,
} from '../data/seasons';

const ICONIC_MATCH_SPECS = [
  { date: '2016-09-29', tag: 'Vô địch Cúp QG 2016' },
  { date: '2016-12-29', tag: 'Vô địch Siêu Cúp 2016' },
  { date: '2017-11-25', tag: 'Kinh điển Vòng 26 (2017)' },
  { date: '2019-10-23', tag: 'Khép lại mùa HCĐ (2019)' },
  { date: '2020-03-11', tag: 'Thắng đậm AFC Cup 2020' },
  { date: '2013-07-06', tag: 'Thăng hạng V.League 1 (2013)' },
];

export default function HomeAndTrophies({
  onNavigate,
  onJumpToSeason,
  onJumpToCompetition,
  onSelectMatch,
}) {
  const allTime = computeRecord(ALL_COMPETITION_MATCHES);

  const iconicMatches = ICONIC_MATCH_SPECS.map((spec) => {
    const found = ALL_COMPETITION_MATCHES.find((m) => m.date === spec.date);
    return found ? { ...found, _tag: spec.tag } : null;
  }).filter(Boolean);

  return (
    <div className="space-y-16">
      {/* HERO SECTION */}
      <section className="relative overflow-hidden rounded-3xl border border-[#D4AF37]/25 bg-gradient-to-br from-[#003399]/35 via-[#14171F] to-[#121212] p-6 shadow-2xl sm:p-10 lg:p-14">
        <div className="coal-grid-bg pointer-events-none absolute inset-0 opacity-60" />
        <div className="pointer-events-none absolute -top-24 -right-24 h-80 w-80 rounded-full bg-[#003399]/30 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 -left-16 h-64 w-64 rounded-full bg-[#D4AF37]/15 blur-3xl" />

        <div className="relative z-10 grid items-center gap-10 lg:grid-cols-[1.25fr_auto]">
          <div className="space-y-6">
            <div className="inline-flex items-center gap-2 rounded-full border border-[#D4AF37]/40 bg-[#D4AF37]/10 px-3.5 py-1.5 text-xs font-semibold tracking-wider text-[#F3D97E] uppercase">
              <ShieldCheck className="h-4 w-4 text-[#D4AF37]" />
              <span>Bảo tàng số &amp; Dữ liệu V.League 1 xác thực 100%</span>
            </div>

            <div className="space-y-3">
              <h1 className="font-display text-4xl font-extrabold tracking-tight text-white uppercase sm:text-5xl lg:text-6xl">
                CLB Bóng Đá{' '}
                <span className="gold-gradient-text block sm:inline">Than Quảng Ninh</span>
              </h1>
              <p className="font-mono-num text-sm font-semibold tracking-[0.25em] text-[#93C5FD] uppercase sm:text-base">
                1956 — 2021 • 65 NĂM TỰ HÀO ĐẤT MỎ
              </p>
            </div>

            <p className="max-w-2xl text-sm leading-relaxed text-gray-300 sm:text-base">
              Lưu giữ trọn vẹn ký ức của <strong className="text-white">Đội bóng đất Mỏ</strong> — từ
              Đội bóng đá Thanh niên Hồng Quảng (1956), cú đúp lịch sử Cúp Quốc gia &amp; Siêu Cúp
              2016, tấm Huy chương Đồng V.League 2019 cho đến toàn bộ{' '}
              <strong className="text-[#F3D97E]">{allTime.played} trận đấu trên 6 đấu trường (2008–2021)</strong>{' '}
              gồm V.League 1, V.League 2, Cúp QG, Siêu Cúp QG, AFC Cup và Giao hữu CLB.
            </p>

            <blockquote className="border-l-2 border-[#D4AF37] pl-4 text-sm italic text-gray-300">
              “{CLUB_INFO.motto}”
            </blockquote>

            <div className="flex flex-wrap gap-3 pt-1">
              <button
                type="button"
                onClick={() => onNavigate('matches')}
                className="inline-flex items-center gap-2 rounded-xl bg-[#003399] px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-[#003399]/40 ring-1 ring-[#D4AF37]/50 transition hover:bg-[#0040BF]"
              >
                <Database className="h-4 w-4 text-[#F3D97E]" />
                <span>Khám phá {allTime.played} trận mọi đấu trường</span>
                <ArrowRight className="h-4 w-4" />
              </button>
              <button
                type="button"
                onClick={() => onNavigate('timeline')}
                className="inline-flex items-center gap-2 rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-gray-200 transition hover:border-[#D4AF37]/50 hover:text-[#F3D97E]"
              >
                <Clock className="h-4 w-4" />
                <span>Dòng thời gian 1956–2021</span>
              </button>
            </div>
          </div>

          <div className="flex flex-col items-center justify-center">
            <div className="relative flex h-48 w-48 items-center justify-center rounded-full border border-[#D4AF37]/30 bg-[#121212]/80 shadow-[0_0_60px_rgba(0,51,153,0.45)] sm:h-56 sm:w-56">
              <ClubCrest className="h-36 w-32 sm:h-44 sm:w-40" />
            </div>
            <div className="mt-4 text-center">
              <p className="font-display text-sm font-bold tracking-widest text-[#F3D97E] uppercase">
                Chảo Lửa Cẩm Phả
              </p>
              <p className="text-xs text-gray-400">Quảng Ninh, Việt Nam</p>
            </div>
          </div>
        </div>
      </section>

      {/* REAL DATA STATS STRIP (ALL COMPETITIONS 2008-2021) */}
      <section aria-label="Thống kê tổng hợp mọi đấu trường">
        <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
          <div>
            <p className="text-xs font-semibold tracking-widest text-[#D4AF37] uppercase">
              Tổng hợp dữ liệu thật 2008 – 2021
            </p>
            <h2 className="font-display text-2xl font-extrabold tracking-wide text-white uppercase sm:text-3xl">
              Toàn Cảnh 6 Đấu Trường (V.League 1, V.League 2, Cúp QG, Siêu Cúp, AFC Cup)
            </h2>
          </div>
          <span className="text-xs text-gray-400">
            Tính toán trực tiếp từ 363 trận xác thực trên Flashscore.vn
          </span>
        </div>

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
          {[
            { label: 'Tổng số trận', value: allTime.played, sub: '2008 – 2021', accent: 'text-white' },
            { label: 'Chiến thắng', value: allTime.wins, sub: `Tỷ lệ ${allTime.winRate}%`, accent: 'text-emerald-400' },
            { label: 'Trận Hòa', value: allTime.draws, sub: 'Chia điểm', accent: 'text-[#F3D97E]' },
            { label: 'Thất bại', value: allTime.losses, sub: 'Tổng trận thua', accent: 'text-rose-400' },
            { label: 'Bàn thắng', value: allTime.goalsFor, sub: `Thủng lưới ${allTime.goalsAgainst}`, accent: 'text-blue-300' },
            { label: 'Sự kiện xác thực', value: allTime.totalEvents, sub: 'Bàn thắng & Thẻ đỏ', accent: 'text-[#D4AF37]' },
          ].map((stat) => (
            <div key={stat.label} className="miner-card rounded-2xl p-4">
              <p className="text-[11px] font-medium tracking-wider text-gray-400 uppercase">
                {stat.label}
              </p>
              <p className={`mt-1.5 font-mono-num text-3xl font-extrabold ${stat.accent}`}>
                {stat.value}
              </p>
              <p className="mt-1 text-[11px] text-gray-500">{stat.sub}</p>
            </div>
          ))}
        </div>

        {/* Competition Breakdown Cards (Clickable -> Jump into Match Archive) */}
        <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {COMPETITIONS_CATALOG.map((comp) => {
            const rec = computeRecord(comp.matches);
            return (
              <button
                key={comp.id}
                type="button"
                onClick={() => onJumpToCompetition && onJumpToCompetition(comp.id)}
                className="miner-card group flex flex-col justify-between rounded-2xl p-4 text-left"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="font-mono-num text-[11px] font-bold text-[#D4AF37]">
                      {comp.years}
                    </span>
                    <h3 className="font-display text-xl font-extrabold text-white uppercase group-hover:text-[#F3D97E]">
                      {comp.id}
                    </h3>
                  </div>
                  <div className="flex items-center gap-1 rounded-lg border border-white/10 bg-[#121212] px-2.5 py-1 font-mono-num text-xs font-extrabold text-white">
                    <span>{rec.played}</span>
                    <span className="font-normal text-gray-400">trận</span>
                  </div>
                </div>
                <p className="mt-1.5 text-xs text-gray-400">{comp.description}</p>
                <div className="mt-3 flex items-center justify-between border-t border-white/10 pt-2.5 font-mono-num text-xs">
                  <span>
                    <span className="font-bold text-emerald-400">{rec.wins}T</span>
                    <span className="text-gray-600"> / </span>
                    <span className="font-bold text-[#F3D97E]">{rec.draws}H</span>
                    <span className="text-gray-600"> / </span>
                    <span className="font-bold text-rose-400">{rec.losses}B</span>
                    <span className="ml-2 text-gray-400">
                      ({rec.goalsFor}:{rec.goalsAgainst})
                    </span>
                  </span>
                  <ChevronRight className="h-4 w-4 text-gray-500 transition group-hover:translate-x-0.5 group-hover:text-[#F3D97E]" />
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* TROPHY ROOM (PHÒNG TRUYỀN THỐNG) */}
      <section aria-label="Phòng Truyền Thống">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-2">
          <div>
            <p className="text-xs font-semibold tracking-widest text-[#D4AF37] uppercase">
              Tủ Kính Danh Hiệu
            </p>
            <h2 className="font-display text-2xl font-extrabold tracking-wide text-white uppercase sm:text-3xl">
              Phòng Truyền Thống Vùng Mỏ
            </h2>
          </div>
          <p className="text-xs text-gray-400">
            Những danh hiệu và cột mốc vàng son khắc ghi vào lịch sử bóng đá Việt Nam
          </p>
        </div>

        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {TROPHIES.map((t) => {
            const tierStyles =
              t.tier === 'gold'
                ? 'border-[#D4AF37]/40 bg-gradient-to-b from-[#D4AF37]/15 via-[#181A20] to-[#131419]'
                : t.tier === 'bronze'
                ? 'border-amber-600/40 bg-gradient-to-b from-amber-700/15 via-[#181A20] to-[#131419]'
                : t.tier === 'silver'
                ? 'border-slate-400/30 bg-gradient-to-b from-slate-400/10 via-[#181A20] to-[#131419]'
                : 'border-[#003399]/50 bg-gradient-to-b from-[#003399]/20 via-[#181A20] to-[#131419]';

            const iconColor =
              t.tier === 'gold'
                ? 'text-[#F3D97E]'
                : t.tier === 'bronze'
                ? 'text-amber-400'
                : t.tier === 'silver'
                ? 'text-slate-300'
                : 'text-blue-400';

            return (
              <article
                key={t.id}
                className={`group relative overflow-hidden rounded-2xl border p-6 transition hover:-translate-y-0.5 hover:shadow-xl ${tierStyles}`}
              >
                <div className="mb-4 flex items-center justify-between">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-white/10 bg-[#121212]/80">
                    <Trophy className={`h-6 w-6 ${iconColor}`} />
                  </div>
                  <span className="rounded-full border border-white/10 bg-[#121212]/70 px-3 py-1 font-mono-num text-xs font-bold text-[#F3D97E]">
                    {t.year}
                  </span>
                </div>
                <span className="text-[11px] font-semibold tracking-wider text-gray-400 uppercase">
                  {t.badge}
                </span>
                <h3 className="mt-1 font-display text-xl font-bold text-white uppercase">
                  {t.title}
                </h3>
                <p className="mt-2.5 text-sm leading-relaxed text-gray-300">{t.detail}</p>
              </article>
            );
          })}
        </div>
      </section>

      {/* SEASON-BY-SEASON OVERVIEW */}
      <section aria-label="Thành tích từng mùa V.League 1">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-2">
          <div>
            <p className="text-xs font-semibold tracking-widest text-[#D4AF37] uppercase">
              Hành trình V.League 1
            </p>
            <h2 className="font-display text-2xl font-extrabold tracking-wide text-white uppercase sm:text-3xl">
              Biểu Đồ Thành Tích 2014 – 2021
            </h2>
          </div>
          <span className="text-xs text-gray-400">
            Nhấn vào từng mùa giải để mở toàn bộ trận đấu tương ứng
          </span>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {SEASON_YEARS.map((yr) => {
            const rec = computeRecord(SEASONS_BY_YEAR[yr]);
            const meta = SEASON_STANDINGS[yr];
            const wPct = rec.played ? (rec.wins / rec.played) * 100 : 0;
            const dPct = rec.played ? (rec.draws / rec.played) * 100 : 0;
            const lPct = rec.played ? (rec.losses / rec.played) * 100 : 0;

            return (
              <button
                key={yr}
                type="button"
                onClick={() => onJumpToSeason(yr)}
                className="miner-card group flex flex-col justify-between rounded-2xl p-4 text-left"
              >
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-display text-2xl font-extrabold text-[#F3D97E]">
                      {yr}
                    </span>
                    <ChevronRight className="h-4 w-4 text-gray-500 transition group-hover:translate-x-0.5 group-hover:text-[#F3D97E]" />
                  </div>
                  <p className="mt-1 text-xs font-semibold text-blue-300">{meta?.rank}</p>
                  <p className="mt-0.5 text-[11px] text-gray-400">HLV: {meta?.coach}</p>
                </div>

                <div className="mt-4 space-y-2">
                  <div className="flex items-center justify-between font-mono-num text-xs">
                    <span className="text-gray-400">{rec.played} trận</span>
                    <span>
                      <span className="text-emerald-400">{rec.wins}T</span>
                      <span className="text-gray-600"> / </span>
                      <span className="text-[#F3D97E]">{rec.draws}H</span>
                      <span className="text-gray-600"> / </span>
                      <span className="text-rose-400">{rec.losses}B</span>
                    </span>
                  </div>
                  <div className="flex h-2 overflow-hidden rounded-full bg-white/10">
                    <div style={{ width: `${wPct}%` }} className="bg-emerald-500" />
                    <div style={{ width: `${dPct}%` }} className="bg-[#D4AF37]" />
                    <div style={{ width: `${lPct}%` }} className="bg-rose-500/80" />
                  </div>
                  <div className="flex items-center justify-between text-[11px] text-gray-400">
                    <span>
                      Hiệu số:{' '}
                      <strong className="font-mono-num text-gray-200">
                        {rec.goalsFor}:{rec.goalsAgainst}
                      </strong>
                    </span>
                    <span className="font-mono-num text-gray-300">{rec.totalEvents} sự kiện</span>
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* ICONIC MATCHES QUICK LAUNCH */}
      {iconicMatches.length > 0 && (
        <section aria-label="Những trận cầu biểu tượng">
          <div className="mb-5 flex items-center gap-2">
            <Flame className="h-5 w-5 text-[#D4AF37]" />
            <h2 className="font-display text-2xl font-extrabold tracking-wide text-white uppercase">
              Những Trận Cầu Kinh Điển Tại Chảo Lửa Cẩm Phả
            </h2>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            {iconicMatches.map((m) => (
              <button
                key={m.id}
                type="button"
                onClick={() => onSelectMatch(m)}
                className="miner-card group flex items-center justify-between gap-4 rounded-2xl p-4 text-left"
              >
                <div className="min-w-0 space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded bg-[#D4AF37]/15 px-2 py-0.5 text-[10px] font-bold text-[#F3D97E] uppercase">
                      {m._tag}
                    </span>
                    <span className="inline-flex items-center gap-1 font-mono-num text-[11px] text-gray-400">
                      <Calendar className="h-3 w-3" />
                      {m.date_display}
                    </span>
                  </div>
                  <p className="truncate font-display text-lg font-bold text-white uppercase">
                    Than Quảng Ninh vs {m.opponent}
                  </p>
                  <p className="text-xs text-gray-400">
                    {m.round} • {m.events.length} sự kiện (Xem Match Center)
                  </p>
                </div>

                <div className="shrink-0 rounded-xl border border-[#D4AF37]/40 bg-[#121212] px-3.5 py-2 font-mono-num text-xl font-extrabold text-[#F3D97E]">
                  {m.score_tqn}–{m.score_opp}
                </div>
              </button>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

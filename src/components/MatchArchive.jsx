import React, { useMemo } from 'react';
import {
  Search,
  Filter,
  RotateCcw,
  Home,
  Plane,
  Calendar,
  ChevronRight,
  Database,
  ShieldCheck,
  Trophy,
} from 'lucide-react';
import {
  ALL_COMPETITION_MATCHES,
  COMPETITIONS_CATALOG,
  computeRecord,
} from '../data/seasons';
import { SEASON_STANDINGS } from '../data/history';
import { normalizeViSearch } from '../utils/vietnamese';

const COMP_BADGE_STYLES = {
  'V.League 1': 'bg-[#003399]/40 text-blue-200 ring-blue-400/35',
  'V.League 2': 'bg-slate-600/30 text-slate-200 ring-slate-400/35',
  'Cúp Quốc gia': 'bg-[#D4AF37]/20 text-[#F3D97E] ring-[#D4AF37]/45',
  'Siêu Cúp Quốc gia': 'bg-amber-500/25 text-amber-200 ring-amber-400/50',
  'AFC Cup': 'bg-emerald-600/25 text-emerald-300 ring-emerald-400/40',
  'Giao hữu CLB': 'bg-purple-600/25 text-purple-200 ring-purple-400/40',
};

export default function MatchArchive({
  selectedCompetition,
  onChangeCompetition,
  selectedSeason,
  onChangeSeason,
  selectedOpponent,
  onChangeOpponent,
  venueFilter,
  onChangeVenue,
  resultFilter,
  onChangeResult,
  searchQuery,
  onChangeSearch,
  onResetFilters,
  onSelectMatch,
}) {
  // Matches scoped to the selected competition (used to compute available seasons & opponents dynamically)
  const compMatches = useMemo(() => {
    if (selectedCompetition === 'all') return ALL_COMPETITION_MATCHES;
    return ALL_COMPETITION_MATCHES.filter((m) => m.competition === selectedCompetition);
  }, [selectedCompetition]);

  const availableSeasons = useMemo(() => {
    const counts = new Map();
    for (const m of compMatches) {
      counts.set(m.season, (counts.get(m.season) || 0) + 1);
    }
    return Array.from(counts.entries()).sort((a, b) => b[0] - a[0]);
  }, [compMatches]);

  const availableOpponents = useMemo(() => {
    return Array.from(new Set(compMatches.map((m) => m.opponent))).sort((a, b) =>
      a.localeCompare(b, 'vi')
    );
  }, [compMatches]);

  const filteredMatches = useMemo(() => {
    const qNorm = normalizeViSearch(searchQuery);
    return compMatches.filter((m) => {
      if (selectedSeason !== 'all' && m.season !== Number(selectedSeason)) return false;
      if (selectedOpponent !== 'all' && m.opponent !== selectedOpponent) return false;
      if (venueFilter === 'home' && !m.is_home) return false;
      if (venueFilter === 'away' && m.is_home) return false;
      if (resultFilter !== 'all' && m.result !== resultFilter) return false;

      if (qNorm) {
        const inOpponent = normalizeViSearch(m.opponent).includes(qNorm);
        const inRound = normalizeViSearch(m.round || '').includes(qNorm);
        const inComp = normalizeViSearch(m.competition || '').includes(qNorm);
        const inDate = (m.date_display || '').toLowerCase().includes(qNorm);
        const inEvents = (m.events || []).some(
          (ev) =>
            normalizeViSearch(ev.player_name || '').includes(qNorm) ||
            normalizeViSearch(ev.assist_by || '').includes(qNorm)
        );
        if (!inOpponent && !inRound && !inComp && !inDate && !inEvents) return false;
      }
      return true;
    });
  }, [compMatches, selectedSeason, selectedOpponent, venueFilter, resultFilter, searchQuery]);

  const record = useMemo(() => computeRecord(filteredMatches), [filteredMatches]);
  const hasActiveFilter =
    selectedCompetition !== 'all' ||
    selectedSeason !== 'all' ||
    selectedOpponent !== 'all' ||
    venueFilter !== 'all' ||
    resultFilter !== 'all' ||
    searchQuery.trim() !== '';

  const seasonMeta =
    (selectedCompetition === 'all' || selectedCompetition === 'V.League 1') &&
    selectedSeason !== 'all'
      ? SEASON_STANDINGS[Number(selectedSeason)]
      : null;

  const activeCompMeta =
    selectedCompetition !== 'all'
      ? COMPETITIONS_CATALOG.find((c) => c.id === selectedCompetition)
      : null;

  return (
    <div className="space-y-6">
      {/* Section Header */}
      <div className="rounded-3xl border border-white/10 bg-gradient-to-r from-[#003399]/35 via-[#16181D] to-[#121212] p-6 sm:p-8">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300">
              <ShieldCheck className="h-3.5 w-3.5" />
              <span>Dữ liệu thật 100% từ Flashscore.vn (2008 – 2021) • 6 Đấu trường</span>
            </div>
            <h2 className="mt-3 font-display text-3xl font-extrabold tracking-wide text-white uppercase sm:text-4xl">
              Kho Dữ Liệu Trận Đấu Toàn Diện ({ALL_COMPETITION_MATCHES.length} Trận)
            </h2>
            <p className="mt-1.5 text-sm text-gray-300">
              Đầy đủ lịch sử thi đấu của Than Quảng Ninh tại{' '}
              <strong className="text-white">
                V.League 1, V.League 2 (Hạng Nhất), Cúp Quốc gia, Siêu Cúp Quốc gia, AFC Cup và Giao hữu CLB
              </strong>
              . Nhấn vào từng trận để mở <strong className="text-[#F3D97E]">Match Center</strong>.
            </p>
          </div>
          <div className="flex items-center gap-2 rounded-2xl border border-[#D4AF37]/30 bg-[#121212]/80 px-4 py-3">
            <Database className="h-5 w-5 text-[#D4AF37]" />
            <div>
              <p className="font-mono-num text-xl font-extrabold text-white">
                {filteredMatches.length}
                <span className="text-xs font-normal text-gray-400">
                  {' '}
                  / {ALL_COMPETITION_MATCHES.length}
                </span>
              </p>
              <p className="text-[11px] text-gray-400">Trận đang hiển thị</p>
            </div>
          </div>
        </div>

        {/* Competition Selector Bar */}
        <div className="mt-6 space-y-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="mr-1 inline-flex items-center gap-1 text-[11px] font-bold tracking-wider text-gray-400 uppercase">
              <Trophy className="h-3.5 w-3.5 text-[#D4AF37]" />
              Giải đấu:
            </span>
            <button
              type="button"
              onClick={() => {
                onChangeCompetition('all');
                onChangeSeason('all');
                onChangeOpponent('all');
              }}
              className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                selectedCompetition === 'all'
                  ? 'bg-[#D4AF37] text-[#121212] shadow-md'
                  : 'border border-white/10 bg-[#121212]/70 text-gray-300 hover:border-[#D4AF37]/40 hover:text-white'
              }`}
            >
              Tất cả giải đấu ({ALL_COMPETITION_MATCHES.length})
            </button>
            {COMPETITIONS_CATALOG.map((comp) => (
              <button
                key={comp.id}
                type="button"
                onClick={() => {
                  onChangeCompetition(comp.id);
                  onChangeSeason('all');
                  onChangeOpponent('all');
                }}
                className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                  selectedCompetition === comp.id
                    ? 'bg-[#003399] text-[#F3D97E] ring-1 ring-[#D4AF37]/60'
                    : 'border border-white/10 bg-[#121212]/70 text-gray-300 hover:border-[#D4AF37]/40 hover:text-white'
                }`}
              >
                {comp.shortLabel}{' '}
                <span className="font-mono-num opacity-80">({comp.matches.length})</span>
              </button>
            ))}
          </div>

          {/* Season Pills (dynamically synced to selected competition!) */}
          <div className="flex flex-wrap items-center gap-1.5 pt-1">
            <span className="mr-1 text-[11px] font-bold tracking-wider text-gray-400 uppercase">
              Năm:
            </span>
            <button
              type="button"
              onClick={() => onChangeSeason('all')}
              className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                selectedSeason === 'all'
                  ? 'bg-white/15 text-[#F3D97E] ring-1 ring-[#D4AF37]/50'
                  : 'border border-white/10 bg-[#121212]/60 text-gray-400 hover:text-white'
              }`}
            >
              Tất cả ({compMatches.length})
            </button>
            {availableSeasons.map(([yr, cnt]) => (
              <button
                key={yr}
                type="button"
                onClick={() => onChangeSeason(String(yr))}
                className={`rounded-lg px-2.5 py-1 font-mono-num text-xs font-semibold transition ${
                  String(selectedSeason) === String(yr)
                    ? 'bg-[#003399] text-[#F3D97E] ring-1 ring-[#D4AF37]/60'
                    : 'border border-white/10 bg-[#121212]/60 text-gray-400 hover:border-[#D4AF37]/40 hover:text-white'
                }`}
              >
                {yr} ({cnt})
              </button>
            ))}
          </div>
        </div>

        {/* Context Banner */}
        {(activeCompMeta || seasonMeta) && (
          <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-1 rounded-xl border border-[#003399]/40 bg-[#003399]/15 px-4 py-2.5 text-xs text-blue-100">
            {activeCompMeta && (
              <>
                <span className="font-bold text-[#F3D97E]">
                  {activeCompMeta.id} ({activeCompMeta.years}):
                </span>
                <span>{activeCompMeta.description}</span>
              </>
            )}
            {seasonMeta && (
              <>
                {activeCompMeta && <span className="text-gray-400">•</span>}
                <span className="font-bold text-[#F3D97E]">Mùa {selectedSeason}:</span>
                <span>{seasonMeta.rank}</span>
                <span className="text-gray-400">•</span>
                <span>HLV: {seasonMeta.coach}</span>
              </>
            )}
          </div>
        )}
      </div>

      {/* Filter Controls */}
      <div className="rounded-2xl border border-white/10 bg-[#16181D] p-4">
        <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-[1.4fr_1fr_0.9fr_0.8fr_auto]">
          {/* Search */}
          <div className="relative">
            <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => onChangeSearch(e.target.value)}
              placeholder="Tìm cầu thủ, đối thủ, vòng đấu (hỗ trợ không dấu)..."
              className="w-full rounded-xl border border-white/10 bg-[#121212] py-2.5 pr-3 pl-10 text-sm text-white placeholder-gray-500 focus:border-[#D4AF37] focus:outline-none"
            />
          </div>

          {/* Opponent select */}
          <div className="relative">
            <Filter className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-gray-400" />
            <select
              value={selectedOpponent}
              onChange={(e) => onChangeOpponent(e.target.value)}
              aria-label="Lọc theo đối thủ"
              className="w-full appearance-none rounded-xl border border-white/10 bg-[#121212] py-2.5 pr-8 pl-10 text-sm text-white focus:border-[#D4AF37] focus:outline-none"
            >
              <option value="all">Tất cả đối thủ ({availableOpponents.length})</option>
              {availableOpponents.map((opp) => (
                <option key={opp} value={opp}>
                  {opp}
                </option>
              ))}
            </select>
          </div>

          {/* Venue */}
          <select
            value={venueFilter}
            onChange={(e) => onChangeVenue(e.target.value)}
            aria-label="Lọc theo sân đấu"
            className="w-full rounded-xl border border-white/10 bg-[#121212] px-3.5 py-2.5 text-sm text-white focus:border-[#D4AF37] focus:outline-none"
          >
            <option value="all">Mọi sân đấu</option>
            <option value="home">Sân nhà (SVĐ Cẩm Phả)</option>
            <option value="away">Sân khách / Trung lập</option>
          </select>

          {/* Result */}
          <select
            value={resultFilter}
            onChange={(e) => onChangeResult(e.target.value)}
            aria-label="Lọc theo kết quả"
            className="w-full rounded-xl border border-white/10 bg-[#121212] px-3.5 py-2.5 text-sm text-white focus:border-[#D4AF37] focus:outline-none"
          >
            <option value="all">Mọi kết quả</option>
            <option value="W">Thắng (W)</option>
            <option value="D">Hòa (D)</option>
            <option value="L">Thua (L)</option>
          </select>

          {/* Reset */}
          {hasActiveFilter && (
            <button
              type="button"
              onClick={onResetFilters}
              className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-white/15 bg-white/5 px-3.5 py-2.5 text-xs font-semibold text-gray-200 transition hover:border-[#D4AF37]/50 hover:text-[#F3D97E]"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              <span>Đặt lại</span>
            </button>
          )}
        </div>

        {/* Filtered Record Strip */}
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-3.5 text-xs">
          <div className="flex flex-wrap items-center gap-4 font-mono-num">
            <span className="text-gray-400">
              Thống kê bộ lọc:{' '}
              <strong className="text-white">{record.played} trận</strong>
            </span>
            <span className="text-emerald-400">
              <strong>{record.wins}</strong> Thắng
            </span>
            <span className="text-[#F3D97E]">
              <strong>{record.draws}</strong> Hòa
            </span>
            <span className="text-rose-400">
              <strong>{record.losses}</strong> Thua
            </span>
            <span className="text-blue-300">
              Bàn thắng: <strong>{record.goalsFor}–{record.goalsAgainst}</strong>
            </span>
            <span className="text-gray-300">
              Tỷ lệ thắng: <strong>{record.winRate}%</strong>
            </span>
          </div>
          {selectedOpponent !== 'all' && (
            <span className="rounded-full bg-[#003399]/30 px-2.5 py-0.5 text-[11px] font-semibold text-blue-200">
              Đối đầu trực tiếp vs {selectedOpponent}
            </span>
          )}
        </div>
      </div>

      {/* Matches List */}
      {filteredMatches.length === 0 ? (
        <div className="rounded-2xl border border-white/10 bg-[#16181D] p-12 text-center">
          <p className="text-base font-semibold text-white">
            Không tìm thấy trận đấu phù hợp với bộ lọc hiện tại.
          </p>
          <p className="mt-1 text-sm text-gray-400">
            Hãy thử thay đổi giải đấu, mùa giải, đối thủ hoặc từ khóa tìm kiếm.
          </p>
          <button
            type="button"
            onClick={onResetFilters}
            className="mt-4 rounded-xl bg-[#003399] px-4 py-2 text-xs font-semibold text-white hover:bg-[#0040BF]"
          >
            Xem lại toàn bộ {ALL_COMPETITION_MATCHES.length} trận đấu
          </button>
        </div>
      ) : (
        <div className="space-y-2.5">
          {filteredMatches.map((m) => {
            const homeName = m.is_home ? 'Than Quảng Ninh' : m.opponent;
            const awayName = m.is_home ? m.opponent : 'Than Quảng Ninh';
            const homeScore = m.is_home ? m.score_tqn : m.score_opp;
            const awayScore = m.is_home ? m.score_opp : m.score_tqn;

            const tqnGoals = (m.events || []).filter(
              (e) => e.team === 'TQN' && (e.type === 'goal' || e.type === 'penalty')
            );
            const redCount = (m.events || []).filter((e) => e.type === 'red_card').length;

            const badgeCls =
              m.result === 'W'
                ? 'bg-emerald-500/15 text-emerald-400 ring-emerald-500/40'
                : m.result === 'D'
                ? 'bg-[#D4AF37]/15 text-[#F3D97E] ring-[#D4AF37]/40'
                : 'bg-rose-500/15 text-rose-400 ring-rose-500/40';

            const compBadgeCls =
              COMP_BADGE_STYLES[m.competition] || 'bg-white/10 text-gray-300 ring-white/20';

            return (
              <button
                key={m.id}
                type="button"
                onClick={() => onSelectMatch(m)}
                className="miner-card group flex w-full flex-col gap-3 rounded-2xl p-4 text-left md:flex-row md:items-center md:justify-between"
              >
                {/* Left meta */}
                <div className="flex flex-wrap items-center gap-2.5 md:w-64 md:shrink-0">
                  <span
                    className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg font-mono-num text-xs font-extrabold ring-1 ${badgeCls}`}
                  >
                    {m.result}
                  </span>
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span
                        className={`rounded px-1.5 py-0.5 text-[10px] font-bold ring-1 ${compBadgeCls}`}
                      >
                        {m.competition === 'Siêu Cúp Quốc gia' ? 'Siêu Cúp' : m.competition}
                      </span>
                      <span className="inline-flex items-center gap-1 font-mono-num text-[11px] font-semibold text-gray-200">
                        <Calendar className="h-3 w-3 text-[#D4AF37]" />
                        {m.date_display || m.date}
                      </span>
                    </div>
                    <div className="mt-1 flex items-center gap-1.5 text-[11px] text-gray-400">
                      <span className="truncate">{m.round}</span>
                      <span>•</span>
                      <span className="inline-flex shrink-0 items-center gap-0.5">
                        {m.is_home ? (
                          <>
                            <Home className="h-3 w-3 text-blue-400" />
                            <span>Cẩm Phả</span>
                          </>
                        ) : (
                          <>
                            <Plane className="h-3 w-3 text-gray-400" />
                            <span>Khách</span>
                          </>
                        )}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Center Scoreline */}
                <div className="grid flex-1 grid-cols-[1fr_auto_1fr] items-center gap-3">
                  <span
                    className={`truncate text-right text-sm font-bold sm:text-base ${
                      m.is_home ? 'text-[#F3D97E]' : 'text-gray-200'
                    }`}
                  >
                    {homeName}
                  </span>
                  <div className="flex flex-col items-center">
                    <div className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-[#121212] px-3 py-1 font-mono-num text-base font-extrabold text-white">
                      <span className={m.is_home ? 'text-[#F3D97E]' : ''}>{homeScore}</span>
                      <span className="text-gray-500">–</span>
                      <span className={!m.is_home ? 'text-[#F3D97E]' : ''}>{awayScore}</span>
                    </div>
                    {m.penalty_score && (
                      <span className="mt-0.5 font-mono-num text-[10px] font-bold text-[#F3D97E]">
                        Pen {m.penalty_score}
                      </span>
                    )}
                  </div>
                  <span
                    className={`truncate text-left text-sm font-bold sm:text-base ${
                      !m.is_home ? 'text-[#F3D97E]' : 'text-gray-200'
                    }`}
                  >
                    {awayName}
                  </span>
                </div>

                {/* Right scorers preview + arrow */}
                <div className="flex items-center justify-between gap-3 md:w-60 md:shrink-0 md:justify-end">
                  <div className="flex flex-wrap items-center gap-1 overflow-hidden">
                    {tqnGoals.slice(0, 2).map((g, i) => (
                      <span
                        key={i}
                        className="rounded bg-[#003399]/30 px-2 py-0.5 text-[11px] text-blue-100"
                      >
                        ⚽ {g.player_name} {g.minute_display}
                      </span>
                    ))}
                    {tqnGoals.length > 2 && (
                      <span className="rounded bg-white/5 px-1.5 py-0.5 font-mono-num text-[10px] text-gray-400">
                        +{tqnGoals.length - 2}
                      </span>
                    )}
                    {redCount > 0 && (
                      <span className="rounded bg-red-600/20 px-1.5 py-0.5 text-[10px] font-semibold text-red-400">
                        🟥 {redCount}
                      </span>
                    )}
                  </div>
                  <ChevronRight className="h-4 w-4 shrink-0 text-gray-500 transition group-hover:translate-x-0.5 group-hover:text-[#F3D97E]" />
                </div>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

import React, { useMemo, useState } from 'react';
import {
  Users,
  UserCog,
  Trophy,
  Search,
  RotateCcw,
  ShieldCheck,
  Award,
  ChevronRight,
  Star,
  Flame,
  Clock,
  Footprints,
} from 'lucide-react';
import playersData from '../data/players.json';
import coachesData from '../data/coaches.json';
import PlayerProfileModal from './PlayerProfileModal';
import CoachProfileModal from './CoachProfileModal';
import VerifiedBadge from './VerifiedBadge';
import PlayerAvatar from './PlayerAvatar';
import {
  normalizeViSearch,
  POSITION_META,
  formatNullableNum,
  formatDateVi,
} from '../utils/vietnamese';
import { SEASON_YEARS } from '../data/seasons';

const SUB_TABS = [
  { id: 'players', label: 'Tất cả Cầu thủ', count: playersData.length, icon: Users },
  { id: 'coaches', label: 'Huấn luyện viên', count: coachesData.length, icon: UserCog },
  { id: 'records', label: 'Bảng Vàng Kỷ Lục', count: null, icon: Trophy },
];

const ERA_FILTERS = [
  { id: 'all', label: 'Mọi thời kỳ (1956–2021)' },
  { id: '2014-2021', label: 'V.League 1 (2014–2021)' },
  { id: '2002-2013', label: 'Hạng Nhất / V.League 2 (2002–2013)' },
  { id: '1956-1995', label: 'Tiền bối Đất Mỏ (1956–1995)' },
];

const POSITION_OPTIONS = [
  { id: 'all', label: 'Tất cả vị trí' },
  { id: 'GK', label: 'GK – Thủ môn' },
  { id: 'DF', label: 'DF – Hậu vệ' },
  { id: 'MF', label: 'MF – Tiền vệ' },
  { id: 'FW', label: 'FW – Tiền đạo' },
];

const NAT_OPTIONS = [
  { id: 'all', label: 'Mọi quốc tịch' },
  { id: 'domestic', label: 'Nội binh (Việt Nam)' },
  { id: 'foreign', label: 'Ngoại binh' },
];

const SORT_OPTIONS = [
  { id: 'goals', label: 'Bàn thắng nhiều nhất' },
  { id: 'appearances', label: 'Ra sân nhiều nhất' },
  { id: 'assists', label: 'Kiến tạo nhiều nhất' },
  { id: 'seasons', label: 'Gắn bó lâu nhất' },
  { id: 'name', label: 'Tên A → Z' },
];

function getStatsForSeason(player, seasonFilter) {
  if (seasonFilter === 'all') {
    return {
      stats: player.career_totals || {},
      cov: player.career_coverage || {},
    };
  }
  const yr = Number(seasonFilter);
  const rows = (player.seasons_stats || []).filter((s) => s.season === yr);
  if (rows.length === 0) return { stats: {}, cov: {} };
  const fields = ['appearances', 'goals', 'assists', 'yellow_cards', 'red_cards', 'minutes_played'];
  const stats = {};
  const cov = {};
  for (const f of fields) {
    const vals = rows.map((r) => r[f]).filter((v) => v !== null && v !== undefined);
    if (vals.length === 0) {
      stats[f] = null;
      cov[f] = { status: 'missing', known_rows: 0, total_rows: rows.length };
    } else if (vals.length === rows.length) {
      stats[f] = vals.reduce((a, b) => a + b, 0);
      cov[f] = { status: 'complete', known_rows: vals.length, total_rows: rows.length };
    } else {
      const s = vals.reduce((a, b) => a + b, 0);
      stats[f] = s > 0 ? s : null;
      cov[f] = { status: 'partial', known_rows: vals.length, total_rows: rows.length };
    }
  }
  return { stats, cov };
}

function formatCardStat(val, covObj) {
  const st = covObj?.status;
  if (st === 'missing' || (!st && (val === null || val === undefined))) {
    return { text: '—', muted: true, partial: false };
  }
  if (st === 'partial') {
    if (val === null || val === undefined) {
      return { text: 'Chưa đủ', muted: false, partial: true, tiny: true };
    }
    return { text: `${val}+`, muted: false, partial: true };
  }
  return { text: formatNullableNum(val), muted: false, partial: false };
}

export default function LegendsSection({ onFilterPlayerMatches }) {
  const [subTab, setSubTab] = useState('players');
  const [eraFilter, setEraFilter] = useState('all');
  const [seasonFilter, setSeasonFilter] = useState('all');
  const [positionFilter, setPositionFilter] = useState('all');
  const [natFilter, setNatFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState('goals');

  const [selectedPlayer, setSelectedPlayer] = useState(null);
  const [selectedCoach, setSelectedCoach] = useState(null);

  const domesticCount = useMemo(
    () => playersData.filter((p) => !p.is_foreign).length,
    []
  );
  const foreignCount = playersData.length - domesticCount;

  const filteredPlayers = useMemo(() => {
    const qNorm = normalizeViSearch(searchQuery);

    const list = playersData.filter((p) => {
      if (eraFilter !== 'all') {
        const era = p.era || '2014–2021';
        if (eraFilter === '1956-1995' && !era.includes('1956–1995')) return false;
        if (eraFilter === '2002-2013' && !era.includes('2002–2013')) return false;
        if (eraFilter === '2014-2021' && !era.includes('2014–2021')) return false;
      }
      if (seasonFilter !== 'all') {
        const yr = Number(seasonFilter);
        const inSeason = (p.seasons_stats || []).some((s) => s.season === yr);
        if (!inSeason) return false;
      }
      if (positionFilter !== 'all' && p.position !== positionFilter) return false;
      if (natFilter === 'domestic' && p.is_foreign) return false;
      if (natFilter === 'foreign' && !p.is_foreign) return false;

      if (qNorm) {
        const nameNorm = normalizeViSearch(p.full_name);
        const natNorm = normalizeViSearch(p.nationality);
        const shirts = (p.shirt_numbers || []).map(String).join(' ');
        if (!nameNorm.includes(qNorm) && !natNorm.includes(qNorm) && !shirts.includes(qNorm)) {
          return false;
        }
      }
      return true;
    });

    return [...list].sort((a, b) => {
      const { stats: sa } = getStatsForSeason(a, seasonFilter);
      const { stats: sb } = getStatsForSeason(b, seasonFilter);
      if (sortBy === 'goals') {
        return (
          (sb.goals ?? -1) - (sa.goals ?? -1) ||
          (sb.appearances ?? -1) - (sa.appearances ?? -1) ||
          a.full_name.localeCompare(b.full_name, 'vi')
        );
      }
      if (sortBy === 'appearances') {
        return (
          (sb.appearances ?? -1) - (sa.appearances ?? -1) ||
          (sb.minutes_played ?? -1) - (sa.minutes_played ?? -1) ||
          a.full_name.localeCompare(b.full_name, 'vi')
        );
      }
      if (sortBy === 'assists') {
        return (
          (sb.assists ?? -1) - (sa.assists ?? -1) ||
          (sb.goals ?? -1) - (sa.goals ?? -1) ||
          a.full_name.localeCompare(b.full_name, 'vi')
        );
      }
      if (sortBy === 'seasons') {
        return (
          (b.career_totals?.seasons_count ?? 0) - (a.career_totals?.seasons_count ?? 0) ||
          (b.career_totals?.goals ?? 0) - (a.career_totals?.goals ?? 0)
        );
      }
      return a.full_name.localeCompare(b.full_name, 'vi');
    });
  }, [eraFilter, seasonFilter, positionFilter, natFilter, searchQuery, sortBy]);

  const records = useMemo(() => {
    const topScorers = [...playersData]
      .filter((p) => (p.career_totals?.goals || 0) > 0)
      .sort((a, b) => (b.career_totals.goals || 0) - (a.career_totals.goals || 0))
      .slice(0, 12);

    const topAssists = [...playersData]
      .filter((p) => (p.career_totals?.assists || 0) > 0)
      .sort(
        (a, b) =>
          (b.career_totals.assists || 0) - (a.career_totals.assists || 0) ||
          (b.career_totals.appearances || 0) - (a.career_totals.appearances || 0)
      )
      .slice(0, 10);

    const topAppearances = [...playersData]
      .filter((p) => (p.career_totals?.appearances || 0) > 0)
      .sort(
        (a, b) =>
          (b.career_totals.appearances || 0) - (a.career_totals.appearances || 0) ||
          (b.career_totals.minutes_played || 0) - (a.career_totals.minutes_played || 0)
      )
      .slice(0, 10);

    const longestServing = [...playersData]
      .filter((p) => (p.career_totals?.seasons_count || 0) > 0)
      .sort(
        (a, b) =>
          (b.career_totals.seasons_count || 0) - (a.career_totals.seasons_count || 0) ||
          (b.career_totals.goals || 0) - (a.career_totals.goals || 0)
      )
      .slice(0, 10);

    return { topScorers, topAssists, topAppearances, longestServing };
  }, []);

  const hasFilters =
    eraFilter !== 'all' ||
    seasonFilter !== 'all' ||
    positionFilter !== 'all' ||
    natFilter !== 'all' ||
    searchQuery.trim() !== '';

  const resetFilters = () => {
    setEraFilter('all');
    setSeasonFilter('all');
    setPositionFilter('all');
    setNatFilter('all');
    setSearchQuery('');
    setSortBy('goals');
  };

  const seasonPillYears = [2008, 2009, 2010, 2011, 2012, 2013, ...SEASON_YEARS];

  return (
    <div className="space-y-8">
      {/* Main Header Banner */}
      <div className="rounded-3xl border border-white/10 bg-gradient-to-r from-[#003399]/35 via-[#16181D] to-[#121212] p-6 sm:p-8">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300">
              <ShieldCheck className="h-3.5 w-3.5" />
              <span>Đối chiếu chéo VPF.vn, Transfermarkt, Wikipedia, Báo Quảng Ninh &amp; 363 trận Flashscore</span>
            </div>
            <h2 className="mt-3 font-display text-3xl font-extrabold tracking-wide text-white uppercase sm:text-4xl">
              Kho Dữ Liệu Cầu Thủ &amp; Huấn Luyện Viên (1956 – 2021)
            </h2>
            <p className="mt-2 max-w-3xl text-sm text-gray-300">
              Lưu giữ <strong className="text-[#F3D97E]">{playersData.length} cầu thủ</strong> ({domesticCount} nội binh, {foreignCount} ngoại binh — từ thế hệ 1956 đến V.League 1) và{' '}
              <strong className="text-[#F3D97E]">{coachesData.length} giai đoạn Ban Huấn luyện</strong>. Mọi chỉ số thiếu nguồn đều được ghi chú minh bạch, tuyệt đối không cộng sai thành 0.
            </p>
          </div>
        </div>

        {/* 3 Sub-Tabs */}
        <div className="mt-6 flex flex-wrap gap-2">
          {SUB_TABS.map(({ id, label, count, icon: Icon }) => {
            const active = subTab === id;
            return (
              <button
                key={id}
                type="button"
                onClick={() => setSubTab(id)}
                className={`inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition ${
                  active
                    ? 'bg-[#003399] text-white shadow-lg shadow-[#003399]/35 ring-1 ring-[#D4AF37]/60'
                    : 'border border-white/10 bg-[#121212]/70 text-gray-300 hover:border-[#D4AF37]/40 hover:text-[#F3D97E]'
                }`}
              >
                <Icon className={`h-4 w-4 ${active ? 'text-[#F3D97E]' : 'text-gray-400'}`} />
                <span>{label}</span>
                {count !== null && (
                  <span
                    className={`rounded-full px-2 py-0.5 font-mono-num text-[11px] font-bold ${
                      active ? 'bg-[#D4AF37] text-[#121212]' : 'bg-white/10 text-gray-300'
                    }`}
                  >
                    {count}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </div>

      {/* ================= TAB 1: TẤT CẢ CẦU THỦ ================= */}
      {subTab === 'players' && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-white/10 bg-[#16181D] p-4 space-y-4">
            {/* Era Filter */}
            <div className="flex flex-wrap items-center gap-2">
              <span className="mr-1 text-xs font-semibold tracking-wider text-gray-400 uppercase">
                Thời kỳ:
              </span>
              {ERA_FILTERS.map((ef) => (
                <button
                  key={ef.id}
                  type="button"
                  onClick={() => {
                    setEraFilter(ef.id);
                    if (ef.id === '1956-1995') setSeasonFilter('all');
                  }}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                    eraFilter === ef.id
                      ? 'bg-[#D4AF37] text-[#121212]'
                      : 'border border-white/10 bg-[#121212] text-gray-300 hover:border-[#D4AF37]/40'
                  }`}
                >
                  {ef.label}
                </button>
              ))}
            </div>

            {/* Season Quick Selector */}
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="mr-1 text-xs font-semibold tracking-wider text-gray-400 uppercase">
                Theo năm:
              </span>
              <button
                type="button"
                onClick={() => setSeasonFilter('all')}
                className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                  seasonFilter === 'all'
                    ? 'bg-white/15 text-[#F3D97E] ring-1 ring-[#D4AF37]/50'
                    : 'border border-white/10 bg-[#121212] text-gray-400 hover:text-white'
                }`}
              >
                Tất cả
              </button>
              {seasonPillYears.map((yr) => {
                const yrCount = playersData.filter((p) =>
                  (p.seasons_stats || []).some((s) => s.season === yr)
                ).length;
                if (yrCount === 0) return null;
                return (
                  <button
                    key={yr}
                    type="button"
                    onClick={() => setSeasonFilter(String(yr))}
                    className={`rounded-lg px-2.5 py-1 font-mono-num text-xs font-semibold transition ${
                      seasonFilter === String(yr)
                        ? 'bg-[#003399] text-[#F3D97E] ring-1 ring-[#D4AF37]/60'
                        : 'border border-white/10 bg-[#121212] text-gray-300 hover:border-[#D4AF37]/40'
                    }`}
                  >
                    {yr} ({yrCount})
                  </button>
                );
              })}
            </div>

            {/* Search + Position + Nationality + Sort */}
            <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-[1.4fr_0.9fr_0.9fr_0.9fr_auto]">
              <div className="relative">
                <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-gray-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Tìm tên cầu thủ (hỗ trợ không dấu, VD: hai huy, tran chinh)..."
                  className="w-full rounded-xl border border-white/10 bg-[#121212] py-2.5 pr-3 pl-10 text-sm text-white placeholder-gray-500 focus:border-[#D4AF37] focus:outline-none"
                />
              </div>

              <select
                value={positionFilter}
                onChange={(e) => setPositionFilter(e.target.value)}
                aria-label="Lọc theo vị trí"
                className="w-full rounded-xl border border-white/10 bg-[#121212] px-3.5 py-2.5 text-sm text-white focus:border-[#D4AF37] focus:outline-none"
              >
                {POSITION_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.label}
                  </option>
                ))}
              </select>

              <select
                value={natFilter}
                onChange={(e) => setNatFilter(e.target.value)}
                aria-label="Lọc theo quốc tịch"
                className="w-full rounded-xl border border-white/10 bg-[#121212] px-3.5 py-2.5 text-sm text-white focus:border-[#D4AF37] focus:outline-none"
              >
                {NAT_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.label}
                  </option>
                ))}
              </select>

              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                aria-label="Sắp xếp cầu thủ"
                className="w-full rounded-xl border border-white/10 bg-[#121212] px-3.5 py-2.5 text-sm text-white focus:border-[#D4AF37] focus:outline-none"
              >
                {SORT_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    Sắp xếp: {opt.label}
                  </option>
                ))}
              </select>

              {hasFilters && (
                <button
                  type="button"
                  onClick={resetFilters}
                  className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-white/15 bg-white/5 px-3.5 py-2.5 text-xs font-semibold text-gray-200 transition hover:border-[#D4AF37]/50 hover:text-[#F3D97E]"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  <span>Đặt lại</span>
                </button>
              )}
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-3 text-xs text-gray-400">
              <span>
                Đang hiển thị{' '}
                <strong className="font-mono-num text-white">{filteredPlayers.length}</strong> /{' '}
                <strong className="font-mono-num text-gray-300">{playersData.length}</strong> cầu thủ
                {seasonFilter !== 'all' && (
                  <span className="ml-1.5 text-[#F3D97E]">
                    (Có số liệu mùa {seasonFilter})
                  </span>
                )}
              </span>
              <span>“—” / “Chưa đủ” = chưa đủ biên bản nguồn • “+” = tổng tối thiểu từ các mùa có dữ liệu</span>
            </div>
          </div>

          {/* Players Grid */}
          {filteredPlayers.length === 0 ? (
            <div className="rounded-2xl border border-white/10 bg-[#16181D] p-12 text-center">
              <p className="text-base font-semibold text-white">
                Không tìm thấy cầu thủ phù hợp với bộ lọc hiện tại.
              </p>
              <button
                type="button"
                onClick={resetFilters}
                className="mt-4 rounded-xl bg-[#003399] px-4 py-2 text-xs font-semibold text-white hover:bg-[#0040BF]"
              >
                Xem toàn bộ {playersData.length} cầu thủ
              </button>
            </div>
          ) : (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {filteredPlayers.map((player) => {
                const posMeta = POSITION_META[player.position] || {
                  code: '—',
                  label: 'Chưa rõ vị trí',
                  badgeCls: 'bg-white/10 text-gray-300 ring-white/20',
                };
                const { stats: st, cov } = getStatsForSeason(player, seasonFilter);
                const mainShirt =
                  player.shirt_numbers?.length > 0
                    ? player.shirt_numbers[player.shirt_numbers.length - 1]
                    : null;

                const dApp = formatCardStat(st.appearances, cov.appearances);
                const dGoal = formatCardStat(st.goals, cov.goals);
                const dAst = formatCardStat(st.assists, cov.assists);
                const dRed = formatCardStat(st.red_cards, cov.red_cards);

                return (
                  <button
                    key={player.id}
                    type="button"
                    onClick={() => setSelectedPlayer(player)}
                    className="miner-card group flex flex-col justify-between rounded-2xl p-5 text-left"
                  >
                    <div>
                      <div className="flex items-start gap-3.5">
                        <PlayerAvatar
                          photoUrl={player.photo_url}
                          name={player.full_name}
                          fallbackText={mainShirt != null ? `#${mainShirt}` : posMeta.code}
                          size="md"
                        />
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center justify-between gap-1.5">
                            <div className="flex flex-wrap items-center gap-1.5">
                              <span
                                className={`rounded px-2 py-0.5 font-mono-num text-[10px] font-bold ring-1 ${posMeta.badgeCls}`}
                              >
                                {posMeta.code}
                              </span>
                              <span className="text-[11px] text-gray-400">{player.nationality}</span>
                            </div>
                            {mainShirt != null && (
                              <span className="rounded border border-[#D4AF37]/30 bg-[#003399]/35 px-1.5 py-0.5 font-mono-num text-[11px] font-extrabold text-[#F3D97E]">
                                #{mainShirt}
                              </span>
                            )}
                          </div>
                          <h3 className="mt-1 truncate font-display text-xl font-extrabold text-white uppercase group-hover:text-[#F3D97E]">
                            {player.full_name}
                          </h3>
                          <p className="mt-0.5 text-xs text-gray-400">
                            {posMeta.label} •{' '}
                            <span className="font-mono-num text-gray-300">
                              {player.years_at_club || 'Lịch sử CLB'}
                            </span>
                            {player.height_cm && (
                              <span className="ml-1.5 font-mono-num text-gray-500">
                                • {player.height_cm}cm
                              </span>
                            )}
                          </p>
                        </div>
                      </div>

                      {player.bio_note && (
                        <p className="mt-3 line-clamp-2 text-xs leading-relaxed text-gray-400">
                          {player.bio_note}
                        </p>
                      )}
                    </div>

                    {/* Honest Stats Footer */}
                    <div className="mt-4 border-t border-white/10 pt-3">
                      <div className="grid grid-cols-4 gap-2 text-center">
                        <div>
                          <p className="text-[10px] text-gray-500 uppercase">Ra sân</p>
                          <p
                            className={`font-mono-num font-bold ${
                              dApp.tiny ? 'text-[11px]' : 'text-sm'
                            } ${
                              dApp.muted ? 'text-gray-600' : dApp.partial ? 'text-amber-300' : 'text-gray-200'
                            }`}
                          >
                            {dApp.text}
                          </p>
                        </div>
                        <div>
                          <p className="text-[10px] text-gray-500 uppercase">Bàn thắng</p>
                          <p
                            className={`font-mono-num font-extrabold ${
                              dGoal.tiny ? 'text-[11px]' : 'text-sm'
                            } ${
                              dGoal.muted
                                ? 'text-gray-600'
                                : dGoal.partial
                                ? 'text-amber-300'
                                : (st.goals || 0) > 0
                                ? 'text-[#F3D97E]'
                                : 'text-gray-400'
                            }`}
                          >
                            {dGoal.text}
                          </p>
                        </div>
                        <div>
                          <p className="text-[10px] text-gray-500 uppercase">Kiến tạo</p>
                          <p
                            className={`font-mono-num font-bold ${
                              dAst.tiny ? 'text-[11px]' : 'text-sm'
                            } ${
                              dAst.muted ? 'text-gray-600' : dAst.partial ? 'text-amber-300' : 'text-blue-300'
                            }`}
                          >
                            {dAst.text}
                          </p>
                        </div>
                        <div>
                          <p className="text-[10px] text-gray-500 uppercase">Thẻ đỏ</p>
                          <p
                            className={`font-mono-num font-bold ${
                              dRed.tiny ? 'text-[11px]' : 'text-sm'
                            } ${
                              dRed.muted
                                ? 'text-gray-600'
                                : dRed.partial
                                ? 'text-amber-300'
                                : (st.red_cards || 0) > 0
                                ? 'text-rose-400'
                                : 'text-gray-400'
                            }`}
                          >
                            {dRed.text}
                          </p>
                        </div>
                      </div>

                      <div className="mt-3 flex items-center justify-between text-[11px] text-gray-400">
                        <span className="truncate">
                          {seasonFilter === 'all' ? 'Tổng sự nghiệp tại CLB' : `Mùa giải ${seasonFilter} (mọi giải)`}
                        </span>
                        <span className="inline-flex items-center gap-0.5 font-semibold text-blue-300 group-hover:text-[#F3D97E]">
                          Hồ sơ
                          <ChevronRight className="h-3.5 w-3.5" />
                        </span>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* ================= TAB 2: HUẤN LUYỆN VIÊN ================= */}
      {subTab === 'coaches' && (
        <div className="space-y-6">
          <div className="grid gap-5 lg:grid-cols-2">
            {coachesData.map((coach) => {
              const total = coach.matches_managed || 0;
              const winPct = total > 0 ? Math.round((coach.wins / total) * 1000) / 10 : 0;
              const drawPct = total > 0 ? Math.round((coach.draws / total) * 1000) / 10 : 0;
              const lossPct = total > 0 ? Math.round((coach.losses / total) * 1000) / 10 : 0;

              return (
                <button
                  key={coach.id}
                  type="button"
                  onClick={() => setSelectedCoach(coach)}
                  className="miner-card group flex flex-col justify-between rounded-2xl p-6 text-left"
                >
                  <div>
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div className="flex items-center gap-3.5">
                        <PlayerAvatar
                          photoUrl={coach.photo_url}
                          name={coach.full_name}
                          fallbackText="HLV"
                          size="md"
                        />
                        <div>
                          <span
                            className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] font-bold tracking-wider uppercase ring-1 ${
                              coach.role === 'HLV trưởng'
                                ? 'bg-[#D4AF37]/15 text-[#F3D97E] ring-[#D4AF37]/40'
                                : 'bg-amber-500/15 text-amber-300 ring-amber-400/40'
                            }`}
                          >
                            {coach.role}
                          </span>
                          <h3 className="mt-1.5 font-display text-2xl font-extrabold text-white uppercase group-hover:text-[#F3D97E]">
                            {coach.full_name}
                          </h3>
                          <p className="mt-0.5 font-mono-num text-xs text-blue-300">
                            {formatDateVi(coach.tenure_start)} → {formatDateVi(coach.tenure_end)}
                          </p>
                        </div>
                      </div>

                      <div className="rounded-xl border border-[#D4AF37]/35 bg-[#121212] px-3.5 py-2 text-center">
                        <p className="font-mono-num text-xl font-extrabold text-[#F3D97E]">
                          {winPct}%
                        </p>
                        <p className="text-[10px] text-gray-400 uppercase">Tỷ lệ thắng</p>
                      </div>
                    </div>

                    {coach.bio_note && (
                      <p className="mt-3 text-sm leading-relaxed text-gray-300">{coach.bio_note}</p>
                    )}

                    {/* W / D / L Visual Bar */}
                    <div className="mt-5 rounded-xl border border-white/10 bg-[#121212]/90 p-3.5">
                      <div className="mb-2 flex items-center justify-between font-mono-num text-xs">
                        <span className="text-gray-400">
                          <strong className="text-white">{coach.matches_managed}</strong> trận chính thức
                        </span>
                        <span>
                          <span className="font-bold text-emerald-400">{coach.wins}T</span>
                          <span className="text-gray-600"> / </span>
                          <span className="font-bold text-[#F3D97E]">{coach.draws}H</span>
                          <span className="text-gray-600"> / </span>
                          <span className="font-bold text-rose-400">{coach.losses}B</span>
                          <span className="ml-2 text-gray-400">
                            ({coach.goals_for}:{coach.goals_against})
                          </span>
                        </span>
                      </div>
                      <div className="flex h-2.5 overflow-hidden rounded-full bg-white/10">
                        <div style={{ width: `${winPct}%` }} className="bg-emerald-500" />
                        <div style={{ width: `${drawPct}%` }} className="bg-[#D4AF37]" />
                        <div style={{ width: `${lossPct}%` }} className="bg-rose-500" />
                      </div>
                      {coach.stats_scope_note && (
                        <p className="mt-2 text-[11px] text-gray-400">{coach.stats_scope_note}</p>
                      )}
                    </div>

                    {/* Honors preview */}
                    {coach.honors && coach.honors.length > 0 && (
                      <div className="mt-4 flex flex-wrap gap-1.5">
                        {coach.honors.slice(0, 3).map((h, i) => (
                          <span
                            key={i}
                            className="inline-flex items-center gap-1 rounded-lg border border-[#D4AF37]/25 bg-[#D4AF37]/5 px-2.5 py-1 text-[11px] text-gray-200"
                          >
                            <Award className="h-3 w-3 text-[#D4AF37]" />
                            {h}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-white/10 pt-3.5">
                    <VerifiedBadge source={coach.source} compact />
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-blue-300 group-hover:text-[#F3D97E]">
                      <span>Xem bảng từng mùa</span>
                      <ChevronRight className="h-4 w-4" />
                    </span>
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* ================= TAB 3: BẢNG VÀNG KỶ LỤC ================= */}
      {subTab === 'records' && (
        <div className="space-y-8">
          <div className="grid gap-6 lg:grid-cols-2">
            {/* Top Scorers */}
            <section className="miner-card overflow-hidden rounded-2xl">
              <div className="flex items-center justify-between border-b border-white/10 bg-[#003399]/25 px-5 py-4">
                <div className="flex items-center gap-2.5">
                  <Flame className="h-5 w-5 text-[#D4AF37]" />
                  <div>
                    <h3 className="font-display text-xl font-extrabold text-white uppercase">
                      Top Ghi Bàn Mọi Thời Đại
                    </h3>
                    <p className="text-[11px] text-blue-200">
                      Tổng hợp mọi đấu trường xác thực (V.League 1/2, Cúp QG, Siêu Cúp, AFC Cup)
                    </p>
                  </div>
                </div>
              </div>
              <div className="divide-y divide-white/5">
                {records.topScorers.map((p, idx) => {
                  const isPartial = p.career_coverage?.goals?.status === 'partial';
                  return (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() => setSelectedPlayer(p)}
                      className="flex w-full items-center justify-between px-5 py-3 text-left transition hover:bg-white/[0.04]"
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <span
                          className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full font-mono-num text-xs font-extrabold ${
                            idx < 3
                              ? 'bg-[#D4AF37]/20 text-[#F3D97E] ring-1 ring-[#D4AF37]/40'
                              : 'bg-white/5 text-gray-400'
                          }`}
                        >
                          {idx + 1}
                        </span>
                        <PlayerAvatar
                          photoUrl={p.photo_url}
                          name={p.full_name}
                          fallbackText={p.position || 'TQN'}
                          size="sm"
                        />
                        <div className="min-w-0">
                          <p className="truncate text-sm font-bold text-white flex items-center gap-1.5">
                            {idx < 2 && <Star className="h-3.5 w-3.5 shrink-0 fill-[#D4AF37] text-[#D4AF37]" />}
                            <span className="truncate">{p.full_name}</span>
                          </p>
                          <p className="text-[11px] text-gray-400">
                            {p.nationality} • {p.years_at_club}
                          </p>
                        </div>
                      </div>
                      <div className="text-right shrink-0">
                        <span className="font-mono-num text-lg font-extrabold text-[#F3D97E]">
                          {p.career_totals.goals}{isPartial ? '+' : ''}
                        </span>
                        <span className="ml-1 text-[11px] text-gray-400">bàn</span>
                      </div>
                    </button>
                  );
                })}
              </div>
            </section>

            {/* Top Assists */}
            <section className="miner-card overflow-hidden rounded-2xl">
              <div className="flex items-center justify-between border-b border-white/10 bg-[#003399]/25 px-5 py-4">
                <div className="flex items-center gap-2.5">
                  <Award className="h-5 w-5 text-[#D4AF37]" />
                  <div>
                    <h3 className="font-display text-xl font-extrabold text-white uppercase">
                      Top Kiến Tạo Hàng Đầu (2017–2021)
                    </h3>
                    <p className="text-[11px] text-blue-200">
                      Tính trên các mùa có dữ liệu kiến tạo xác thực (AFC Cup &amp; V.League 2019–2021)
                    </p>
                  </div>
                </div>
              </div>
              <div className="divide-y divide-white/5">
                {records.topAssists.map((p, idx) => {
                  const covA = p.career_coverage?.assists;
                  const isPartial = covA?.status === 'partial';
                  return (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() => setSelectedPlayer(p)}
                      className="flex w-full items-center justify-between px-5 py-3 text-left transition hover:bg-white/[0.04]"
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <span
                          className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full font-mono-num text-xs font-extrabold ${
                            idx < 3
                              ? 'bg-[#D4AF37]/20 text-[#F3D97E] ring-1 ring-[#D4AF37]/40'
                              : 'bg-white/5 text-gray-400'
                          }`}
                        >
                          {idx + 1}
                        </span>
                        <PlayerAvatar
                          photoUrl={p.photo_url}
                          name={p.full_name}
                          fallbackText={p.position || 'TQN'}
                          size="sm"
                        />
                        <div className="min-w-0">
                          <p className="truncate text-sm font-bold text-white">{p.full_name}</p>
                          <p className="text-[11px] text-gray-400">
                            {isPartial
                              ? `Ghi nhận trên ${covA.known_rows}/${covA.total_rows} dòng có nguồn`
                              : `${p.nationality} • Đầy đủ dữ liệu`}
                          </p>
                        </div>
                      </div>
                      <div className="text-right shrink-0">
                        <span className="font-mono-num text-lg font-extrabold text-blue-300">
                          {p.career_totals.assists}{isPartial ? '+' : ''}
                        </span>
                        <span className="ml-1 text-[11px] text-gray-400">kiến tạo</span>
                      </div>
                    </button>
                  );
                })}
              </div>
            </section>

            {/* Top Appearances */}
            <section className="miner-card overflow-hidden rounded-2xl">
              <div className="flex items-center justify-between border-b border-white/10 bg-[#003399]/25 px-5 py-4">
                <div className="flex items-center gap-2.5">
                  <Footprints className="h-5 w-5 text-[#D4AF37]" />
                  <div>
                    <h3 className="font-display text-xl font-extrabold text-white uppercase">
                      Ra Sân Nhiều Nhất Mọi Thời Đại
                    </h3>
                    <p className="text-[11px] text-blue-200">
                      Tổng hợp số trận xác thực tại CLB (Wikipedia, VPF &amp; Transfermarkt)
                    </p>
                  </div>
                </div>
              </div>
              <div className="divide-y divide-white/5">
                {records.topAppearances.map((p, idx) => (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => setSelectedPlayer(p)}
                    className="flex w-full items-center justify-between px-5 py-3 text-left transition hover:bg-white/[0.04]"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <span
                        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full font-mono-num text-xs font-extrabold ${
                          idx < 3
                            ? 'bg-[#D4AF37]/20 text-[#F3D97E] ring-1 ring-[#D4AF37]/40'
                            : 'bg-white/5 text-gray-400'
                        }`}
                      >
                        {idx + 1}
                      </span>
                      <PlayerAvatar
                        photoUrl={p.photo_url}
                        name={p.full_name}
                        fallbackText={p.position || 'TQN'}
                        size="sm"
                      />
                      <div className="min-w-0">
                        <p className="truncate text-sm font-bold text-white">{p.full_name}</p>
                        <p className="truncate text-[11px] text-gray-400">
                          {p.appearances_note ||
                            (p.career_totals.minutes_played
                              ? `${formatNullableNum(p.career_totals.minutes_played, "'")} thi đấu`
                              : p.years_at_club)}
                        </p>
                      </div>
                    </div>
                    <div className="text-right shrink-0">
                      <span className="font-mono-num text-lg font-extrabold text-emerald-400">
                        {p.career_totals.appearances}
                      </span>
                      <span className="ml-1 text-[11px] text-gray-400">trận</span>
                    </div>
                  </button>
                ))}
              </div>
            </section>

            {/* Longest Serving */}
            <section className="miner-card overflow-hidden rounded-2xl">
              <div className="flex items-center justify-between border-b border-white/10 bg-[#003399]/25 px-5 py-4">
                <div className="flex items-center gap-2.5">
                  <Clock className="h-5 w-5 text-[#D4AF37]" />
                  <div>
                    <h3 className="font-display text-xl font-extrabold text-white uppercase">
                      Gắn Bó Nhiều Mùa Giải Nhất
                    </h3>
                    <p className="text-[11px] text-blue-200">
                      Số mùa giải có dữ liệu ghi nhận tại CLB (V.League 2, V.League 1 &amp; Cúp)
                    </p>
                  </div>
                </div>
              </div>
              <div className="divide-y divide-white/5">
                {records.longestServing.map((p, idx) => (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => setSelectedPlayer(p)}
                    className="flex w-full items-center justify-between px-5 py-3 text-left transition hover:bg-white/[0.04]"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <span
                        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full font-mono-num text-xs font-extrabold ${
                          idx < 3
                            ? 'bg-[#D4AF37]/20 text-[#F3D97E] ring-1 ring-[#D4AF37]/40'
                            : 'bg-white/5 text-gray-400'
                        }`}
                      >
                        {idx + 1}
                      </span>
                      <PlayerAvatar
                        photoUrl={p.photo_url}
                        name={p.full_name}
                        fallbackText={p.position || 'TQN'}
                        size="sm"
                      />
                      <div className="min-w-0">
                        <p className="truncate text-sm font-bold text-white">{p.full_name}</p>
                        <p className="text-[11px] text-gray-400">{p.years_at_club}</p>
                      </div>
                    </div>
                    <div className="text-right shrink-0">
                      <span className="font-mono-num text-lg font-extrabold text-[#F3D97E]">
                        {p.career_totals.seasons_count}
                      </span>
                      <span className="ml-1 text-[11px] text-gray-400">mùa</span>
                    </div>
                  </button>
                ))}
              </div>
            </section>
          </div>

          <VerifiedBadge
            source={{
              verified: true,
              source_name: 'Flashscore.vn, VPF.vn, Transfermarkt & Wikipedia',
              source_url: 'https://www.transfermarkt.com/than-quang-ninh-fc/kader/verein/36046',
            }}
            note="Mọi bảng xếp hạng được tính tự động từ /src/data/players.json; dấu '+' thể hiện tổng tối thiểu trên các mùa đã có biên bản đầy đủ."
          />
        </div>
      )}

      {/* Profile Modals */}
      <PlayerProfileModal
        player={selectedPlayer}
        onClose={() => setSelectedPlayer(null)}
        onViewPlayerMatches={onFilterPlayerMatches}
      />
      <CoachProfileModal
        coach={selectedCoach}
        onClose={() => setSelectedCoach(null)}
      />
    </div>
  );
}

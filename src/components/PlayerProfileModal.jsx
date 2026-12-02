import React, { useEffect } from 'react';
import { X, Calendar, Globe, Hash, ArrowUpRight, Info, Ruler, AlertTriangle } from 'lucide-react';
import VerifiedBadge from './VerifiedBadge';
import PlayerAvatar from './PlayerAvatar';
import { POSITION_META, formatDateVi, formatNullableNum } from '../utils/vietnamese';

function StatCell({ value, highlight = false, suffix = '' }) {
  const isNull = value === null || value === undefined;
  return (
    <td
      className={`px-3.5 py-3 text-center font-mono-num text-sm ${
        isNull
          ? 'text-gray-600'
          : highlight
          ? 'font-extrabold text-[#F3D97E]'
          : 'font-semibold text-gray-200'
      }`}
      title={isNull ? 'Chưa có nguồn xác thực cho chỉ số này' : undefined}
    >
      {formatNullableNum(value, suffix)}
    </td>
  );
}

function formatTotalDisplay(val, cov, suffix = '') {
  const status = cov?.status || 'missing';
  if (status === 'missing') {
    return { text: '—', sub: 'Chưa có nguồn', cls: 'text-gray-600' };
  }
  if (status === 'partial') {
    if (val === null || val === undefined) {
      return {
        text: 'Chưa đủ',
        sub: `Chỉ rõ ${cov.known_rows}/${cov.total_rows} dòng`,
        cls: 'text-amber-300/80 text-xs font-semibold',
      };
    }
    return {
      text: `${Number(val).toLocaleString('vi-VN')}${suffix}+`,
      sub: `Ít nhất (${cov.known_rows}/${cov.total_rows} dòng)`,
      cls: 'text-amber-300',
    };
  }
  if (status === 'career_total_only') {
    return {
      text: `${Number(val).toLocaleString('vi-VN')}${suffix}`,
      sub: 'Tổng CLB (Wikipedia)',
      cls: 'text-emerald-300',
    };
  }
  return {
    text: `${Number(val).toLocaleString('vi-VN')}${suffix}`,
    sub: 'Đầy đủ 100%',
    cls: 'text-white',
  };
}

export default function PlayerProfileModal({ player, onClose, onViewPlayerMatches }) {
  useEffect(() => {
    if (!player) return undefined;
    const onKey = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [player, onClose]);

  if (!player) return null;

  const posMeta = POSITION_META[player.position] || {
    code: '—',
    label: 'Chưa rõ vị trí',
    badgeCls: 'bg-white/10 text-gray-300 ring-white/20',
  };
  const ct = player.career_totals || {};
  const cov = player.career_coverage || {};
  const hasGoalsOrCards = (ct.goals || 0) > 0 || (ct.red_cards || 0) > 0;
  const birthDisplay = formatDateVi(player.birth_date) || (player.birth_year ? `Năm ${player.birth_year}` : null);

  const summaryItems = [
    {
      label: 'Mùa giải',
      text: ct.seasons_count != null ? String(ct.seasons_count) : '—',
      sub: ct.seasons_count != null ? 'Có số liệu' : 'Giai đoạn cũ',
      cls: ct.seasons_count != null ? 'text-white' : 'text-gray-600',
    },
    { label: 'Trận ra sân', ...formatTotalDisplay(ct.appearances, cov.appearances) },
    {
      label: 'Bàn thắng',
      ...formatTotalDisplay(ct.goals, cov.goals),
    },
    { label: 'Kiến tạo', ...formatTotalDisplay(ct.assists, cov.assists) },
    { label: 'Thẻ vàng', ...formatTotalDisplay(ct.yellow_cards, cov.yellow_cards) },
    { label: 'Thẻ đỏ', ...formatTotalDisplay(ct.red_cards, cov.red_cards) },
  ];

  // Override goals color to gold when complete & >0
  if (cov.goals?.status === 'complete' && (ct.goals || 0) > 0) {
    summaryItems[2].cls = 'text-[#F3D97E]';
  }

  const footApps = formatTotalDisplay(ct.appearances, cov.appearances);
  const footGoals = formatTotalDisplay(ct.goals, cov.goals);
  const footAssists = formatTotalDisplay(ct.assists, cov.assists);
  const footYellows = formatTotalDisplay(ct.yellow_cards, cov.yellow_cards);
  const footReds = formatTotalDisplay(ct.red_cards, cov.red_cards);
  const footMins = formatTotalDisplay(ct.minutes_played, cov.minutes_played, "'");

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label={`Hồ sơ cầu thủ ${player.full_name}`}
    >
      <div
        className="relative max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-[#D4AF37]/35 bg-[#15171C] shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Top Bar */}
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-[#15171C]/95 px-6 py-4 backdrop-blur-md">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded bg-[#003399] px-2.5 py-0.5 text-xs font-bold tracking-wider text-white uppercase">
              Hồ sơ Cầu thủ
            </span>
            <span className={`rounded px-2 py-0.5 text-xs font-bold ring-1 ${posMeta.badgeCls}`}>
              {posMeta.code} • {posMeta.label}
            </span>
            <span className="rounded border border-white/10 bg-white/5 px-2.5 py-0.5 text-xs text-gray-300">
              {player.is_foreign ? 'Ngoại binh' : 'Nội binh'}
            </span>
            {player.era && (
              <span className="rounded border border-[#D4AF37]/30 bg-[#D4AF37]/10 px-2 py-0.5 font-mono-num text-[11px] font-semibold text-[#F3D97E]">
                {player.era}
              </span>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border border-white/10 bg-white/5 p-1.5 text-gray-300 transition hover:border-[#D4AF37]/50 hover:text-white"
            aria-label="Đóng hồ sơ cầu thủ"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Hero Profile Banner */}
        <div className="border-b border-white/10 bg-gradient-to-b from-[#003399]/30 via-[#15171C] to-[#15171C] p-6">
          <div className="flex flex-col gap-5 sm:flex-row sm:items-center">
            <PlayerAvatar
              photoUrl={player.photo_url}
              name={player.full_name}
              fallbackText={
                player.shirt_numbers?.length > 0
                  ? `#${player.shirt_numbers[player.shirt_numbers.length - 1]}`
                  : posMeta.code
              }
              size="lg"
              className="shadow-lg"
            />

            <div className="flex-1 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="font-display text-3xl font-extrabold tracking-wide text-white uppercase">
                  {player.full_name}
                </h3>
                {player.years_at_club && (
                  <span className="rounded-lg border border-[#D4AF37]/40 bg-[#D4AF37]/10 px-3 py-1 font-mono-num text-xs font-bold text-[#F3D97E]">
                    Gắn bó: {player.years_at_club}
                  </span>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-x-5 gap-y-1.5 text-xs text-gray-300">
                <span className="inline-flex items-center gap-1.5">
                  <Globe className="h-3.5 w-3.5 text-[#D4AF37]" />
                  <span>Quốc tịch: </span>
                  <strong className="text-white">{player.nationality}</strong>
                </span>
                {birthDisplay && (
                  <span className="inline-flex items-center gap-1.5">
                    <Calendar className="h-3.5 w-3.5 text-[#D4AF37]" />
                    <span>Ngày sinh: </span>
                    <strong className="font-mono-num text-white">{birthDisplay}</strong>
                  </span>
                )}
                {player.shirt_numbers && player.shirt_numbers.length > 0 && (
                  <span className="inline-flex items-center gap-1.5">
                    <Hash className="h-3.5 w-3.5 text-[#D4AF37]" />
                    <span>Số áo từng mặc: </span>
                    <strong className="font-mono-num text-[#F3D97E]">
                      {player.shirt_numbers.map((n) => `#${n}`).join(', ')}
                    </strong>
                  </span>
                )}
                {(player.height_cm || player.weight_kg) && (
                  <span className="inline-flex items-center gap-1.5">
                    <Ruler className="h-3.5 w-3.5 text-[#D4AF37]" />
                    <span>Thể hình: </span>
                    <strong className="font-mono-num text-white">
                      {[
                        player.height_cm ? `${player.height_cm} cm` : null,
                        player.weight_kg ? `${player.weight_kg} kg` : null,
                      ]
                        .filter(Boolean)
                        .join(' • ')}
                    </strong>
                  </span>
                )}
              </div>

              {player.bio_note && (
                <p className="pt-1 text-sm leading-relaxed text-gray-300">{player.bio_note}</p>
              )}
            </div>
          </div>

          {/* Honest Career Summary Strip */}
          <div className="mt-6 grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-6">
            {summaryItems.map((item) => (
              <div
                key={item.label}
                className="rounded-xl border border-white/10 bg-[#121212]/80 px-3 py-2.5 text-center"
              >
                <p className="text-[10px] font-semibold tracking-wider text-gray-400 uppercase">
                  {item.label}
                </p>
                <p className={`mt-1 font-mono-num text-xl font-extrabold ${item.cls}`}>
                  {item.text}
                </p>
                <p className="mt-0.5 text-[10px] text-gray-500">{item.sub}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Body: Season-by-Season Stats Table */}
        <div className="space-y-5 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h4 className="font-display text-lg font-bold tracking-wider text-white uppercase">
              Thống Kê Chi Tiết Từng Mùa Giải Tại CLB
            </h4>
            {hasGoalsOrCards && onViewPlayerMatches && (
              <button
                type="button"
                onClick={() => {
                  onClose();
                  onViewPlayerMatches(player.full_name.replace(/\s*\(\d{4}\)$/, '').replace(/\s*\([^)]+\)$/, ''));
                }}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[#D4AF37]/40 bg-[#003399]/30 px-3 py-1.5 text-xs font-semibold text-[#F3D97E] transition hover:bg-[#D4AF37] hover:text-[#121212]"
              >
                <span>Xem các trận ghi dấu ấn trong Kho Dữ liệu</span>
                <ArrowUpRight className="h-3.5 w-3.5" />
              </button>
            )}
          </div>

          {player.seasons_stats && player.seasons_stats.length > 0 ? (
            <div className="overflow-hidden rounded-xl border border-white/10 bg-[#121212]">
              <div className="overflow-x-auto">
                <table className="w-full border-collapse text-left text-sm">
                  <thead>
                    <tr className="border-b border-white/10 bg-[#1A1D24] text-[11px] font-bold tracking-wider text-gray-400 uppercase">
                      <th className="px-4 py-3">Mùa giải</th>
                      <th className="px-3.5 py-3">Giải đấu</th>
                      <th className="px-3.5 py-3 text-center">Ra sân</th>
                      <th className="px-3.5 py-3 text-center">Bàn thắng</th>
                      <th className="px-3.5 py-3 text-center">Kiến tạo</th>
                      <th className="px-3.5 py-3 text-center">Thẻ vàng</th>
                      <th className="px-3.5 py-3 text-center">Thẻ đỏ</th>
                      <th className="px-3.5 py-3 text-center">Phút thi đấu</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    {player.seasons_stats.map((row) => {
                      const compBadge =
                        row.competition === 'V.League 1'
                          ? 'bg-[#003399]/35 text-blue-200 ring-blue-400/30'
                          : row.competition === 'V.League 2'
                          ? 'bg-slate-600/30 text-slate-200 ring-slate-400/30'
                          : row.competition === 'Cúp Quốc gia'
                          ? 'bg-[#D4AF37]/20 text-[#F3D97E] ring-[#D4AF37]/40'
                          : row.competition === 'Siêu Cúp Quốc gia'
                          ? 'bg-amber-500/20 text-amber-200 ring-amber-400/40'
                          : 'bg-emerald-600/20 text-emerald-300 ring-emerald-400/35';
                      return (
                        <tr key={`${row.season}-${row.competition}`} className="hover:bg-white/[0.02]">
                          <td className="px-4 py-3 font-mono-num font-bold text-[#F3D97E]">
                            {row.season}
                          </td>
                          <td className="px-3.5 py-3 text-xs">
                            <span className={`inline-block rounded px-2 py-0.5 font-semibold ring-1 ${compBadge}`}>
                              {row.competition}
                            </span>
                          </td>
                          <StatCell value={row.appearances} />
                          <StatCell value={row.goals} highlight={(row.goals || 0) > 0} />
                          <StatCell value={row.assists} />
                          <StatCell value={row.yellow_cards} />
                          <StatCell value={row.red_cards} />
                          <StatCell value={row.minutes_played} suffix="'" />
                        </tr>
                      );
                    })}
                  </tbody>
                  <tfoot>
                    <tr className="border-t border-[#D4AF37]/30 bg-[#003399]/25 font-bold">
                      <td className="px-4 py-3 font-display text-sm tracking-wider text-white uppercase">
                        Tổng cộng
                      </td>
                      <td className="px-3.5 py-3 text-xs text-blue-200">
                        {ct.seasons_count} mùa giải
                      </td>
                      {[footApps, footGoals, footAssists, footYellows, footReds, footMins].map((f, i) => (
                        <td
                          key={i}
                          className={`px-3.5 py-3 text-center font-mono-num ${f.cls}`}
                          title={f.sub}
                        >
                          {f.text}
                        </td>
                      ))}
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>
          ) : (
            <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-[#121212] px-4 py-4 text-xs text-gray-300">
              <Info className="h-4 w-4 shrink-0 text-[#D4AF37]" />
              <span>
                Giai đoạn lịch sử trước kỷ nguyên số hóa V.League (1956–2013) chưa có bảng thống kê
                trận đấu chi tiết theo từng mùa từ nguồn trực tuyến.
              </span>
            </div>
          )}

          {/* Missing Data Transparency Box */}
          {player.missing_data_notes && player.missing_data_notes.length > 0 && (
            <div className="rounded-xl border border-amber-500/25 bg-amber-500/5 px-4 py-3 text-xs">
              <div className="mb-1.5 flex items-center gap-1.5 font-semibold text-amber-300">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                <span>Ghi chú các chỉ số chưa có nguồn lưu trữ (không cộng sai lệch):</span>
              </div>
              <ul className="list-disc space-y-1 pl-5 text-gray-300">
                {player.missing_data_notes.map((n, idx) => (
                  <li key={idx}>{n}</li>
                ))}
              </ul>
            </div>
          )}

          <VerifiedBadge
            source={player.source}
            note="Quy ước minh bạch: dấu “—” là chưa có nguồn; “Chưa đủ” là mới có số liệu 0 ở một vài mùa; dấu “+” (VD: 266'+) là tổng tối thiểu tính trên các mùa đã có biên bản đầy đủ."
          />
        </div>
      </div>
    </div>
  );
}

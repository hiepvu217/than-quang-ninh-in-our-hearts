import React, { useEffect } from 'react';
import { X, Trophy, Calendar, Globe, Award, AlertTriangle } from 'lucide-react';
import VerifiedBadge from './VerifiedBadge';
import PlayerAvatar from './PlayerAvatar';
import { formatDateVi } from '../utils/vietnamese';

const COMP_BADGE = {
  'V.League 1': 'bg-[#003399]/35 text-blue-200 ring-blue-400/30',
  'V.League 2': 'bg-slate-600/30 text-slate-200 ring-slate-400/30',
  'Cúp Quốc gia': 'bg-[#D4AF37]/20 text-[#F3D97E] ring-[#D4AF37]/40',
  'Siêu Cúp Quốc gia': 'bg-amber-500/20 text-amber-200 ring-amber-400/40',
  'AFC Cup': 'bg-emerald-600/20 text-emerald-300 ring-emerald-400/35',
};

export default function CoachProfileModal({ coach, onClose }) {
  useEffect(() => {
    if (!coach) return undefined;
    const onKey = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [coach, onClose]);

  if (!coach) return null;

  const total = coach.matches_managed || 0;
  const winPct = total > 0 ? Math.round((coach.wins / total) * 1000) / 10 : 0;
  const drawPct = total > 0 ? Math.round((coach.draws / total) * 1000) / 10 : 0;
  const lossPct = total > 0 ? Math.round((coach.losses / total) * 1000) / 10 : 0;
  const gd = (coach.goals_for || 0) - (coach.goals_against || 0);
  const birthDisplay =
    formatDateVi(coach.birth_date) || (coach.birth_year ? `Năm ${coach.birth_year}` : null);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label={`Hồ sơ HLV ${coach.full_name}`}
    >
      <div
        className="relative max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-[#D4AF37]/35 bg-[#15171C] shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Top Bar */}
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-[#15171C]/95 px-6 py-4 backdrop-blur-md">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded bg-[#003399] px-2.5 py-0.5 text-xs font-bold tracking-wider text-white uppercase">
              Hồ sơ Ban Huấn Luyện
            </span>
            <span
              className={`rounded px-2.5 py-0.5 text-xs font-bold ring-1 ${
                coach.role === 'HLV trưởng'
                  ? 'bg-[#D4AF37]/15 text-[#F3D97E] ring-[#D4AF37]/40'
                  : 'bg-amber-500/15 text-amber-300 ring-amber-400/40'
              }`}
            >
              {coach.role}
            </span>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border border-white/10 bg-white/5 p-1.5 text-gray-300 transition hover:border-[#D4AF37]/50 hover:text-white"
            aria-label="Đóng hồ sơ HLV"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Hero Header */}
        <div className="border-b border-white/10 bg-gradient-to-b from-[#003399]/35 via-[#15171C] to-[#15171C] p-6">
          <div className="flex flex-col gap-5 sm:flex-row sm:items-center">
            <PlayerAvatar
              photoUrl={coach.photo_url}
              name={coach.full_name}
              fallbackText="HLV"
              size="lg"
              className="shadow-lg"
            />
            <div className="flex-1 space-y-2.5">
              <h3 className="font-display text-3xl font-extrabold tracking-wide text-white uppercase">
                {coach.full_name}
              </h3>

              <div className="flex flex-wrap items-center gap-x-5 gap-y-1.5 text-xs text-gray-300">
                <span className="inline-flex items-center gap-1.5">
                  <Calendar className="h-3.5 w-3.5 text-[#D4AF37]" />
                  <span>Nhiệm kỳ: </span>
                  <strong className="font-mono-num text-[#F3D97E]">
                    {formatDateVi(coach.tenure_start)} → {formatDateVi(coach.tenure_end)}
                  </strong>
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <Globe className="h-3.5 w-3.5 text-[#D4AF37]" />
                  <span>Quốc tịch: </span>
                  <strong className="text-white">{coach.nationality}</strong>
                </span>
                {birthDisplay && (
                  <span className="inline-flex items-center gap-1.5">
                    <Calendar className="h-3.5 w-3.5 text-[#D4AF37]" />
                    <span>Sinh: </span>
                    <strong className="font-mono-num text-white">{birthDisplay}</strong>
                  </span>
                )}
              </div>

              {coach.bio_note && (
                <p className="pt-1 text-sm leading-relaxed text-gray-300">{coach.bio_note}</p>
              )}
            </div>
          </div>

          {/* Visual Win / Draw / Loss Ratio Bar */}
          <div className="mt-6 rounded-2xl border border-white/10 bg-[#121212]/90 p-4">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="font-semibold tracking-wider text-gray-300 uppercase">
                Tỷ lệ Thắng / Hòa / Thua mọi đấu trường chính thức ({total} trận)
              </span>
              <span className="font-mono-num text-sm font-extrabold text-[#F3D97E]">
                Tỷ lệ thắng: {winPct}%
              </span>
            </div>

            <div className="flex h-3.5 overflow-hidden rounded-full bg-white/10">
              <div
                style={{ width: `${winPct}%` }}
                className="bg-emerald-500 transition-all"
                title={`Thắng: ${coach.wins} (${winPct}%)`}
              />
              <div
                style={{ width: `${drawPct}%` }}
                className="bg-[#D4AF37] transition-all"
                title={`Hòa: ${coach.draws} (${drawPct}%)`}
              />
              <div
                style={{ width: `${lossPct}%` }}
                className="bg-rose-500 transition-all"
                title={`Thua: ${coach.losses} (${lossPct}%)`}
              />
            </div>

            <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-5">
              <div className="rounded-lg bg-white/[0.03] px-3 py-2 text-center">
                <p className="text-[10px] text-gray-400 uppercase">Thắng</p>
                <p className="font-mono-num text-lg font-extrabold text-emerald-400">
                  {coach.wins} <span className="text-xs font-normal">({winPct}%)</span>
                </p>
              </div>
              <div className="rounded-lg bg-white/[0.03] px-3 py-2 text-center">
                <p className="text-[10px] text-gray-400 uppercase">Hòa</p>
                <p className="font-mono-num text-lg font-extrabold text-[#F3D97E]">
                  {coach.draws} <span className="text-xs font-normal">({drawPct}%)</span>
                </p>
              </div>
              <div className="rounded-lg bg-white/[0.03] px-3 py-2 text-center">
                <p className="text-[10px] text-gray-400 uppercase">Thua</p>
                <p className="font-mono-num text-lg font-extrabold text-rose-400">
                  {coach.losses} <span className="text-xs font-normal">({lossPct}%)</span>
                </p>
              </div>
              <div className="rounded-lg bg-white/[0.03] px-3 py-2 text-center">
                <p className="text-[10px] text-gray-400 uppercase">Bàn thắng / Bại</p>
                <p className="font-mono-num text-lg font-extrabold text-blue-300">
                  {coach.goals_for}–{coach.goals_against}
                </p>
              </div>
              <div className="rounded-lg bg-white/[0.03] px-3 py-2 text-center">
                <p className="text-[10px] text-gray-400 uppercase">Hiệu số</p>
                <p className="font-mono-num text-lg font-extrabold text-white">
                  {gd > 0 ? `+${gd}` : gd}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Body: Honors + Season-by-Season Managed Table */}
        <div className="space-y-6 p-6">
          {coach.honors && coach.honors.length > 0 && (
            <div>
              <div className="mb-3 flex items-center gap-2">
                <Trophy className="h-4 w-4 text-[#D4AF37]" />
                <h4 className="font-display text-lg font-bold tracking-wider text-white uppercase">
                  Danh Hiệu &amp; Dấu Ấn Cùng CLB
                </h4>
              </div>
              <div className="grid gap-2 sm:grid-cols-2">
                {coach.honors.map((h, i) => (
                  <div
                    key={i}
                    className="flex items-center gap-2 rounded-xl border border-[#D4AF37]/25 bg-[#D4AF37]/5 px-3.5 py-2.5 text-xs font-medium text-gray-200"
                  >
                    <Award className="h-4 w-4 shrink-0 text-[#D4AF37]" />
                    <span>{h}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div>
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <h4 className="font-display text-lg font-bold tracking-wider text-white uppercase">
                Thành Tích Cầm Quân Theo Từng Mùa &amp; Giải Đấu
              </h4>
              {coach.stats_scope_note && (
                <span className="text-xs text-blue-200">{coach.stats_scope_note}</span>
              )}
            </div>
            <div className="overflow-hidden rounded-xl border border-white/10 bg-[#121212]">
              <div className="overflow-x-auto">
                <table className="w-full border-collapse text-left text-sm">
                  <thead>
                    <tr className="border-b border-white/10 bg-[#1A1D24] text-[11px] font-bold tracking-wider text-gray-400 uppercase">
                      <th className="px-4 py-3">Mùa giải</th>
                      <th className="px-3.5 py-3">Giải đấu</th>
                      <th className="px-3.5 py-3 text-center">Số trận</th>
                      <th className="px-3.5 py-3 text-center">Thắng</th>
                      <th className="px-3.5 py-3 text-center">Hòa</th>
                      <th className="px-3.5 py-3 text-center">Thua</th>
                      <th className="px-3.5 py-3 text-center">Tỷ lệ thắng</th>
                      <th className="px-3.5 py-3 text-center">BT – BB</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5 font-mono-num">
                    {(coach.seasons_stats || []).map((row) => (
                      <tr key={`${row.season}-${row.competition}`} className="hover:bg-white/[0.02]">
                        <td className="px-4 py-3 font-bold text-[#F3D97E]">{row.season}</td>
                        <td className="px-3.5 py-3 font-sans text-xs">
                          <span
                            className={`inline-block rounded px-2 py-0.5 font-semibold ring-1 ${
                              COMP_BADGE[row.competition] || 'bg-white/10 text-gray-300 ring-white/20'
                            }`}
                          >
                            {row.competition}
                          </span>
                        </td>
                        <td className="px-3.5 py-3 text-center font-semibold text-white">
                          {row.matches_managed}
                        </td>
                        <td className="px-3.5 py-3 text-center font-semibold text-emerald-400">
                          {row.wins}
                        </td>
                        <td className="px-3.5 py-3 text-center font-semibold text-[#F3D97E]">
                          {row.draws}
                        </td>
                        <td className="px-3.5 py-3 text-center font-semibold text-rose-400">
                          {row.losses}
                        </td>
                        <td className="px-3.5 py-3 text-center font-semibold text-blue-300">
                          {row.win_rate != null ? `${row.win_rate}%` : '—'}
                        </td>
                        <td className="px-3.5 py-3 text-center text-gray-200">
                          {row.goals_for}–{row.goals_against}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr className="border-t border-[#D4AF37]/30 bg-[#003399]/25 font-mono-num font-bold">
                      <td className="px-4 py-3 font-display text-sm tracking-wider text-white uppercase">
                        Tổng cộng
                      </td>
                      <td className="px-3.5 py-3 font-sans text-xs text-blue-200">Mọi giải chính thức</td>
                      <td className="px-3.5 py-3 text-center text-white">{coach.matches_managed}</td>
                      <td className="px-3.5 py-3 text-center text-emerald-400">{coach.wins}</td>
                      <td className="px-3.5 py-3 text-center text-[#F3D97E]">{coach.draws}</td>
                      <td className="px-3.5 py-3 text-center text-rose-400">{coach.losses}</td>
                      <td className="px-3.5 py-3 text-center text-[#F3D97E]">
                        {coach.win_rate != null ? `${coach.win_rate}%` : '—'}
                      </td>
                      <td className="px-3.5 py-3 text-center text-white">
                        {coach.goals_for}–{coach.goals_against}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>
          </div>

          {coach.missing_data_notes && coach.missing_data_notes.length > 0 && (
            <div className="rounded-xl border border-amber-500/25 bg-amber-500/5 px-4 py-3 text-xs">
              <div className="mb-1.5 flex items-center gap-1.5 font-semibold text-amber-300">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                <span>Ghi chú phạm vi dữ liệu &amp; thông tin còn thiếu:</span>
              </div>
              <ul className="list-disc space-y-1 pl-5 text-gray-300">
                {coach.missing_data_notes.map((n, i) => (
                  <li key={i}>{n}</li>
                ))}
              </ul>
            </div>
          )}

          <VerifiedBadge
            source={coach.source}
            note="Toàn bộ 357 trận chính thức (2008–2021) từ Kho Dữ liệu được đối chiếu theo mốc ngày bổ nhiệm và kết thúc nhiệm kỳ xác thực."
          />
        </div>
      </div>
    </div>
  );
}

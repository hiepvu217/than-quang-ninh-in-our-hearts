import React, { useEffect } from 'react';
import {
  X,
  Calendar,
  MapPin,
  ShieldCheck,
  ExternalLink,
  UserCheck,
  Users,
  AlertCircle,
  Award,
  Flag,
} from 'lucide-react';

function EventBadge({ type }) {
  if (type === 'red_card') {
    return (
      <span className="inline-flex items-center gap-1 rounded bg-red-600/20 px-1.5 py-0.5 text-[11px] font-semibold text-red-400 ring-1 ring-red-500/40">
        <span className="inline-block h-3 w-2 rounded-[1px] bg-red-500" />
        Thẻ đỏ
      </span>
    );
  }
  if (type === 'penalty') {
    return (
      <span className="inline-flex items-center gap-1 rounded bg-[#D4AF37]/15 px-1.5 py-0.5 text-[11px] font-semibold text-[#F3D97E] ring-1 ring-[#D4AF37]/40">
        ⚽ Phạt đền
      </span>
    );
  }
  if (type === 'own_goal') {
    return (
      <span className="inline-flex items-center gap-1 rounded bg-amber-500/15 px-1.5 py-0.5 text-[11px] font-semibold text-amber-300 ring-1 ring-amber-400/40">
        ⚽ Phản lưới
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded bg-[#003399]/35 px-1.5 py-0.5 text-[11px] font-semibold text-blue-200 ring-1 ring-blue-400/30">
      ⚽ Bàn thắng
    </span>
  );
}

export default function MatchCenterModal({ match, onClose }) {
  useEffect(() => {
    if (!match) return undefined;
    const onKey = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [match, onClose]);

  if (!match) return null;

  const homeTeam = match.is_home ? 'Than Quảng Ninh' : match.opponent;
  const awayTeam = match.is_home ? match.opponent : 'Than Quảng Ninh';
  const homeScore = match.is_home ? match.score_tqn : match.score_opp;
  const awayScore = match.is_home ? match.score_opp : match.score_tqn;

  // Only include metadata entries that are truly present (automatically hide all null values!)
  const metaItems = [
    match.date_display
      ? { icon: Calendar, label: 'Ngày thi đấu', value: match.date_display }
      : null,
    match.stadium ? { icon: MapPin, label: 'Sân vận động', value: match.stadium } : null,
    match.attendance != null
      ? {
          icon: Users,
          label: 'Khán giả',
          value: match.attendance.toLocaleString('vi-VN'),
        }
      : null,
    match.referee ? { icon: UserCheck, label: 'Trọng tài', value: match.referee } : null,
    match.halftime_score
      ? { icon: Flag, label: 'Hiệp 1 (TQN - ĐT)', value: match.halftime_score }
      : null,
    match.penalty_score
      ? { icon: Award, label: 'Luân lưu', value: match.penalty_score }
      : null,
  ].filter(Boolean);

  // Filter non-null stats entries if match.stats object ever exists
  const nonNullStats =
    match.stats && typeof match.stats === 'object'
      ? Object.entries(match.stats).filter(
          ([, val]) => val !== null && val !== undefined && val !== ''
        )
      : [];

  const resultBadge =
    match.result === 'W'
      ? { text: 'CHIẾN THẮNG', cls: 'bg-emerald-500/15 text-emerald-300 ring-emerald-400/40' }
      : match.result === 'D'
      ? { text: 'HÒA', cls: 'bg-[#D4AF37]/15 text-[#F3D97E] ring-[#D4AF37]/40' }
      : { text: 'THẤT BẠI', cls: 'bg-rose-500/15 text-rose-300 ring-rose-400/40' };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label={`Match Center: ${homeTeam} vs ${awayTeam}`}
    >
      <div
        className="relative max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl border border-[#D4AF37]/30 bg-[#15171C] shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Top Bar */}
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-[#15171C]/95 px-6 py-4 backdrop-blur-md">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded bg-[#003399] px-2.5 py-0.5 text-xs font-bold tracking-wide text-white uppercase">
              {match.competition} {match.season}
            </span>
            {match.round && (
              <span className="rounded border border-white/10 bg-white/5 px-2.5 py-0.5 text-xs font-medium text-gray-300">
                {match.round}
              </span>
            )}
            <span
              className={`rounded px-2 py-0.5 text-[11px] font-bold tracking-wider ring-1 ${resultBadge.cls}`}
            >
              {resultBadge.text}
            </span>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border border-white/10 bg-white/5 p-1.5 text-gray-300 transition hover:border-[#D4AF37]/50 hover:text-white"
            aria-label="Đóng Match Center"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Scoreboard Hero */}
        <div className="relative overflow-hidden border-b border-white/10 bg-gradient-to-b from-[#003399]/30 via-[#15171C] to-[#15171C] px-6 py-8">
          <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-4 text-center">
            <div className="flex flex-col items-center sm:items-end sm:text-right">
              <span className="mb-1 text-[10px] font-semibold tracking-widest text-gray-400 uppercase">
                Chủ nhà
              </span>
              <h3
                className={`font-display text-xl font-extrabold tracking-wide uppercase sm:text-2xl ${
                  match.is_home ? 'text-[#F3D97E]' : 'text-white'
                }`}
              >
                {homeTeam}
              </h3>
            </div>

            <div className="flex flex-col items-center">
              <div className="flex items-center gap-3 rounded-xl border border-[#D4AF37]/40 bg-[#121212]/90 px-5 py-2.5 shadow-inner">
                <span
                  className={`font-mono-num text-3xl font-extrabold sm:text-4xl ${
                    match.is_home ? 'text-[#F3D97E]' : 'text-white'
                  }`}
                >
                  {homeScore}
                </span>
                <span className="font-mono-num text-xl text-gray-500">–</span>
                <span
                  className={`font-mono-num text-3xl font-extrabold sm:text-4xl ${
                    !match.is_home ? 'text-[#F3D97E]' : 'text-white'
                  }`}
                >
                  {awayScore}
                </span>
              </div>
              <span className="mt-2 text-[11px] font-medium tracking-wider text-gray-400 uppercase">
                Kết thúc
              </span>
            </div>

            <div className="flex flex-col items-center sm:items-start sm:text-left">
              <span className="mb-1 text-[10px] font-semibold tracking-widest text-gray-400 uppercase">
                Đội khách
              </span>
              <h3
                className={`font-display text-xl font-extrabold tracking-wide uppercase sm:text-2xl ${
                  !match.is_home ? 'text-[#F3D97E]' : 'text-white'
                }`}
              >
                {awayTeam}
              </h3>
            </div>
          </div>

          {/* Non-null metadata pills ONLY */}
          {metaItems.length > 0 && (
            <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
              {metaItems.map(({ icon: Icon, label, value }) => (
                <div
                  key={label}
                  className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-[#121212]/70 px-3 py-1 text-xs text-gray-300"
                >
                  <Icon className="h-3.5 w-3.5 text-[#D4AF37]" />
                  <span className="text-gray-400">{label}:</span>
                  <span className="font-medium text-white">{value}</span>
                </div>
              ))}
            </div>
          )}

          {/* Optional historical note (only rendered if non-null) */}
          {match.note && (
            <div className="mt-4 flex items-start gap-2 rounded-xl border border-amber-500/30 bg-amber-500/10 px-4 py-2.5 text-xs text-amber-200">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
              <span>{match.note}</span>
            </div>
          )}
        </div>

        {/* Body: Match Events Timeline */}
        <div className="space-y-6 p-6">
          <div>
            <div className="mb-4 flex items-center justify-between">
              <h4 className="font-display text-lg font-bold tracking-wider text-white uppercase">
                Diễn biến chính (Bàn thắng &amp; Thẻ đỏ)
              </h4>
              <span className="font-mono-num text-xs text-gray-400">
                {match.events?.length || 0} sự kiện ghi nhận
              </span>
            </div>

            {match.events && match.events.length > 0 ? (
              <div className="space-y-2.5">
                {match.events.map((ev, idx) => {
                  const isHomeSide = (ev.team === 'TQN') === match.is_home;
                  const isTqnEvent = ev.team === 'TQN';
                  return (
                    <div
                      key={`${ev.minute}-${ev.player_name}-${idx}`}
                      className={`grid grid-cols-[1fr_auto_1fr] items-center gap-3 rounded-xl border px-3.5 py-2.5 ${
                        isTqnEvent
                          ? 'border-[#003399]/50 bg-[#003399]/15'
                          : 'border-white/5 bg-white/[0.02]'
                      }`}
                    >
                      {/* Home team column */}
                      <div className="text-right">
                        {isHomeSide && (
                          <div className="flex flex-col items-end gap-1">
                            <span
                              className={`text-sm font-semibold ${
                                isTqnEvent ? 'text-[#F3D97E]' : 'text-gray-100'
                              }`}
                            >
                              {ev.player_name}
                            </span>
                            <div className="flex flex-wrap items-center justify-end gap-1.5">
                              {ev.assist_by && (
                                <span className="text-[11px] text-gray-400">
                                  Kiến tạo: {ev.assist_by}
                                </span>
                              )}
                              <EventBadge type={ev.type} />
                            </div>
                          </div>
                        )}
                      </div>

                      {/* Minute center badge */}
                      <div className="flex h-9 min-w-[3.2rem] items-center justify-center rounded-lg border border-[#D4AF37]/35 bg-[#121212] px-2 font-mono-num text-xs font-bold text-[#F3D97E]">
                        {ev.minute_display || (ev.minute != null ? `${ev.minute}'` : '—')}
                      </div>

                      {/* Away team column */}
                      <div className="text-left">
                        {!isHomeSide && (
                          <div className="flex flex-col items-start gap-1">
                            <span
                              className={`text-sm font-semibold ${
                                isTqnEvent ? 'text-[#F3D97E]' : 'text-gray-100'
                              }`}
                            >
                              {ev.player_name}
                            </span>
                            <div className="flex flex-wrap items-center gap-1.5">
                              <EventBadge type={ev.type} />
                              {ev.assist_by && (
                                <span className="text-[11px] text-gray-400">
                                  Kiến tạo: {ev.assist_by}
                                </span>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="rounded-xl border border-white/10 bg-[#121212]/60 p-5 text-center text-sm text-gray-400">
                Trận đấu không ghi nhận bàn thắng hay thẻ đỏ nào trên bảng tổng hợp nguồn gốc.
              </div>
            )}
          </div>

          {/* Detailed Stats Section: STRICTLY rendered ONLY if nonNullStats has real verified items */}
          {nonNullStats.length > 0 && (
            <div>
              <h4 className="mb-3 font-display text-lg font-bold tracking-wider text-white uppercase">
                Thông số chuyên môn
              </h4>
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                {nonNullStats.map(([key, val]) => (
                  <div
                    key={key}
                    className="flex items-center justify-between rounded-lg border border-white/10 bg-[#121212] px-3.5 py-2 text-sm"
                  >
                    <span className="text-gray-400">{key}</span>
                    <span className="font-mono-num font-semibold text-white">{String(val)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Source Verification Footer */}
          {match.source && (
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-emerald-500/20 bg-emerald-500/5 px-4 py-3 text-xs">
              <div className="flex items-center gap-2 text-emerald-300">
                <ShieldCheck className="h-4 w-4 shrink-0" />
                <span>
                  Dữ liệu xác thực 100% từ <strong>{match.source.source_name}</strong>
                  {match.source.last_checked ? ` • Kiểm chứng ngày ${match.source.last_checked}` : ''}
                </span>
              </div>
              {match.source.source_url && (
                <a
                  href={match.source.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-semibold text-[#F3D97E] underline-offset-2 hover:underline"
                >
                  Xem nguồn gốc
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

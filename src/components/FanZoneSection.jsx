import React, { useState } from 'react';
import {
  Radio,
  Play,
  Film,
  ExternalLink,
  Music,
  Sparkles,
  FileSpreadsheet,
  ShieldCheck,
  Info,
} from 'lucide-react';
import { FANZONE_SONGS, FANZONE_VIDEOS } from '../data/fanzone';
import { ALL_COMPETITION_MATCHES } from '../data/seasons';

function YouTubePlayerBox({ youtubeId, title }) {
  const [activated, setActivated] = useState(false);

  if (!youtubeId) return null;

  if (activated) {
    return (
      <div className="relative aspect-video w-full overflow-hidden rounded-xl border border-[#D4AF37]/40 bg-black">
        <iframe
          src={`https://www.youtube.com/embed/${youtubeId}?autoplay=1&rel=0`}
          title={title}
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
          allowFullScreen
          className="h-full w-full"
        />
      </div>
    );
  }

  return (
    <button
      type="button"
      onClick={() => setActivated(true)}
      className="group relative aspect-video w-full overflow-hidden rounded-xl border border-white/10 bg-[#0D1017] text-left focus:outline-none focus:ring-2 focus:ring-[#D4AF37]"
      aria-label={`Phát video: ${title}`}
    >
      <img
        src={`https://i.ytimg.com/vi/${youtubeId}/hqdefault.jpg`}
        alt={title}
        loading="lazy"
        className="h-full w-full object-cover opacity-80 transition duration-300 group-hover:scale-105 group-hover:opacity-100"
      />
      <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/25 to-transparent" />
      <div className="absolute inset-0 flex items-center justify-center">
        <span className="flex h-14 w-14 items-center justify-center rounded-full bg-red-600/95 text-white shadow-xl ring-4 ring-white/20 transition group-hover:scale-110 group-hover:bg-red-600">
          <Play className="ml-0.5 h-6 w-6 fill-current" />
        </span>
      </div>
      <span className="absolute bottom-2.5 left-3 rounded bg-black/75 px-2 py-0.5 text-[10px] font-semibold text-gray-200">
        Nhấn để phát trực tiếp
      </span>
    </button>
  );
}

export default function FanZoneSection({ onSelectMatch }) {
  const [categoryFilter, setCategoryFilter] = useState('Tất cả');

  const categories = ['Tất cả', ...Array.from(new Set(FANZONE_VIDEOS.map((v) => v.category)))];
  const visibleVideos =
    categoryFilter === 'Tất cả'
      ? FANZONE_VIDEOS
      : FANZONE_VIDEOS.filter((v) => v.category === categoryFilter);

  const findLinkedMatch = (vid) => {
    if (!vid.matchDate) return null;
    return ALL_COMPETITION_MATCHES.find(
      (m) =>
        m.date === vid.matchDate &&
        (!vid.matchComp || m.competition === vid.matchComp)
    );
  };

  return (
    <div className="space-y-12">
      {/* Header */}
      <div className="rounded-3xl border border-white/10 bg-gradient-to-r from-[#003399]/35 via-[#16181D] to-[#121212] p-6 sm:p-8">
        <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300">
          <ShieldCheck className="h-3.5 w-3.5" />
          <span>Tư liệu âm nhạc &amp; video thật 100% đã xác thực qua YouTube</span>
        </div>
        <h2 className="mt-3 font-display text-3xl font-extrabold tracking-wide text-white uppercase sm:text-4xl">
          Góc Khán Đài — Nhạc Truyền Thống &amp; Video Kinh Điển
        </h2>
        <p className="mt-2 max-w-3xl text-sm text-gray-300">
          Lắng nghe lại những giai điệu truyền thống gắn bó với Hội CĐV Bóng đá Quảng Ninh và sống
          lại các khoảnh khắc lịch sử tại Chảo lửa Cẩm Phả, Hàng Đẫy và đấu trường AFC Cup.
        </p>
      </div>

      {/* SECTION 1: REAL TRADITIONAL SONGS OF FANS & MINING REGION */}
      <section aria-label="Nhạc truyền thống Hội CĐV & Vùng Mỏ">
        <div className="mb-5 flex flex-wrap items-end justify-between gap-2">
          <div className="flex items-center gap-2">
            <Music className="h-5 w-5 text-[#D4AF37]" />
            <h3 className="font-display text-2xl font-extrabold tracking-wide text-white uppercase">
              Nhạc Truyền Thống Hội CĐV &amp; Vùng Mỏ
            </h3>
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs text-gray-400">
            <Radio className="h-3.5 w-3.5 text-[#D4AF37]" />
            <span>Nhấn nút phát để nghe trực tiếp từ YouTube</span>
          </span>
        </div>

        <div className="grid gap-5 lg:grid-cols-3">
          {FANZONE_SONGS.map((song) => (
            <article
              key={song.id}
              className="miner-card flex flex-col justify-between rounded-2xl p-5"
            >
              <div className="space-y-3.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="rounded-full border border-[#D4AF37]/35 bg-[#D4AF37]/10 px-2.5 py-0.5 text-[10px] font-bold tracking-wider text-[#F3D97E] uppercase">
                    {song.badge}
                  </span>
                  <span className="text-[11px] text-gray-400">{song.channelName}</span>
                </div>

                <YouTubePlayerBox youtubeId={song.youtubeId} title={song.oembedTitle || song.title} />

                <div>
                  <h4 className="font-display text-xl font-bold text-white uppercase">
                    {song.title}
                  </h4>
                  <p className="mt-0.5 text-xs font-medium text-blue-300">
                    Sáng tác: {song.author} • Thể hiện: {song.performer}
                  </p>
                  <p className="mt-2 text-xs leading-relaxed text-gray-300">
                    {song.description}
                  </p>
                </div>
              </div>

              <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-white/10 pt-3.5">
                <a
                  href={song.watchUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-[#003399] px-3.5 py-2 text-xs font-semibold text-white ring-1 ring-[#D4AF37]/40 transition hover:bg-[#0040BF]"
                >
                  <span>Mở trên YouTube</span>
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
                {song.altWatchUrl && (
                  <a
                    href={song.altWatchUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 rounded-xl border border-white/10 bg-[#121212] px-3 py-2 text-xs font-medium text-gray-300 transition hover:border-[#D4AF37]/50 hover:text-[#F3D97E]"
                  >
                    <span>Bản khác</span>
                    <ExternalLink className="h-3 w-3" />
                  </a>
                )}
              </div>
            </article>
          ))}
        </div>
      </section>

      {/* SECTION 2: VERIFIED MATCH & STADIUM VIDEO ARCHIVE */}
      <section aria-label="Kho Video Trận đấu Kinh điển">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Film className="h-5 w-5 text-[#D4AF37]" />
            <h3 className="font-display text-2xl font-extrabold tracking-wide text-white uppercase">
              Kho Video Trận Đấu Đáng Nhớ &amp; Khán Đài ({visibleVideos.length})
            </h3>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategoryFilter(cat)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  categoryFilter === cat
                    ? 'bg-[#003399] text-[#F3D97E] ring-1 ring-[#D4AF37]/60'
                    : 'border border-white/10 bg-[#16181D] text-gray-300 hover:border-[#D4AF37]/40'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {visibleVideos.map((vid) => {
            const linkedMatch = findLinkedMatch(vid);
            const fallbackSearchUrl = `https://www.youtube.com/results?search_query=${encodeURIComponent(
              vid.youtubeSearchQuery
            )}`;

            return (
              <article
                key={vid.id}
                className="miner-card flex flex-col justify-between overflow-hidden rounded-2xl p-5"
              >
                <div className="space-y-3.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded bg-[#121212] px-2.5 py-0.5 text-[10px] font-bold tracking-wider text-[#F3D97E] uppercase ring-1 ring-[#D4AF37]/30">
                      {vid.category}
                    </span>
                    <span className="font-mono-num text-xs font-bold text-blue-300">
                      {vid.year} • {vid.venue}
                    </span>
                  </div>

                  {vid.youtubeId ? (
                    <YouTubePlayerBox youtubeId={vid.youtubeId} title={vid.oembedTitle || vid.title} />
                  ) : (
                    <div className="flex aspect-video w-full flex-col items-center justify-center rounded-xl border border-dashed border-white/15 bg-[#121212]/90 p-4 text-center">
                      <Info className="mb-2 h-6 w-6 text-[#D4AF37]" />
                      <p className="text-xs font-medium text-gray-300">
                        {vid.missingVideoReason || 'Chưa có video nhúng xác thực.'}
                      </p>
                    </div>
                  )}

                  <div>
                    <h4 className="font-display text-lg font-bold text-white uppercase">
                      {vid.title}
                    </h4>
                    {vid.channelName && (
                      <p className="mt-0.5 flex items-center gap-1 text-[11px] text-emerald-300">
                        <Sparkles className="h-3 w-3" />
                        <span>Kênh: {vid.channelName}</span>
                      </p>
                    )}
                    <p className="mt-2 text-xs leading-relaxed text-gray-300">
                      {vid.description}
                    </p>
                  </div>
                </div>

                <div className="mt-5 flex flex-wrap items-center gap-2 border-t border-white/10 pt-3.5">
                  <a
                    href={vid.watchUrl || fallbackSearchUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-red-600/90 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-red-600"
                  >
                    <Play className="h-3.5 w-3.5 fill-current" />
                    <span>{vid.watchUrl ? 'Xem trên YouTube' : 'Tìm trên YouTube'}</span>
                    <ExternalLink className="h-3 w-3" />
                  </a>

                  {linkedMatch && (
                    <button
                      type="button"
                      onClick={() => onSelectMatch(linkedMatch)}
                      className="inline-flex items-center gap-1 rounded-xl border border-[#D4AF37]/40 bg-[#121212] px-3 py-2 text-xs font-semibold text-[#F3D97E] transition hover:bg-[#D4AF37] hover:text-[#121212]"
                      title="Xem dữ liệu thật trận đấu này trong Match Center"
                    >
                      <FileSpreadsheet className="h-3.5 w-3.5" />
                      <span>Match Center</span>
                    </button>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      </section>
    </div>
  );
}

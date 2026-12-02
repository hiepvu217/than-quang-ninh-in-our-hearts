/**
 * Strip Vietnamese diacritics for smooth accent-insensitive search.
 * Example: "Nguyễn Hải Huy" -> "nguyen hai huy"
 */
export function normalizeViSearch(str) {
  if (!str) return '';
  return String(str)
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase()
    .trim();
}

export function formatDateVi(isoDate) {
  if (!isoDate) return null;
  const parts = String(isoDate).split('-');
  if (parts.length === 3) {
    return `${parts[2]}/${parts[1]}/${parts[0]}`;
  }
  return isoDate;
}

export const POSITION_META = {
  GK: {
    code: 'GK',
    label: 'Thủ môn',
    badgeCls: 'bg-amber-500/15 text-amber-300 ring-amber-400/40',
  },
  DF: {
    code: 'DF',
    label: 'Hậu vệ',
    badgeCls: 'bg-sky-500/15 text-sky-300 ring-sky-400/40',
  },
  MF: {
    code: 'MF',
    label: 'Tiền vệ',
    badgeCls: 'bg-emerald-500/15 text-emerald-300 ring-emerald-400/40',
  },
  FW: {
    code: 'FW',
    label: 'Tiền đạo',
    badgeCls: 'bg-rose-500/15 text-rose-300 ring-rose-400/40',
  },
};

export function formatNullableNum(val, suffix = '') {
  if (val === null || val === undefined) return '—';
  return `${Number(val).toLocaleString('vi-VN')}${suffix}`;
}

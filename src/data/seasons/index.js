import s2014 from './2014.json';
import s2015 from './2015.json';
import s2016 from './2016.json';
import s2017 from './2017.json';
import s2018 from './2018.json';
import s2019 from './2019.json';
import s2020 from './2020.json';
import s2021 from './2021.json';

import vleague2 from '../competitions/vleague2.json';
import nationalCup from '../competitions/national_cup.json';
import superCup from '../competitions/super_cup.json';
import afcCup from '../competitions/afc_cup.json';
import friendlies from '../competitions/friendlies.json';

export const SEASONS_BY_YEAR = {
  2014: s2014,
  2015: s2015,
  2016: s2016,
  2017: s2017,
  2018: s2018,
  2019: s2019,
  2020: s2020,
  2021: s2021,
};

export const SEASON_YEARS = [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021];

export const VLEAGUE1_MATCHES = SEASON_YEARS.flatMap((yr) => SEASONS_BY_YEAR[yr]).sort((a, b) =>
  (b.date || '').localeCompare(a.date || '')
);

export const VLEAGUE2_MATCHES = vleague2;
export const NATIONAL_CUP_MATCHES = nationalCup;
export const SUPER_CUP_MATCHES = superCup;
export const AFC_CUP_MATCHES = afcCup;
export const FRIENDLIES_MATCHES = friendlies;

// Complete unified archive of ALL competitions (363 verified matches, 2008-2021)
export const ALL_COMPETITION_MATCHES = [
  ...VLEAGUE1_MATCHES,
  ...VLEAGUE2_MATCHES,
  ...NATIONAL_CUP_MATCHES,
  ...SUPER_CUP_MATCHES,
  ...AFC_CUP_MATCHES,
  ...FRIENDLIES_MATCHES,
].sort((a, b) => (b.date || '').localeCompare(a.date || ''));

// Keep ALL_MATCHES pointing to V.League 1 (2014-2021) for backwards-compatible V.League 1 stats
export const ALL_MATCHES = VLEAGUE1_MATCHES;

export const COMPETITIONS_CATALOG = [
  {
    id: 'V.League 1',
    shortLabel: 'V.League 1',
    years: '2014 – 2021',
    description: 'Giải Vô địch Quốc gia • Hạng đấu cao nhất Việt Nam (HCĐ 2019)',
    accent: 'blue',
    matches: VLEAGUE1_MATCHES,
  },
  {
    id: 'V.League 2',
    shortLabel: 'V.League 2',
    years: '2008 – 2013',
    description: 'Giải Hạng Nhất Quốc gia • Á quân 2010 & 2013 (Thăng hạng V.League 1)',
    accent: 'slate',
    matches: VLEAGUE2_MATCHES,
  },
  {
    id: 'Cúp Quốc gia',
    shortLabel: 'Cúp Quốc gia',
    years: '2011 – 2020',
    description: 'Cúp Quốc gia Việt Nam • Vô địch lịch sử 2016 & Hạng Ba 2020',
    accent: 'gold',
    matches: NATIONAL_CUP_MATCHES,
  },
  {
    id: 'Siêu Cúp Quốc gia',
    shortLabel: 'Siêu Cúp QG',
    years: '2016',
    description: 'Siêu Cúp Quốc gia 2016 • Vô địch (hòa Hà Nội FC 3–3, thắng luân lưu 4–2)',
    accent: 'gold',
    matches: SUPER_CUP_MATCHES,
  },
  {
    id: 'AFC Cup',
    shortLabel: 'AFC Cup',
    years: '2017 & 2020',
    description: 'Đấu trường châu Á AFC Cup • Đại diện Việt Nam tại bảng H (2017) & bảng G (2020)',
    accent: 'emerald',
    matches: AFC_CUP_MATCHES,
  },
  {
    id: 'Giao hữu CLB',
    shortLabel: 'Giao hữu CLB',
    years: '2019 – 2020',
    description: 'Các trận giao hữu tiền mùa giải được ghi nhận trên Flashscore.vn',
    accent: 'purple',
    matches: FRIENDLIES_MATCHES,
  },
];

export const ALL_OPPONENTS = Array.from(
  new Set(ALL_COMPETITION_MATCHES.map((m) => m.opponent))
).sort((a, b) => a.localeCompare(b, 'vi'));

export function computeRecord(matches) {
  let played = matches.length;
  let wins = 0;
  let draws = 0;
  let losses = 0;
  let goalsFor = 0;
  let goalsAgainst = 0;
  let totalEvents = 0;
  let cleanSheets = 0;

  for (const m of matches) {
    if (m.result === 'W') wins += 1;
    else if (m.result === 'D') draws += 1;
    else if (m.result === 'L') losses += 1;
    goalsFor += m.score_tqn || 0;
    goalsAgainst += m.score_opp || 0;
    if (m.score_opp === 0) cleanSheets += 1;
    totalEvents += (m.events || []).length;
  }

  return {
    played,
    wins,
    draws,
    losses,
    goalsFor,
    goalsAgainst,
    goalDiff: goalsFor - goalsAgainst,
    points: wins * 3 + draws,
    winRate: played > 0 ? Math.round((wins / played) * 100) : 0,
    cleanSheets,
    totalEvents,
  };
}

export function computeTqnScorers(matches = VLEAGUE1_MATCHES) {
  const map = new Map();

  for (const m of matches) {
    for (const ev of m.events || []) {
      if (ev.team !== 'TQN') continue;
      if (!ev.player_name) continue;
      if (ev.type === 'own_goal') continue;

      if (!map.has(ev.player_name)) {
        map.set(ev.player_name, {
          name: ev.player_name,
          goals: 0,
          penalties: 0,
          redCards: 0,
          seasons: new Set(),
          matchIds: new Set(),
        });
      }
      const entry = map.get(ev.player_name);
      if (ev.type === 'goal' || ev.type === 'penalty') {
        entry.goals += 1;
        if (ev.type === 'penalty') entry.penalties += 1;
        entry.seasons.add(m.season);
        entry.matchIds.add(m.id);
      } else if (ev.type === 'red_card') {
        entry.redCards += 1;
        entry.seasons.add(m.season);
      }
    }
  }

  return Array.from(map.values())
    .map((item) => ({
      ...item,
      seasons: Array.from(item.seasons).sort((a, b) => a - b),
      matchCount: item.matchIds.size,
    }))
    .sort((a, b) => b.goals - a.goals || a.name.localeCompare(b.name, 'vi'));
}

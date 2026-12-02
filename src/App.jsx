import React, { useState } from 'react';
import Navbar from './components/Navbar';
import HomeAndTrophies from './components/HomeAndTrophies';
import TimelineSection from './components/TimelineSection';
import MatchArchive from './components/MatchArchive';
import LegendsSection from './components/LegendsSection';
import FanZoneSection from './components/FanZoneSection';
import MatchCenterModal from './components/MatchCenterModal';
import ClubCrest from './components/ClubCrest';

export default function App() {
  const [activeTab, setActiveTab] = useState('home');
  const [selectedMatch, setSelectedMatch] = useState(null);

  // Match Archive filter state lifted up so other sections can deep-link cleanly
  const [selectedCompetition, setSelectedCompetition] = useState('all');
  const [selectedSeason, setSelectedSeason] = useState('all');
  const [selectedOpponent, setSelectedOpponent] = useState('all');
  const [venueFilter, setVenueFilter] = useState('all');
  const [resultFilter, setResultFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');

  const resetFilters = () => {
    setSelectedCompetition('all');
    setSelectedSeason('all');
    setSelectedOpponent('all');
    setVenueFilter('all');
    setResultFilter('all');
    setSearchQuery('');
  };

  const handleJumpToSeason = (year) => {
    resetFilters();
    setSelectedCompetition('V.League 1');
    setSelectedSeason(String(year));
    setActiveTab('matches');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleJumpToCompetition = (compId) => {
    resetFilters();
    setSelectedCompetition(compId);
    setActiveTab('matches');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleFilterPlayerMatches = (playerName) => {
    resetFilters();
    setSearchQuery(playerName);
    setActiveTab('matches');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="flex min-h-screen flex-col">
      <Navbar activeTab={activeTab} onSelectTab={setActiveTab} />

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
        {activeTab === 'home' && (
          <HomeAndTrophies
            onNavigate={setActiveTab}
            onJumpToSeason={handleJumpToSeason}
            onJumpToCompetition={handleJumpToCompetition}
            onSelectMatch={setSelectedMatch}
          />
        )}

        {activeTab === 'timeline' && <TimelineSection />}

        {activeTab === 'matches' && (
          <MatchArchive
            selectedCompetition={selectedCompetition}
            onChangeCompetition={setSelectedCompetition}
            selectedSeason={selectedSeason}
            onChangeSeason={setSelectedSeason}
            selectedOpponent={selectedOpponent}
            onChangeOpponent={setSelectedOpponent}
            venueFilter={venueFilter}
            onChangeVenue={setVenueFilter}
            resultFilter={resultFilter}
            onChangeResult={setResultFilter}
            searchQuery={searchQuery}
            onChangeSearch={setSearchQuery}
            onResetFilters={resetFilters}
            onSelectMatch={setSelectedMatch}
          />
        )}

        {activeTab === 'legends' && (
          <LegendsSection onFilterPlayerMatches={handleFilterPlayerMatches} />
        )}

        {activeTab === 'fanzone' && <FanZoneSection onSelectMatch={setSelectedMatch} />}
      </main>

      {/* Museum Footer */}
      <footer className="mt-16 border-t border-white/10 bg-[#0E0F12]">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 py-8 text-center sm:flex-row sm:px-6 sm:text-left lg:px-8">
          <div className="flex items-center gap-3">
            <ClubCrest className="h-9 w-8" />
            <div>
              <p className="font-display text-sm font-bold tracking-wider text-white uppercase">
                Bách khoa toàn thư &amp; Bảo tàng số CLB Than Quảng Ninh (1956 – 2021)
              </p>
              <p className="text-xs text-gray-400">
                363 trận đấu xác thực trên 6 đấu trường (2008–2021) từ Flashscore.vn/Wikipedia &amp;
                119 hồ sơ cầu thủ (1956–2021) • Mọi chỉ số chưa có nguồn đều ghi chú minh bạch.
              </p>
            </div>
          </div>
          <p className="font-mono-num text-xs text-[#D4AF37]">
            KỶ LUẬT &amp; ĐỒNG TÂM • MÃI TRONG TIM NGƯỜI ĐẤT MỎ
          </p>
        </div>
      </footer>

      {/* Match Center Modal */}
      <MatchCenterModal match={selectedMatch} onClose={() => setSelectedMatch(null)} />
    </div>
  );
}

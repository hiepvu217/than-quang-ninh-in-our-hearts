import React, { useState } from 'react';
import { Trophy, Clock, Database, Users, Radio, Menu, X } from 'lucide-react';
import ClubCrest from './ClubCrest';

const NAV_ITEMS = [
  { id: 'home', label: 'Phòng Truyền Thống', icon: Trophy },
  { id: 'timeline', label: 'Lịch sử 1956–2021', icon: Clock },
  { id: 'matches', label: 'Kho Dữ liệu', icon: Database },
  { id: 'legends', label: 'Cầu thủ & HLV', icon: Users },
  { id: 'fanzone', label: 'Góc Khán đài', icon: Radio },
];

export default function Navbar({ activeTab, onSelectTab }) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleNav = (id) => {
    onSelectTab(id);
    setMobileOpen(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-[#121212]/90 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        {/* Brand */}
        <button
          type="button"
          onClick={() => handleNav('home')}
          className="group flex items-center gap-3 text-left focus:outline-none"
        >
          <ClubCrest className="h-11 w-10 shrink-0 transition-transform duration-300 group-hover:scale-105" />
          <div>
            <div className="flex items-center gap-2">
              <span className="font-display text-xl font-extrabold tracking-wider text-white uppercase">
                Than Quảng Ninh
              </span>
              <span className="hidden rounded border border-[#D4AF37]/40 bg-[#D4AF37]/10 px-1.5 py-0.5 font-mono-num text-[10px] font-semibold text-[#F3D97E] sm:inline-block">
                1956–2021
              </span>
            </div>
            <p className="text-[11px] font-medium tracking-wide text-gray-400">
              Bách khoa toàn thư &amp; Bảo tàng số Vùng Mỏ
            </p>
          </div>
        </button>

        {/* Desktop Nav */}
        <nav className="hidden items-center gap-1 lg:flex" aria-label="Điều hướng chính">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = activeTab === id;
            return (
              <button
                key={id}
                type="button"
                onClick={() => handleNav(id)}
                className={`flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition-all ${
                  active
                    ? 'bg-[#003399] text-white shadow-[0_0_20px_rgba(0,51,153,0.5)] ring-1 ring-[#D4AF37]/50'
                    : 'text-gray-300 hover:bg-white/5 hover:text-[#F3D97E]'
                }`}
              >
                <Icon className={`h-4 w-4 ${active ? 'text-[#F3D97E]' : 'text-gray-400'}`} />
                <span>{label}</span>
              </button>
            );
          })}
        </nav>

        {/* Mobile menu button */}
        <button
          type="button"
          onClick={() => setMobileOpen((v) => !v)}
          className="inline-flex items-center justify-center rounded-lg border border-white/10 bg-white/5 p-2 text-gray-200 hover:border-[#D4AF37]/50 lg:hidden"
          aria-label="Mở menu"
        >
          {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile Nav Drawer */}
      {mobileOpen && (
        <div className="border-t border-white/10 bg-[#16181D] px-4 py-3 lg:hidden">
          <div className="flex flex-col gap-1.5">
            {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
              const active = activeTab === id;
              return (
                <button
                  key={id}
                  type="button"
                  onClick={() => handleNav(id)}
                  className={`flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-sm font-medium transition-all ${
                    active
                      ? 'bg-[#003399] text-white ring-1 ring-[#D4AF37]/50'
                      : 'text-gray-300 hover:bg-white/5'
                  }`}
                >
                  <Icon className={`h-4 w-4 ${active ? 'text-[#F3D97E]' : 'text-gray-400'}`} />
                  <span>{label}</span>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </header>
  );
}

import React, { useState } from 'react';

export default function ClubCrest({ className = 'w-12 h-12' }) {
  const [fallback, setFallback] = useState(false);

  return (
    <img
      src={fallback ? '/tqn-logo-fs.png' : '/tqn-logo.svg'}
      alt="Logo chính thức CLB Bóng đá Than Quảng Ninh (1956–2021)"
      onError={() => setFallback(true)}
      className={`object-contain drop-shadow-[0_4px_12px_rgba(0,0,0,0.55)] ${className}`}
    />
  );
}

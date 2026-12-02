import React, { useEffect, useState } from 'react';

export default function PlayerAvatar({
  photoUrl,
  name,
  fallbackText,
  size = 'md',
  className = '',
}) {
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    setFailed(false);
  }, [photoUrl]);

  const sizeMap = {
    sm: 'h-9 w-9 text-xs rounded-lg',
    md: 'h-14 w-14 text-base rounded-xl',
    lg: 'h-24 w-24 text-2xl rounded-2xl',
  };

  const showImg = Boolean(photoUrl) && !failed;

  return (
    <div
      className={`relative shrink-0 overflow-hidden border border-[#D4AF37]/35 bg-[#0D1017] flex items-center justify-center ${
        sizeMap[size] || sizeMap.md
      } ${className}`}
    >
      {showImg ? (
        <img
          src={photoUrl}
          alt={name}
          loading="lazy"
          referrerPolicy="no-referrer"
          onError={() => setFailed(true)}
          className="h-full w-full object-cover object-top"
        />
      ) : (
        <div className="flex h-full w-full flex-col items-center justify-center bg-gradient-to-br from-[#003399]/60 to-[#121212] text-center">
          <span className="font-display font-extrabold text-[#F3D97E] leading-none">
            {fallbackText || 'TQN'}
          </span>
        </div>
      )}
    </div>
  );
}

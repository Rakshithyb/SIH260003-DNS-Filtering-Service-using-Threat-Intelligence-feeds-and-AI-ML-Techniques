import { Search, Bell, ChevronRight } from 'lucide-react';
import { useLocation } from 'react-router-dom';

const Topbar = () => {
  const location = useLocation();
  const pathParts = location.pathname.split('/').filter(Boolean);

  const getPageTitle = () => {
    if (pathParts.length === 0) return 'Live Feed';
    const first = pathParts[0];
    return first.charAt(0).toUpperCase() + first.slice(1);
  };

  return (
    <header className="sticky top-0 h-20 flex-shrink-0 flex items-center justify-between bg-black/60 backdrop-blur-xl border-b border-white/5 px-2 py-4 z-40 mb-2">
      <div className="flex items-center gap-2 text-white/60">
        <span className="font-body-md">SentraDNS</span>
        <ChevronRight size={16} />
        <span className="font-body-md text-on-surface">{getPageTitle()}</span>
      </div>

      <div className="flex items-center gap-4">
        <div
          className="group isolate inline-flex overflow-hidden transition-all duration-300 hover:shadow-[0_0_40px_8px_rgba(129,140,248,0.15)] rounded-full relative shadow-[0_8px_40px_rgba(129,140,248,0.1)] focus-within:shadow-[0_0_40px_8px_rgba(129,140,248,0.35)]"
          style={{
            '--spread': '90deg',
            '--shimmer-color': 'rgba(255,255,255,0.3)',
            '--speed': '4s',
            '--cut': '1px',
            '--bg': 'rgba(255, 255, 255, 0.05)'
          } as React.CSSProperties}
        >
          <div className="absolute inset-0">
            <div className="absolute inset-[-200%] w-[400%] h-[400%] [animation:rotate-gradient_var(--speed)_linear_infinite]">
              <div className="absolute inset-0" style={{ background: 'conic-gradient(from calc(270deg - (var(--spread) * 0.5)), transparent 0, var(--shimmer-color) var(--spread), transparent var(--spread))' }}></div>
            </div>
          </div>
          <div className="absolute rounded-full backdrop-blur" style={{ background: 'var(--bg)', inset: 'var(--cut)' }}></div>
          <div className="z-10 flex overflow-hidden relative items-center rounded-full w-full">
            <div className="absolute w-[200%] h-[200%] top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" style={{ background: 'linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), rgba(255, 255, 255, 0.2), rgba(255, 255, 255, 0.2), rgba(255, 255, 255, 0.2), transparent)', animation: 'borderBeamRotation 4s infinite linear' }}></div>
            <div className="absolute inset-[1px] rounded-full backdrop-blur-md" style={{ background: 'rgba(10, 11, 20, 0.8)' }}></div>

            <div className="relative z-10 w-full flex items-center">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant z-20 pointer-events-none" size={16} />
              <input
                type="text"
                placeholder="Search..."
                className="w-full rounded-full bg-transparent px-4 py-1.5 pl-10 font-body-sm text-on-surface placeholder:text-on-surface-variant focus:outline-none relative z-10"
              />
            </div>
          </div>
        </div>
        <button type="button" aria-label="Notifications" className="flex h-8 w-8 items-center justify-center rounded-full bg-surface-container-highest text-on-surface hover:bg-surface-variant transition-colors">
          <Bell size={16} />
        </button>
      </div>
    </header>
  );
};

export default Topbar;

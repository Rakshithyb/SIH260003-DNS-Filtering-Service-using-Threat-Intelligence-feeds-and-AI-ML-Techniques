import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Radio, BarChart3, Search, Shield, Settings, LogOut, AlertTriangle, ChevronRight, User, Monitor, Database } from 'lucide-react';

const Sidebar = () => {
  const location = useLocation();
  const navigate = useNavigate();

  const mainNavItems = [
    { path: '/', label: 'Live Feed', icon: <Radio size={18} strokeWidth={1.5} /> },
    { path: '/analytics', label: 'Analytics', icon: <BarChart3 size={18} strokeWidth={1.5} /> },
    { path: '/incidents', label: 'Incidents', icon: <AlertTriangle size={18} strokeWidth={1.5} /> },
    { path: '/devices', label: 'Devices', icon: <Monitor size={18} strokeWidth={1.5} /> },
    { path: '/threats', label: 'Threat Intel', icon: <Database size={18} strokeWidth={1.5} /> },
    { path: '/lookup', label: 'Domain Lookup', icon: <Search size={18} strokeWidth={1.5} /> },
    { path: '/lists', label: 'Allow/Block Lists', icon: <Shield size={18} strokeWidth={1.5} /> },
  ];

  const handleLogout = () => {
    localStorage.removeItem('token');
    navigate('/login');
  };

  return (
    <aside className="fixed left-6 top-6 bottom-6 w-[280px] z-50 flex flex-col rounded-[20px] bg-[#0a0a0a]/80 backdrop-blur-3xl border border-white/10 shadow-[0_0_25px_rgba(255,255,255,0.08)] overflow-hidden text-white font-sans">
      
      {/* Subtle top edge inner glow for neon feel */}
      <div className="absolute inset-0 rounded-[20px] pointer-events-none border border-white/5 shadow-[inset_0_0_20px_rgba(255,255,255,0.02)] z-0" />
      {/* Subtle red glow at top left */}
      <div className="absolute top-0 left-0 w-48 h-48 bg-red-500/10 rounded-full blur-[50px] -translate-x-1/2 -translate-y-1/2 pointer-events-none z-0" />
      
      {/* Header / Window Controls */}
      <div className="px-8 pt-6 pb-5 relative z-10">
        <div className="font-bold text-2xl tracking-widest text-white cursor-pointer transition-all duration-300 hover:text-white hover:drop-shadow-[0_0_15px_rgba(255,255,255,0.8)] select-none">
          SENTRA DNS
        </div>
      </div>

      <div className="h-px bg-gradient-to-r from-transparent via-white/10 to-transparent w-full" />

      {/* Menu Section */}
      <div className="px-6 py-6 flex-1 flex flex-col overflow-y-auto no-scrollbar relative z-10">
        <div className="text-[10px] font-bold tracking-[0.2em] text-white/40 mb-4 px-2">
          MENU
        </div>
        
        <nav className="flex flex-col gap-1">
          {mainNavItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`relative flex items-center justify-between px-3 py-3 rounded-2xl transition-all duration-300 group ${
                  isActive ? 'text-white drop-shadow-[0_0_8px_rgba(255,255,255,0.4)]' : 'text-white/60 hover:text-white hover:bg-white/5 hover:drop-shadow-[0_0_10px_rgba(255,255,255,0.6)]'
                }`}
              >
                {/* Active Indicator Dot */}
                {isActive && (
                  <div className="absolute left-[-12px] w-1.5 h-1.5 rounded-full bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.8)]" />
                )}
                
                <div className="flex items-center gap-4">
                  <div className="opacity-80 group-hover:opacity-100 transition-opacity">
                    {item.icon}
                  </div>
                  <span className="font-medium text-[15px]">{item.label}</span>
                </div>
                
                {isActive && (
                  <ChevronRight size={16} className="opacity-50" strokeWidth={1.5} />
                )}
              </Link>
            );
          })}
        </nav>

        <div className="my-6 h-px bg-gradient-to-r from-white/10 to-transparent w-full" />

        {/* Bottom Actions */}
        <nav className="flex flex-col gap-1">
          <Link
            to="/settings"
            className={`relative flex items-center gap-4 px-3 py-3 rounded-2xl transition-all duration-300 group ${
              location.pathname === '/settings' ? 'text-white drop-shadow-[0_0_8px_rgba(255,255,255,0.4)]' : 'text-white/60 hover:text-white hover:bg-white/5 hover:drop-shadow-[0_0_10px_rgba(255,255,255,0.6)]'
            }`}
          >
            {location.pathname === '/settings' && (
              <div className="absolute left-[-12px] w-1.5 h-1.5 rounded-full bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.8)]" />
            )}
            <div className="opacity-80 group-hover:opacity-100 transition-opacity">
              <Settings size={18} strokeWidth={1.5} />
            </div>
            <span className="font-medium text-[15px]">Settings</span>
          </Link>
          
          <button
            type="button"
            onClick={handleLogout}
            className="relative flex items-center gap-4 px-3 py-3 rounded-2xl transition-all duration-300 group text-white/60 hover:text-white hover:bg-white/5 hover:drop-shadow-[0_0_10px_rgba(255,255,255,0.6)] w-full text-left"
          >
            <div className="opacity-80 group-hover:opacity-100 transition-opacity">
              <LogOut size={18} strokeWidth={1.5} />
            </div>
            <span className="font-medium text-[15px]">Log Out</span>
          </button>
        </nav>
      </div>

      <div className="h-px bg-gradient-to-r from-transparent via-white/10 to-transparent w-full" />

      {/* User Profile */}
      <div className="p-6 relative z-10">
        <div className="flex items-center justify-between p-3 rounded-2xl hover:bg-white/5 transition-colors cursor-pointer group">
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 rounded-full border border-white/20 flex items-center justify-center bg-white/5">
              <User size={18} className="text-white/80" strokeWidth={1.5} />
            </div>
            <div className="flex flex-col">
              <span className="font-semibold text-[14px] text-white">Admin</span>
              <span className="text-[11px] text-white/40">My Account</span>
            </div>
          </div>
          <ChevronRight size={16} className="text-white/40 group-hover:text-white/60 transition-colors" strokeWidth={1.5} />
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;

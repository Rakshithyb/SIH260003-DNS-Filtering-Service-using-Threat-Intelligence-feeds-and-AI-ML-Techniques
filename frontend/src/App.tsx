import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import LoginPage from './pages/LoginPage';
import LiveFeedPage from './pages/LiveFeedPage';
import AnalyticsPage from './pages/AnalyticsPage';
import DomainLookupPage from './pages/DomainLookupPage';
import ListsPage from './pages/ListsPage';
import IncidentsPage from './pages/IncidentsPage';
import SettingsPage from './pages/SettingsPage';
import DevicesPage from './pages/DevicesPage';
import ThreatsPage from './pages/ThreatsPage';
import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';
import ConstellationField from './components/ConstellationField';

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const token = localStorage.getItem('token');
  if (!token) return <Navigate to="/login" replace />;
  return (
    <div className="flex bg-[#000000] min-h-screen text-on-surface font-body-md relative overflow-hidden">
      {/* Design Background: Stark Silver Grid + Center Glow */}
      
      {/* Center ambient silver glow */}
      <div 
        className="absolute top-[-10%] left-1/2 -translate-x-1/2 w-[800px] h-[800px] pointer-events-none z-0"
        style={{
          background: 'radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%)'
        }}
      />
      
      <ConstellationField />
      
      <Sidebar />
      <div className="flex-1 pl-[330px] pr-6 relative z-10 flex flex-col h-screen">
        <Topbar />
        <main
          className="relative pt-2 pb-6 flex-1 overflow-y-auto no-scrollbar"
          style={{ maskImage: 'linear-gradient(to bottom, transparent, black 32px, black 100%)', WebkitMaskImage: 'linear-gradient(to bottom, transparent, black 32px, black 100%)' }}
        >
          {children}
        </main>
      </div>
    </div>
  );
};

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<LoginPage />} />

        <Route path="/" element={<ProtectedRoute><LiveFeedPage /></ProtectedRoute>} />
        <Route path="/analytics" element={<ProtectedRoute><AnalyticsPage /></ProtectedRoute>} />
        <Route path="/lookup" element={<ProtectedRoute><DomainLookupPage /></ProtectedRoute>} />
        <Route path="/lists" element={<ProtectedRoute><ListsPage /></ProtectedRoute>} />
        <Route path="/incidents" element={<ProtectedRoute><IncidentsPage /></ProtectedRoute>} />
        <Route path="/devices" element={<ProtectedRoute><DevicesPage /></ProtectedRoute>} />
        <Route path="/threats" element={<ProtectedRoute><ThreatsPage /></ProtectedRoute>} />
        <Route path="/settings" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
}

export default App;

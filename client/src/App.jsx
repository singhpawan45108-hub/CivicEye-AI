/** Router + role guards. */
import React from 'react';
import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { AppProvider, useApp } from './lib/store.jsx';
import Layout from './components/Layout.jsx';
import Login from './pages/Login.jsx';
import CitizenDashboard from './pages/CitizenDashboard.jsx';
import OfficerDashboard from './pages/OfficerDashboard.jsx';
import AdminDashboard from './pages/AdminDashboard.jsx';
import Report from './pages/Report.jsx';
import ComplaintDetail from './pages/ComplaintDetail.jsx';
import ComplaintList from './pages/ComplaintList.jsx';
import MapPage from './pages/MapPage.jsx';
import Insights from './pages/Insights.jsx';
import Governance from './pages/Governance.jsx';

function Guard({ children, roles }) {
  const { user, booting } = useApp();
  const loc = useLocation();
  if (booting) {
    return (
      <div style={{ minHeight: '100vh', display: 'grid', placeItems: 'center' }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{
            width: 44, height: 44, borderRadius: 13, margin: '0 auto 14px',
            background: 'linear-gradient(135deg,#6366f1,#14b8a6)', animation: 'pulse 1.4s infinite',
          }} />
          <div className="small dim">Starting CivicEye…</div>
        </div>
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace state={{ from: loc.pathname }} />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/app" replace />;
  return children;
}

function Home() {
  const { user } = useApp();
  if (user?.role === 'admin') return <AdminDashboard />;
  if (user?.role === 'officer') return <OfficerDashboard />;
  return <CitizenDashboard />;
}

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/app" element={<Guard><Layout /></Guard>}>
            <Route index element={<Home />} />
            <Route path="report" element={<Guard roles={['citizen', 'officer', 'admin']}><Report /></Guard>} />
            <Route path="complaints" element={<ComplaintList />} />
            <Route path="queue" element={<Guard roles={['officer', 'admin']}><ComplaintList /></Guard>} />
            <Route path="complaints/:id" element={<ComplaintDetail />} />
            <Route path="map" element={<MapPage />} />
            <Route path="insights" element={<Insights />} />
            <Route path="admin" element={<Guard roles={['admin']}><Governance /></Guard>} />
          </Route>
          <Route path="*" element={<Navigate to="/app" replace />} />
        </Routes>
      </BrowserRouter>
    </AppProvider>
  );
}

import React from 'react';
import { useAuth } from '../../context/AuthContext';
import AdminDashboard from './AdminDashboard';
import TalentSearchDashboard from '../Talent/TalentSearchDashboard';

const DashboardRouter = () => {
  const { user } = useAuth();
  
  // Route to different dashboards based on user role
  switch (user?.role) {
    case 'admin':
      return <AdminDashboard />;
    case 'owner':
      return <TalentSearchDashboard />;
    case 'company':
      return <div className="p-6"><h1>Company Dashboard - Coming Soon</h1></div>;
    case 'employee':
      return <div className="p-6"><h1>Employee Dashboard - Coming Soon</h1></div>;
    case 'shop':
      return <div className="p-6"><h1>Shop Dashboard - Coming Soon</h1></div>;
    default:
      return <AdminDashboard />;
  }
};

export default DashboardRouter;
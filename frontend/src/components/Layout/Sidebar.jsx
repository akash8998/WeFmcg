import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Button } from '../ui/button';
import { 
  LayoutDashboard, 
  Users, 
  Building2, 
  Truck, 
  MessageSquare, 
  Bell, 
  Settings,
  LogOut,
  FileText,
  UserCheck,
  Mail,
  Shield,
  Activity,
  ChevronRight
} from 'lucide-react';

const Sidebar = () => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // Navigation items based on user role
  const getNavigationItems = () => {
    const commonItems = [
      { name: 'Dashboard', icon: LayoutDashboard, path: '/dashboard', active: location.pathname === '/dashboard' },
    ];

    if (user?.role === 'admin') {
      return [
        ...commonItems,
        { name: 'Roles', icon: Shield, path: '/roles', active: location.pathname === '/roles' },
        { name: 'Users', icon: Users, path: '/users', active: location.pathname === '/users' },
        { name: 'Online Users', icon: UserCheck, path: '/online-users', active: location.pathname === '/online-users' },
        { name: 'Company Profile', icon: Building2, path: '/company-profile', active: location.pathname === '/company-profile' },
        { name: 'User Roles', icon: Shield, path: '/user-roles', active: location.pathname === '/user-roles' },
        { name: 'Reminder', icon: Bell, path: '/reminders', active: location.pathname === '/reminders' },
        { name: 'Email', icon: Mail, path: '/email', hasSubItems: true },
        { name: 'Settings', icon: Settings, path: '/settings', hasSubItems: true },
        { name: 'Logs', icon: Activity, path: '/logs', hasSubItems: true },
      ];
    } else if (user?.role === 'owner') {
      return [
        ...commonItems,
        { name: 'Talent Search', icon: Users, path: '/talent-search', active: location.pathname === '/talent-search' },
        { name: 'Job Posts', icon: FileText, path: '/job-posts', active: location.pathname === '/job-posts' },
        { name: 'Vehicles', icon: Truck, path: '/vehicles', active: location.pathname === '/vehicles' },
        { name: 'Shops', icon: Building2, path: '/shops', active: location.pathname === '/shops' },
        { name: 'Give Feedback', icon: MessageSquare, path: '/feedback', active: location.pathname === '/feedback' },
      ];
    } else if (user?.role === 'company') {
      return [
        ...commonItems,
        { name: 'Find Owners', icon: Users, path: '/owners', active: location.pathname === '/owners' },
        { name: 'Contact Requests', icon: Mail, path: '/contact-requests', active: location.pathname === '/contact-requests' },
        { name: 'Job Openings', icon: FileText, path: '/job-openings', active: location.pathname === '/job-openings' },
      ];
    }

    return commonItems;
  };

  const navigationItems = getNavigationItems();

  return (
    <div className="w-64 bg-gray-50 border-r border-gray-200 h-full flex flex-col">
      {/* Logo Section */}
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-lg">WF</span>
          </div>
          <div>
            <h1 className="text-lg font-semibold text-gray-900">WeFmcg</h1>
            <p className="text-xs text-gray-500">Supply Chain</p>
          </div>
        </div>
      </div>

      {/* Navigation Items */}
      <nav className="flex-1 px-4 py-6 space-y-1">
        {navigationItems.map((item) => {
          const Icon = item.icon;
          
          if (item.hasSubItems) {
            return (
              <div key={item.name} className="group">
                <button className="w-full flex items-center justify-between px-3 py-2 text-sm font-medium text-gray-600 rounded-md hover:bg-gray-100 hover:text-gray-900 transition-colors">
                  <div className="flex items-center">
                    <Icon className="mr-3 h-5 w-5" />
                    {item.name}
                  </div>
                  <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            );
          }
          
          return (
            <Link
              key={item.name}
              to={item.path}
              className={`group flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                item.active
                  ? 'bg-blue-50 text-blue-700 border-r-2 border-blue-600'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              }`}
            >
              <Icon className={`mr-3 h-5 w-5 ${
                item.active ? 'text-blue-600' : 'text-gray-400 group-hover:text-gray-500'
              }`} />
              {item.name}
            </Link>
          );
        })}
      </nav>

      {/* User Section */}
      <div className="p-4 border-t border-gray-200">
        <div className="flex items-center space-x-3 mb-3">
          <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center">
            <span className="text-sm font-medium text-gray-600">
              {user?.full_name?.split(' ').map(n => n[0]).join('') || 'U'}
            </span>
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-900 truncate">
              {user?.full_name || 'User'}
            </p>
            <p className="text-xs text-gray-500 capitalize">
              {user?.role || 'Role'}
            </p>
          </div>
        </div>
        
        <Button
          onClick={handleLogout}
          variant="outline"
          className="w-full justify-start text-gray-600 hover:text-red-600 hover:border-red-300"
        >
          <LogOut className="mr-2 h-4 w-4" />
          Sign Out
        </Button>
      </div>
    </div>
  );
};

export default Sidebar;
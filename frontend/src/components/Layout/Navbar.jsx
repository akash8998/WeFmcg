import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { notificationsAPI } from '../../services/api';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
  DropdownMenuSeparator,
} from '../ui/dropdown-menu';
import { Bell, User, LogOut, Settings } from 'lucide-react';

const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    if (user) {
      fetchUnreadCount();
      // Set up polling for notifications
      const interval = setInterval(fetchUnreadCount, 30000); // Every 30 seconds
      return () => clearInterval(interval);
    }
  }, [user]);

  const fetchUnreadCount = async () => {
    try {
      const response = await notificationsAPI.getUnreadCount();
      setUnreadCount(response.data.unread_count);
    } catch (error) {
      console.error('Failed to fetch unread count:', error);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getRoleDisplayName = (role) => {
    const roleNames = {
      admin: 'Admin',
      owner: 'Owner',
      company: 'Company',
      employee: 'Employee',
      shop: 'Shop Owner'
    };
    return roleNames[role] || role;
  };

  if (!user) return null;

  return (
    <nav className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo and brand */}
          <div className="flex items-center">
            <Link to="/dashboard" className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">SCM</span>
              </div>
              <span className="text-xl font-semibold text-gray-900">
                Supply Chain
              </span>
            </Link>
          </div>

          {/* Navigation Links */}
          <div className="hidden md:flex items-center space-x-6">
            <Link 
              to="/dashboard" 
              className="text-gray-700 hover:text-blue-600 font-medium"
            >
              Dashboard
            </Link>
            
            {(user.role === 'admin') && (
              <>
                <Link 
                  to="/users" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Users
                </Link>
                <Link 
                  to="/shops" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Shops
                </Link>
                <Link 
                  to="/feedback" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Feedback
                </Link>
              </>
            )}
            
            {user.role === 'owner' && (
              <>
                <Link 
                  to="/vehicles" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Vehicles
                </Link>
                <Link 
                  to="/shops" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Shops
                </Link>
                <Link 
                  to="/feedback" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Give Feedback
                </Link>
              </>
            )}
            
            {user.role === 'company' && (
              <>
                <Link 
                  to="/owners" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Find Owners
                </Link>
                <Link 
                  to="/contact-requests" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Contact Requests
                </Link>
              </>
            )}
            
            {user.role === 'shop' && (
              <>
                <Link 
                  to="/my-shops" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  My Shops
                </Link>
                <Link 
                  to="/feedback" 
                  className="text-gray-700 hover:text-blue-600 font-medium"
                >
                  Feedback
                </Link>
              </>
            )}
          </div>

          {/* Right side - notifications and user menu */}
          <div className="flex items-center space-x-4">
            {/* Notifications */}
            <Button 
              variant="ghost" 
              size="icon" 
              className="relative"
              onClick={() => navigate('/notifications')}
            >
              <Bell className="h-5 w-5" />
              {unreadCount > 0 && (
                <Badge 
                  variant="destructive" 
                  className="absolute -top-1 -right-1 h-5 w-5 p-0 flex items-center justify-center text-xs"
                >
                  {unreadCount > 99 ? '99+' : unreadCount}
                </Badge>
              )}
            </Button>

            {/* User Menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="flex items-center space-x-2">
                  <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center">
                    <User className="h-4 w-4 text-gray-600" />
                  </div>
                  <div className="hidden md:block text-left">
                    <div className="text-sm font-medium text-gray-900">
                      {user.full_name}
                    </div>
                    <div className="text-xs text-gray-500">
                      {getRoleDisplayName(user.role)}
                    </div>
                  </div>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuItem onClick={() => navigate('/profile')}>
                  <Settings className="mr-2 h-4 w-4" />
                  Profile Settings
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={handleLogout}>
                  <LogOut className="mr-2 h-4 w-4" />
                  Sign out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
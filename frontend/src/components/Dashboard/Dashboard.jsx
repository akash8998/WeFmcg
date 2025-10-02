import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { dashboardAPI } from '../../services/api';
import DashboardStats from './DashboardStats';
import RecentActivity from './RecentActivity';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Alert, AlertDescription } from '../ui/alert';
import { RefreshCw, AlertTriangle } from 'lucide-react';

const Dashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState({});
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [statsResponse, activityResponse] = await Promise.all([
        dashboardAPI.getStats(),
        dashboardAPI.getRecentActivity()
      ]);
      
      setStats(statsResponse.data);
      setActivities(activityResponse.data.activity || []);
      setError('');
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
      setError('Failed to load dashboard data. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadDashboardData();
    setRefreshing(false);
  };

  const getRoleDisplayName = (role) => {
    const roleNames = {
      admin: 'Administrator',
      owner: 'Supply Owner',
      company: 'Company',
      employee: 'Employee',
      shop: 'Shop Owner'
    };
    return roleNames[role] || role;
  };

  if (loading) {
    return (
      <div className="container mx-auto p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-6"></div>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-6">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="h-24 bg-gray-200 rounded"></div>
            ))}
          </div>
          <div className="grid gap-6 md:grid-cols-2">
            <div className="h-64 bg-gray-200 rounded"></div>
            <div className="h-64 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-6" data-testid="dashboard">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">
            Welcome back, {user?.full_name || user?.username}!
          </h1>
          <p className="text-gray-600 mt-1">
            {getRoleDisplayName(user?.role)} Dashboard
          </p>
        </div>
        
        <Button 
          onClick={handleRefresh} 
          disabled={refreshing}
          variant="outline"
          data-testid="refresh-dashboard-button"
        >
          <RefreshCw className={`h-4 w-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      {/* Error Alert */}
      {error && (
        <Alert variant="destructive" className="mb-6">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Dashboard Stats */}
      <div className="mb-6">
        <DashboardStats stats={stats} role={user?.role} />
      </div>

      {/* Dashboard Content Grid */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Recent Activity */}
        <div className="md:col-span-1">
          <RecentActivity activities={activities} loading={false} />
        </div>

        {/* Quick Actions */}
        <div className="md:col-span-1">
          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {user?.role === 'admin' && (
                <>
                  <Button className="w-full justify-start" variant="outline">
                    Manage Users
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    View All Shops
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    Review Feedback
                  </Button>
                </>
              )}
              
              {user?.role === 'owner' && (
                <>
                  <Button className="w-full justify-start" variant="outline">
                    Add New Vehicle
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    Give Shop Feedback
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    View Contact Requests
                  </Button>
                </>
              )}
              
              {user?.role === 'company' && (
                <>
                  <Button className="w-full justify-start" variant="outline">
                    Find Suppliers
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    Send Contact Request
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    View Responses
                  </Button>
                </>
              )}
              
              {user?.role === 'shop' && (
                <>
                  <Button className="w-full justify-start" variant="outline">
                    Add New Shop
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    View Feedback
                  </Button>
                  <Button className="w-full justify-start" variant="outline">
                    Update Shop Info
                  </Button>
                </>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Role-specific information */}
      {user?.role === 'admin' && stats.shops_with_high_negative_feedback > 0 && (
        <Card className="mt-6 border-red-200 bg-red-50">
          <CardHeader>
            <CardTitle className="text-red-700 flex items-center gap-2">
              <AlertTriangle className="h-5 w-5" />
              Critical Alert - Action Required
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-red-700 mb-4">
              {stats.shops_with_high_negative_feedback} shop(s) have received 5 or more negative feedback entries. 
              This triggers the automatic supply stop alert system.
            </p>
            <Button variant="destructive" size="sm">
              View Affected Shops
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default Dashboard;
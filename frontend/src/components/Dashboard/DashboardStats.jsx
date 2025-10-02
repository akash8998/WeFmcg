import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { 
  Users, 
  Building2, 
  Truck, 
  MessageSquare, 
  Bell, 
  TrendingUp, 
  TrendingDown,
  AlertTriangle
} from 'lucide-react';

const StatCard = ({ title, value, icon: Icon, trend, trendValue, className = "" }) => {
  return (
    <Card className={className}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        {trend && (
          <div className={`flex items-center text-xs ${
            trend === 'up' ? 'text-green-600' : 
            trend === 'down' ? 'text-red-600' : 
            'text-gray-600'
          }`}>
            {trend === 'up' && <TrendingUp className="mr-1 h-3 w-3" />}
            {trend === 'down' && <TrendingDown className="mr-1 h-3 w-3" />}
            {trendValue}
          </div>
        )}
      </CardContent>
    </Card>
  );
};

const DashboardStats = ({ stats, role }) => {
  const renderAdminStats = () => (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <StatCard
        title="Total Users"
        value={stats.total_users || 0}
        icon={Users}
      />
      <StatCard
        title="Total Shops"
        value={stats.total_shops || 0}
        icon={Building2}
      />
      <StatCard
        title="Total Vehicles"
        value={stats.total_vehicles || 0}
        icon={Truck}
      />
      <StatCard
        title="Pending Requests"
        value={stats.pending_contact_requests || 0}
        icon={Bell}
        className={stats.pending_contact_requests > 0 ? "border-orange-200" : ""}
      />
      <StatCard
        title="Active Owners"
        value={stats.total_owners || 0}
        icon={Users}
      />
      <StatCard
        title="Active Companies"
        value={stats.total_companies || 0}
        icon={Building2}
      />
      <StatCard
        title="Total Feedback"
        value={stats.total_feedback || 0}
        icon={MessageSquare}
      />
      <StatCard
        title="Negative Feedback"
        value={stats.negative_feedback || 0}
        icon={AlertTriangle}
        className={stats.negative_feedback > 0 ? "border-red-200" : ""}
      />
    </div>
  );

  const renderOwnerStats = () => (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <StatCard
        title="My Vehicles"
        value={stats.my_vehicles || 0}
        icon={Truck}
      />
      <StatCard
        title="Active Vehicles"
        value={stats.active_vehicles || 0}
        icon={Truck}
        className="border-green-200"
      />
      <StatCard
        title="Pending Requests"
        value={stats.pending_contact_requests || 0}
        icon={Bell}
        className={stats.pending_contact_requests > 0 ? "border-orange-200" : ""}
      />
      <StatCard
        title="Feedback Given"
        value={stats.feedback_given || 0}
        icon={MessageSquare}
      />
    </div>
  );

  const renderCompanyStats = () => (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <StatCard
        title="Requests Sent"
        value={stats.contact_requests_sent || 0}
        icon={Bell}
      />
      <StatCard
        title="Approved Requests"
        value={stats.approved_requests || 0}
        icon={TrendingUp}
        className="border-green-200"
      />
      <StatCard
        title="Pending Requests"
        value={stats.pending_requests || 0}
        icon={TrendingUp}
        className={stats.pending_requests > 0 ? "border-orange-200" : ""}
      />
      <StatCard
        title="Unread Notifications"
        value={stats.unread_notifications || 0}
        icon={Bell}
      />
    </div>
  );

  const renderShopStats = () => (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <StatCard
        title="My Shops"
        value={stats.my_shops || 0}
        icon={Building2}
      />
      <StatCard
        title="Total Feedback"
        value={stats.total_feedback_received || 0}
        icon={MessageSquare}
      />
      <StatCard
        title="Negative Feedback"
        value={stats.negative_feedback_received || 0}
        icon={AlertTriangle}
        className={stats.negative_feedback_received > 0 ? "border-red-200" : ""}
      />
      <StatCard
        title="Average Rating"
        value={stats.average_rating ? `${stats.average_rating.toFixed(1)}/5` : '0/5'}
        icon={TrendingUp}
        className={stats.average_rating >= 4 ? "border-green-200" : stats.average_rating >= 3 ? "border-yellow-200" : "border-red-200"}
      />
    </div>
  );

  // Common stats for all roles
  const commonStatsCard = (
    <Card className="mt-4">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Bell className="h-5 w-5" />
          Notifications
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex items-center gap-4">
          <div className="text-sm text-gray-600">
            Unread notifications:
          </div>
          <Badge variant={stats.unread_notifications > 0 ? "destructive" : "secondary"}>
            {stats.unread_notifications || 0}
          </Badge>
        </div>
      </CardContent>
    </Card>
  );

  return (
    <div>
      {role === 'admin' && renderAdminStats()}
      {role === 'owner' && renderOwnerStats()}
      {role === 'company' && renderCompanyStats()}
      {role === 'shop' && renderShopStats()}
      
      {/* Common stats */}
      {commonStatsCard}
      
      {/* Alert for critical issues */}
      {stats.shops_with_high_negative_feedback > 0 && (
        <Card className="mt-4 border-red-200 bg-red-50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-red-700">
              <AlertTriangle className="h-5 w-5" />
              Critical Alert
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-red-700 text-sm">
              {stats.shops_with_high_negative_feedback} shop(s) have received 5 or more negative feedback entries. 
              Immediate attention required.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default DashboardStats;
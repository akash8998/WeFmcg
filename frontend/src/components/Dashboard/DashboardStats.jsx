import React from 'react';
import { Card, CardContent } from '../ui/card';
import { 
  Users, 
  Building2, 
  Truck, 
  MessageSquare, 
  AlertTriangle,
  TrendingUp,
  Activity
} from 'lucide-react';

const DashboardStats = ({ stats = {}, role }) => {
  // Default stats structure if none provided
  const defaultStats = {
    total_users: 0,
    active_users: 0,
    total_shops: 0,
    total_vehicles: 0,
    pending_feedbacks: 0,
    shops_with_high_negative_feedback: 0,
    new_registrations_today: 0,
    ...stats
  };

  // Role-specific metric configurations with beautiful colors
  const getMetricsConfig = () => {
    if (role === 'admin') {
      return [
        {
          title: 'Total Users',
          value: defaultStats.total_users || 0,
          icon: Users,
          color: 'bg-gradient-to-r from-blue-500 to-blue-600',
          textColor: 'text-white',
          change: defaultStats.new_registrations_today || 0,
          changeLabel: 'new today'
        },
        {
          title: 'Active Users',
          value: defaultStats.active_users || 0,
          icon: Activity,
          color: 'bg-gradient-to-r from-green-500 to-green-600',
          textColor: 'text-white',
          change: '+5.2%',
          changeLabel: 'vs last week'
        },
        {
          title: 'Total Shops',
          value: defaultStats.total_shops || 0,
          icon: Building2,
          color: 'bg-gradient-to-r from-purple-500 to-purple-600',
          textColor: 'text-white',
          change: defaultStats.new_shops_today || 0,
          changeLabel: 'new today'
        },
        {
          title: 'Critical Alerts',
          value: defaultStats.shops_with_high_negative_feedback || 0,
          icon: AlertTriangle,
          color: 'bg-gradient-to-r from-red-500 to-red-600',
          textColor: 'text-white',
          change: null,
          changeLabel: 'need attention'
        }
      ];
    } else if (role === 'owner') {
      return [
        {
          title: 'My Vehicles',
          value: defaultStats.my_vehicles || 0,
          icon: Truck,
          color: 'bg-gradient-to-r from-indigo-500 to-indigo-600',
          textColor: 'text-white',
          change: '+2',
          changeLabel: 'added this month'
        },
        {
          title: 'Shops Served',
          value: defaultStats.shops_served || 0,
          icon: Building2,
          color: 'bg-gradient-to-r from-teal-500 to-teal-600',
          textColor: 'text-white',
          change: '+12%',
          changeLabel: 'vs last month'
        },
        {
          title: 'Feedback Given',
          value: defaultStats.feedback_given || 0,
          icon: MessageSquare,
          color: 'bg-gradient-to-r from-orange-500 to-orange-600',
          textColor: 'text-white',
          change: defaultStats.feedback_this_week || 0,
          changeLabel: 'this week'
        },
        {
          title: 'Job Applications',
          value: defaultStats.job_applications || 0,
          icon: Users,
          color: 'bg-gradient-to-r from-pink-500 to-pink-600',
          textColor: 'text-white',
          change: '+3',
          changeLabel: 'pending review'
        }
      ];
    } else if (role === 'company') {
      return [
        {
          title: 'Contact Requests',
          value: defaultStats.contact_requests_sent || 0,
          icon: Users,
          color: 'bg-gradient-to-r from-cyan-500 to-cyan-600',
          textColor: 'text-white',
          change: defaultStats.pending_responses || 0,
          changeLabel: 'pending responses'
        },
        {
          title: 'Connected Owners',
          value: defaultStats.connected_owners || 0,
          icon: Truck,
          color: 'bg-gradient-to-r from-emerald-500 to-emerald-600',
          textColor: 'text-white',
          change: '+15%',
          changeLabel: 'growth rate'
        },
        {
          title: 'Job Openings',
          value: defaultStats.active_job_openings || 0,
          icon: Building2,
          color: 'bg-gradient-to-r from-violet-500 to-violet-600',
          textColor: 'text-white',
          change: defaultStats.new_applications || 0,
          changeLabel: 'new applications'
        },
        {
          title: 'Response Rate',
          value: `${defaultStats.response_rate || 0}%`,
          icon: TrendingUp,
          color: 'bg-gradient-to-r from-rose-500 to-rose-600',
          textColor: 'text-white',
          change: '+5%',
          changeLabel: 'vs last month'
        }
      ];
    }

    // Default metrics for other roles
    return [
      {
        title: 'Dashboard',
        value: 'Active',
        icon: Activity,
        color: 'bg-gradient-to-r from-gray-500 to-gray-600',
        textColor: 'text-white',
        change: null,
        changeLabel: 'system status'
      }
    ];
  };

  const metrics = getMetricsConfig();

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {metrics.map((metric, index) => {
        const Icon = metric.icon;
        return (
          <Card key={index} className="overflow-hidden border-0 shadow-lg hover:shadow-xl transition-shadow duration-300">
            <CardContent className="p-0">
              <div className={`${metric.color} p-6`}>
                <div className="flex items-center justify-between">
                  <div>
                    <p className={`${metric.textColor} opacity-90 text-sm font-medium`}>
                      {metric.title}
                    </p>
                    <p className={`${metric.textColor} text-3xl font-bold mt-2`}>
                      {metric.value}
                    </p>
                  </div>
                  <Icon className={`${metric.textColor} h-8 w-8 opacity-80`} />
                </div>
                
                {(metric.change !== null || metric.changeLabel) && (
                  <div className="mt-4">
                    <div className={`${metric.textColor} opacity-90 text-sm flex items-center`}>
                      {metric.change && (
                        <span className="font-semibold mr-1">
                          {metric.change}
                        </span>
                      )}
                      <span className="opacity-75">{metric.changeLabel}</span>
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
};

export default DashboardStats;
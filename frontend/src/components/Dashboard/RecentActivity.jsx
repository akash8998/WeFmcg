import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { 
  Bell,
  MessageSquare,
  Phone,
  Clock,
  CheckCircle,
  XCircle,
  AlertTriangle
} from 'lucide-react';
import { format, formatDistanceToNow } from 'date-fns';

const ActivityItem = ({ activity }) => {
  const getIcon = (type) => {
    switch (type) {
      case 'notification':
        return <Bell className="h-4 w-4" />;
      case 'feedback_given':
        return <MessageSquare className="h-4 w-4" />;
      case 'contact_request':
        return <Phone className="h-4 w-4" />;
      default:
        return <Clock className="h-4 w-4" />;
    }
  };

  const getStatusColor = (type, status) => {
    if (type === 'notification') {
      return activity.read ? 'text-gray-500' : 'text-blue-600';
    }
    if (type === 'contact_request') {
      switch (status || activity.message?.toLowerCase()) {
        case 'approved':
        case 'contact request approved':
          return 'text-green-600';
        case 'rejected':
        case 'contact request rejected':
          return 'text-red-600';
        case 'pending':
        case 'contact request pending':
          return 'text-orange-600';
        default:
          return 'text-gray-600';
      }
    }
    return 'text-gray-600';
  };

  const getBadgeVariant = (priority) => {
    switch (priority) {
      case 'high':
      case 'critical':
        return 'destructive';
      case 'medium':
        return 'secondary';
      case 'low':
      default:
        return 'outline';
    }
  };

  return (
    <div className="flex items-start space-x-3 p-3 rounded-lg hover:bg-gray-50 transition-colors">
      <div className={`flex-shrink-0 ${getStatusColor(activity.type)} mt-0.5`}>
        {getIcon(activity.type)}
      </div>
      
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between">
          <p className="text-sm font-medium text-gray-900 truncate">
            {activity.title}
          </p>
          {activity.priority && (
            <Badge variant={getBadgeVariant(activity.priority)} className="ml-2">
              {activity.priority}
            </Badge>
          )}
        </div>
        
        <p className="text-sm text-gray-600 mt-1">
          {activity.message}
        </p>
        
        <div className="flex items-center justify-between mt-2">
          <p className="text-xs text-gray-500">
            {formatDistanceToNow(new Date(activity.timestamp), { addSuffix: true })}
          </p>
          
          {activity.read === false && (
            <Badge variant="secondary" className="text-xs">
              Unread
            </Badge>
          )}
        </div>
      </div>
    </div>
  );
};

const RecentActivity = ({ activities = [], loading = false }) => {
  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Clock className="h-5 w-5" />
            Recent Activity
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="flex items-start space-x-3">
                  <div className="w-4 h-4 bg-gray-200 rounded"></div>
                  <div className="flex-1">
                    <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                    <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Clock className="h-5 w-5" />
          Recent Activity
        </CardTitle>
      </CardHeader>
      <CardContent className="p-0">
        {activities.length === 0 ? (
          <div className="p-6 text-center text-gray-500">
            <Clock className="h-8 w-8 mx-auto mb-2 text-gray-400" />
            <p>No recent activity</p>
          </div>
        ) : (
          <div className="max-h-96 overflow-y-auto">
            {activities.map((activity, index) => (
              <ActivityItem key={index} activity={activity} />
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default RecentActivity;
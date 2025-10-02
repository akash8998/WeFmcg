import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from '../ui/table';
import { 
  Users, 
  UserCheck, 
  UserX, 
  UserPlus,
  HelpCircle
} from 'lucide-react';

const AdminDashboard = () => {
  const [stats, setStats] = useState({
    onlineUsers: 2,
    totalUsers: 11,
    activeUsers: 11,
    inactiveUsers: 0
  });
  
  const [recentlyRegistered, setRecentlyRegistered] = useState([
    {
      email: 'test@gmail.com',
      firstName: 'David',
      lastName: 'Shoemaker',
      phone: '123456'
    },
    {
      email: 'Tammy2Sije@lestroom.us',
      firstName: 'Tammy',
      lastName: 'Sije',
      phone: '760-549-3472'
    },
    {
      email: 'AndresARodriguez@jourrapide.com',
      firstName: 'Andres',
      lastName: 'Rodriguez',
      phone: '617-716-2409'
    },
    {
      email: 'PetraJSmith@rhyta.com',
      firstName: 'Petra',
      lastName: 'Smith',
      phone: '814-229-5147'
    },
    {
      email: 'JesseBanis@dayrep.com',
      firstName: 'Jesse',
      lastName: 'Banis',
      phone: '309-820-6391'
    },
    {
      email: 'ArthurMWilson@armyspy.com',
      firstName: 'Arthur',
      lastName: 'Wilson',
      phone: '315-557-8939'
    },
    {
      email: 'ScottMGreer@armyspy.com',
      firstName: 'Scott',
      lastName: 'Greer',
      phone: '443-918-6167'
    },
    {
      email: 'LauretteMHall@armyspy.com',
      firstName: 'Laurette',
      lastName: 'Hall',
      phone: '915-678-4578'
    },
    {
      email: 'TammyRBrown@dayrep.com',
      firstName: 'Tammy',
      lastName: 'Brown',
      phone: '206-319-2783'
    }
  ]);
  
  const [onlineUsers, setOnlineUsers] = useState([
    {
      name: 'Norman Russell',
      email: 'employee@gmail.com',
      avatar: null
    }
  ]);

  return (
    <div className="p-6 space-y-6">
      {/* Statistics Cards Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Online Users Card */}
        <Card className="bg-gradient-to-br from-green-500 to-green-600 text-white border-0">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-3xl font-bold">{stats.onlineUsers}</p>
                <p className="text-green-100 text-sm font-medium">Online Users</p>
              </div>
              <div className="bg-white bg-opacity-20 p-3 rounded-lg">
                <UserPlus className="h-8 w-8 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Total Users Card */}
        <Card className="bg-gradient-to-br from-blue-500 to-blue-600 text-white border-0">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-3xl font-bold">{stats.totalUsers}</p>
                <p className="text-blue-100 text-sm font-medium">Total Users</p>
              </div>
              <div className="bg-white bg-opacity-20 p-3 rounded-lg">
                <Users className="h-8 w-8 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Active Users Card */}
        <Card className="bg-gradient-to-br from-yellow-500 to-yellow-600 text-white border-0">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-3xl font-bold">{stats.activeUsers}</p>
                <p className="text-yellow-100 text-sm font-medium">Active Users</p>
              </div>
              <div className="bg-white bg-opacity-20 p-3 rounded-lg">
                <UserCheck className="h-8 w-8 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Inactive Users Card */}
        <Card className="bg-gradient-to-br from-red-500 to-red-600 text-white border-0">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-3xl font-bold">{stats.inactiveUsers}</p>
                <p className="text-red-100 text-sm font-medium">Inactive Users</p>
              </div>
              <div className="bg-white bg-opacity-20 p-3 rounded-lg">
                <UserX className="h-8 w-8 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Content Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recently Registered Table */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <span>Recently Registered</span>
                <HelpCircle className="h-4 w-4 text-gray-400" />
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Email</TableHead>
                      <TableHead>First Name</TableHead>
                      <TableHead>Last Name</TableHead>
                      <TableHead>Phone</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {recentlyRegistered.map((user, index) => (
                      <TableRow key={index} className={index % 2 === 0 ? 'bg-gray-50' : 'bg-white'}>
                        <TableCell className="font-medium text-blue-600">
                          {user.email}
                        </TableCell>
                        <TableCell>{user.firstName}</TableCell>
                        <TableCell>{user.lastName}</TableCell>
                        <TableCell>{user.phone}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Online Users Card */}
        <div>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <span>Online Users</span>
                <HelpCircle className="h-4 w-4 text-gray-400" />
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {onlineUsers.map((user, index) => (
                  <div key={index} className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-gray-200 rounded-full flex items-center justify-center">
                      <Users className="h-5 w-5 text-gray-500" />
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">{user.name}</p>
                      <p className="text-sm text-gray-500">{user.email}</p>
                    </div>
                    <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Alert, AlertDescription } from '../ui/alert';
import { Loader2, Users } from 'lucide-react';

const LoginFormRedesign = () => {
  const [formData, setFormData] = useState({
    username: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const result = await login(formData);
    
    if (result.success) {
      navigate('/dashboard');
    } else {
      setError(result.error);
    }
    
    setLoading(false);
  };

  return (
    <div className="min-h-screen flex">
      {/* Left Side - Login Form */}
      <div className="w-1/3 bg-white flex items-center justify-center p-8">
        <div className="w-full max-w-sm">
          {/* Logo/Icon */}
          <div className="flex justify-center mb-8">
            <div className="flex items-center space-x-1">
              <div className="w-4 h-4 bg-red-500 rounded-full"></div>
              <div className="w-4 h-4 bg-green-500 rounded-full"></div>
              <div className="w-4 h-4 bg-blue-500 rounded-full"></div>
              <div className="w-4 h-4 bg-orange-500 rounded-full"></div>
            </div>
          </div>
          
          {/* Title */}
          <h2 className="text-lg font-medium text-gray-900 mb-8 text-center">Login to continue</h2>
          
          {/* Error Alert */}
          {error && (
            <Alert variant="destructive" className="mb-6">
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}
          
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Email Field */}
            <div>
              <label htmlFor="username" className="block text-sm font-medium text-gray-700 mb-2">
                Email
              </label>
              <Input
                id="username"
                name="username"
                type="text"
                required
                value={formData.username}
                onChange={handleChange}
                placeholder="admin@gmail.com"
                disabled={loading}
                className="w-full h-12 px-4 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500 focus:border-green-500"
              />
            </div>
            
            {/* Password Field */}
            <div>
              <label htmlFor="password" className="block text-sm font-medium text-gray-700 mb-2">
                Password
              </label>
              <Input
                id="password"
                name="password"
                type="password"
                required
                value={formData.password}
                onChange={handleChange}
                placeholder="••••••••"
                disabled={loading}
                className="w-full h-12 px-4 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500 focus:border-green-500"
              />
            </div>
            
            {/* Login Button */}
            <Button 
              type="submit" 
              disabled={loading}
              className="w-full h-12 bg-green-600 hover:bg-green-700 text-white font-medium rounded-md transition-colors"
              data-testid="login-submit-button"
            >
              {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              Login
            </Button>
          </form>
        </div>
      </div>
      
      {/* Right Side - Background Image */}
      <div className="flex-1 relative bg-gradient-to-br from-gray-900 via-blue-900 to-gray-800">
        {/* Background Pattern */}
        <div className="absolute inset-0 overflow-hidden">
          {/* Network Pattern */}
          <div className="absolute top-1/4 left-1/4 w-64 h-64 opacity-20">
            <svg viewBox="0 0 200 200" className="w-full h-full">
              <defs>
                <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
                  <path d="M 20 0 L 0 0 0 20" fill="none" stroke="currentColor" strokeWidth="1"/>
                </pattern>
              </defs>
              <rect width="100%" height="100%" fill="url(#grid)" className="text-blue-400" />
            </svg>
          </div>
          
          {/* User Network Icons */}
          <div className="absolute top-1/3 right-1/4">
            <div className="relative">
              {/* Central User */}
              <div className="w-16 h-16 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
                <Users className="w-8 h-8 text-white" />
              </div>
              
              {/* Connected Users */}
              <div className="absolute -top-8 -left-8 w-10 h-10 bg-white bg-opacity-15 rounded-full flex items-center justify-center">
                <Users className="w-5 h-5 text-white" />
              </div>
              <div className="absolute -top-8 -right-8 w-10 h-10 bg-white bg-opacity-15 rounded-full flex items-center justify-center">
                <Users className="w-5 h-5 text-white" />
              </div>
              <div className="absolute -bottom-8 -left-8 w-10 h-10 bg-white bg-opacity-15 rounded-full flex items-center justify-center">
                <Users className="w-5 h-5 text-white" />
              </div>
              <div className="absolute -bottom-8 -right-8 w-10 h-10 bg-white bg-opacity-15 rounded-full flex items-center justify-center">
                <Users className="w-5 h-5 text-white" />
              </div>
              
              {/* Connection Lines */}
              <svg className="absolute inset-0 w-32 h-32" style={{left: '-32px', top: '-32px'}}>
                <line x1="48" y1="48" x2="24" y2="24" stroke="rgba(255,255,255,0.3)" strokeWidth="1" />
                <line x1="48" y1="48" x2="72" y2="24" stroke="rgba(255,255,255,0.3)" strokeWidth="1" />
                <line x1="48" y1="48" x2="24" y2="72" stroke="rgba(255,255,255,0.3)" strokeWidth="1" />
                <line x1="48" y1="48" x2="72" y2="72" stroke="rgba(255,255,255,0.3)" strokeWidth="1" />
              </svg>
            </div>
          </div>
          
          {/* World Map Silhouette */}
          <div className="absolute bottom-0 left-0 w-full h-1/2 opacity-10">
            <svg viewBox="0 0 400 200" className="w-full h-full">
              <path d="M50,100 Q100,80 150,100 T250,100 Q300,120 350,100" 
                    fill="none" 
                    stroke="currentColor" 
                    strokeWidth="2" 
                    className="text-blue-300" />
            </svg>
          </div>
          
          {/* Abstract Circles */}
          <div className="absolute top-1/2 left-1/3 w-32 h-32 bg-blue-500 bg-opacity-10 rounded-full animate-pulse"></div>
          <div className="absolute top-3/4 right-1/3 w-24 h-24 bg-green-500 bg-opacity-10 rounded-full animate-pulse delay-1000"></div>
          <div className="absolute top-1/4 right-1/2 w-20 h-20 bg-purple-500 bg-opacity-10 rounded-full animate-pulse delay-500"></div>
        </div>
        
        {/* Gradient Overlay */}
        <div className="absolute inset-0 bg-gradient-to-t from-gray-900 via-transparent to-transparent"></div>
      </div>
    </div>
  );
};

export default LoginFormRedesign;
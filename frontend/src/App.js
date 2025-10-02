import React from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";

// Layout Components
import Navbar from "./components/Layout/Navbar";

// Auth Components
import LoginForm from "./components/Auth/LoginForm";
import RegisterForm from "./components/Auth/RegisterForm";
import ProtectedRoute from "./components/Auth/ProtectedRoute";

// Dashboard Components
import Dashboard from "./components/Dashboard/Dashboard";

// Admin Components
import UserManagement from "./components/Admin/UserManagement";

// Talent Components
import TalentSearchDashboard from "./components/Talent/TalentSearchDashboard";

// Shop Components
import ShopManagement from "./components/Shop/ShopManagement";

// Layout wrapper for authenticated pages
const AuthenticatedLayout = ({ children }) => {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main>{children}</main>
    </div>
  );
};

// Dashboard Router Component
const DashboardRouter = () => {
  const { user } = useAuth();
  
  // Route to different main dashboards based on user role
  if (user?.role === 'owner') {
    return <TalentSearchDashboard />;
  }
  
  return <Dashboard />;
}; 

// Main App Routes
const AppRoutes = () => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <Routes>
      {/* Public Routes */}
      <Route 
        path="/login" 
        element={
          isAuthenticated() ? 
          <Navigate to="/dashboard" replace /> : 
          <LoginForm />
        } 
      />
      <Route 
        path="/register" 
        element={
          isAuthenticated() ? 
          <Navigate to="/dashboard" replace /> : 
          <RegisterForm />
        } 
      />

      {/* Protected Routes */}
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <AuthenticatedLayout>
              {/* Route to different dashboards based on user role */}
              {(() => {
                const { user } = useAuth();
                if (user?.role === 'owner') {
                  return <TalentSearchDashboard />;
                }
                return <Dashboard />;
              })()}
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      {/* Admin Routes */}
      <Route
        path="/users"
        element={
          <ProtectedRoute roles={['admin']}>
            <AuthenticatedLayout>
              <UserManagement />
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      <Route
        path="/shops"
        element={
          <ProtectedRoute roles={['admin', 'owner', 'shop']}>
            <AuthenticatedLayout>
              <div className="container mx-auto p-6">
                <h1 className="text-2xl font-bold mb-4">Shop Management</h1>
                <p className="text-gray-600">Shop management interface coming soon...</p>
              </div>
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      {/* Owner Routes */}
      <Route
        path="/vehicles"
        element={
          <ProtectedRoute roles={['owner', 'admin']}>
            <AuthenticatedLayout>
              <div className="container mx-auto p-6">
                <h1 className="text-2xl font-bold mb-4">Vehicle Management</h1>
                <p className="text-gray-600">Vehicle management interface coming soon...</p>
              </div>
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      <Route
        path="/feedback"
        element={
          <ProtectedRoute roles={['owner', 'shop', 'admin']}>
            <AuthenticatedLayout>
              <div className="container mx-auto p-6">
                <h1 className="text-2xl font-bold mb-4">Feedback Management</h1>
                <p className="text-gray-600">Feedback interface coming soon...</p>
              </div>
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      {/* Company Routes */}
      <Route
        path="/owners"
        element={
          <ProtectedRoute roles={['company', 'admin']}>
            <AuthenticatedLayout>
              <div className="container mx-auto p-6">
                <h1 className="text-2xl font-bold mb-4">Find Owners</h1>
                <p className="text-gray-600">Owner directory coming soon...</p>
              </div>
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      <Route
        path="/contact-requests"
        element={
          <ProtectedRoute roles={['company', 'owner', 'admin']}>
            <AuthenticatedLayout>
              <div className="container mx-auto p-6">
                <h1 className="text-2xl font-bold mb-4">Contact Requests</h1>
                <p className="text-gray-600">Contact requests interface coming soon...</p>
              </div>
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      {/* Notifications */}
      <Route
        path="/notifications"
        element={
          <ProtectedRoute>
            <AuthenticatedLayout>
              <div className="container mx-auto p-6">
                <h1 className="text-2xl font-bold mb-4">Notifications</h1>
                <p className="text-gray-600">Notifications interface coming soon...</p>
              </div>
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      {/* Profile */}
      <Route
        path="/profile"
        element={
          <ProtectedRoute>
            <AuthenticatedLayout>
              <div className="container mx-auto p-6">
                <h1 className="text-2xl font-bold mb-4">Profile Settings</h1>
                <p className="text-gray-600">Profile settings coming soon...</p>
              </div>
            </AuthenticatedLayout>
          </ProtectedRoute>
        }
      />

      {/* Root redirect */}
      <Route
        path="/"
        element={
          isAuthenticated() ? 
          <Navigate to="/dashboard" replace /> : 
          <Navigate to="/login" replace />
        }
      />

      {/* 404 Route */}
      <Route
        path="*"
        element={
          <div className="min-h-screen flex items-center justify-center bg-gray-50">
            <div className="text-center">
              <h1 className="text-4xl font-bold text-gray-900 mb-4">404</h1>
              <p className="text-gray-600 mb-4">Page not found</p>
              <button 
                onClick={() => window.history.back()}
                className="text-blue-600 hover:text-blue-500"
              >
                Go back
              </button>
            </div>
          </div>
        }
      />
    </Routes>
  );
};

function App() {
  return (
    <div className="App">
      <AuthProvider>
        <BrowserRouter>
          <AppRoutes />
        </BrowserRouter>
      </AuthProvider>
    </div>
  );
}

export default App;

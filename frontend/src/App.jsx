import { useState } from "react";
import { Routes, Route, Navigate,} from "react-router-dom";
import Sidebar from "./components/layout/sidebar";
import Topbar from "./components/layout/Topbar";
import Dashboard from "./components/pages/Dashboard";

import Login from "./components/pages/Login";
import SelectSchool from "./components/pages/SelectSchool";
import ProtectedRoute from "./components/auth/ProtectedRoute";

import { useAuth } from "./context/AuthContext";



function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { logout, user, school } = useAuth();

  return (
    <div className="app-layout">
      <Sidebar
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="main-content">
        <Topbar
          onMenuClick={() => setSidebarOpen(true)}
          onLogout={logout}
          user={user}
          school={school}
        />

        <Dashboard />
      </main>
    </div>
  );
}

export default function App() {
  const { accessToken, pendingToken } = useAuth();

  return (
    <Routes>
      <Route
        path="/login"
        element={
          accessToken
            ? <Navigate to="/dashboard" replace />
            : pendingToken
              ? <Navigate to="/select-school" replace />
              : <Login />
        }
      />

      <Route
        path="/select-school"
        element={<SelectSchool />}
      />

      <Route element={<ProtectedRoute />}>
        <Route
          path="/dashboard"
          element={<DashboardLayout />}
        />
      </Route>

      <Route
        path="/"
        element={
          <Navigate
            to={
              accessToken
                ? "/dashboard"
                : pendingToken
                  ? "/select-school"
                  : "/login"
            }
            replace
          />
        }
      />

      <Route
        path="*"
        element={<Navigate to="/" replace />}
      />
    </Routes>
  );
}
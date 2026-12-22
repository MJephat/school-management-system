import {
  Menu,
  Search,
  Bell,
  ChevronDown,
  LogOut,
  School,
} from "lucide-react";

import { useNavigate } from "react-router-dom";

export default function Topbar({
  onMenuClick,
  onLogout,
  user,
  school,
}) {
  const navigate = useNavigate();

  const fullName = user
    ? `${user.first_name} ${user.last_name}`
    : "User";

  const initials = user
    ? `${user.first_name?.[0] || ""}${user.last_name?.[0] || ""}`.toUpperCase()
    : "U";

  const roles = school?.roles || [];

  function handleLogout() {
    onLogout();
    navigate("/login", { replace: true });
  }

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="menu-toggle"
          onClick={onMenuClick}
          aria-label="Open navigation"
        >
          <Menu size={23} />
        </button>

        <div className="breadcrumb">
          <span>Pages</span>
          <span>/</span>
          <strong>Dashboard</strong>
        </div>
      </div>

      <div className="topbar-right">
        {school && (
          <div className="current-school">
            <School size={17} />
            <span>{school.name}</span>
          </div>
        )}

        <div className="search-box">
          <Search size={18} />
          <input placeholder="Search anything..." />
          <span>Ctrl K</span>
        </div>

        <button
          className="notification-button"
          aria-label="Notifications"
        >
          <Bell size={20} />
          <span className="notification-dot" />
        </button>

        <div className="user-profile">
          <div className="user-avatar">{initials}</div>

          <div className="user-info">
            <strong>{fullName}</strong>
            <span>
              {roles.length > 0
                ? roles.join(", ").replaceAll("_", " ")
                : "School member"}
            </span>
          </div>

          <button
            type="button"
            className="profile-logout"
            onClick={handleLogout}
            title="Sign out"
            aria-label="Sign out"
          >
            <LogOut size={18} />
          </button>
        </div>
      </div>
    </header>
  );
}
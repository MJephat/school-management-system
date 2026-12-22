
import {
  LayoutDashboard,
  Users,
  GraduationCap,
  UserRound,
  BookOpen,
  CalendarDays,
  ClipboardCheck,
  FileText,
  Wallet,
  Settings,
  ShieldCheck,
  X,
  School,
} from 'lucide-react'

const menuGroups = [
  {
    title: 'MAIN MENU',
    items: [
      { label: 'Dashboard', icon: LayoutDashboard, active: true },
      { label: 'Students', icon: GraduationCap },
      { label: 'Guardians', icon: Users },
      { label: 'Staff & Teachers', icon: UserRound },
    ],
  },
  {
    title: 'ACADEMICS',
    items: [
      { label: 'Classes & Subjects', icon: BookOpen },
      { label: 'Timetable', icon: CalendarDays },
      { label: 'Attendance', icon: ClipboardCheck },
      { label: 'Examinations', icon: FileText },
      { label: 'Report Cards', icon: GraduationCap },
    ],
  },
  {
    title: 'FINANCE',
    items: [
      { label: 'Fees & Payments', icon: Wallet },
    ],
  },
  {
    title: 'ADMINISTRATION',
    items: [
      { label: 'User Management', icon: ShieldCheck },
      { label: 'Settings', icon: Settings },
    ],
  },
]

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && (
        <div className="sidebar-overlay" onClick={onClose} />
      )}

      <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>
        <div className="sidebar-brand">
          <div className="brand-icon">
            <School size={24} />
          </div>

          <div className="brand-text">
            <h2>EduManage</h2>
            <span>School Management</span>
          </div>

          <button className="mobile-close" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <div className="school-switcher">
          <div className="school-avatar">GH</div>
          <div className="school-details">
            <strong>Greenwood High</strong>
            <span>Administrator</span>
          </div>
        </div>

        <nav className="sidebar-navigation">
          {menuGroups.map((group) => (
            <div className="menu-group" key={group.title}>
              <p className="menu-heading">{group.title}</p>

              {group.items.map((item) => {
                const Icon = item.icon

                return (
                  <button
                    key={item.label}
                    className={`menu-item ${item.active ? 'active' : ''}`}
                    onClick={onClose}
                  >
                    <Icon size={19} />
                    <span>{item.label}</span>
                  </button>
                )
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="sidebar-footer-icon">
            <School size={20} />
          </div>
          <div>
            <strong>EduManage SaaS</strong>
            <span>Version 1.0.0</span>
          </div>
        </div>
      </aside>
    </>
  )
}

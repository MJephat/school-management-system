
import {
  Users,
  GraduationCap,
  UserRound,
  Wallet,
  ArrowUpRight,
  ArrowDownRight,
  CalendarDays,
  Clock,
  MoreHorizontal,
} from 'lucide-react'

const statistics = [
  {
    title: 'Total Students',
    value: '1,248',
    change: '+12.5%',
    description: 'Compared to last term',
    icon: GraduationCap,
    color: 'blue',
    positive: true,
  },
  {
    title: 'Teaching Staff',
    value: '86',
    change: '+4.2%',
    description: 'Compared to last term',
    icon: Users,
    color: 'purple',
    positive: true,
  },
  {
    title: 'Non-Teaching Staff',
    value: '24',
    change: '+2.1%',
    description: 'Compared to last term',
    icon: UserRound,
    color: 'orange',
    positive: true,
  },
  {
    title: 'Fee Collection',
    value: 'KES 2.4M',
    change: '-3.4%',
    description: 'Compared to last term',
    icon: Wallet,
    color: 'green',
    positive: false,
  },
]

const activities = [
  {
    title: 'New student registered',
    detail: 'A new student was added to Form 1 East.',
    time: '10 minutes ago',
    color: 'blue',
  },
  {
    title: 'Fee payment received',
    detail: 'Payment of KES 15,000 recorded.',
    time: '35 minutes ago',
    color: 'green',
  },
  {
    title: 'Attendance submitted',
    detail: 'Form 3 West attendance was submitted.',
    time: '1 hour ago',
    color: 'purple',
  },
  {
    title: 'Examination created',
    detail: 'End of Term 1 examination was created.',
    time: '2 hours ago',
    color: 'orange',
  },
]

const events = [
  {
    day: '23',
    month: 'DEC',
    title: 'Staff Meeting',
    detail: 'School Conference Room',
    time: '09:00 AM',
  },
  {
    day: '05',
    month: 'JAN',
    title: 'Opening Day',
    detail: 'All students report',
    time: '08:00 AM',
  },
  {
    day: '12',
    month: 'JAN',
    title: 'Academic Review',
    detail: 'Academic department',
    time: '10:00 AM',
  },
]

function StatCard({ item }) {
  const Icon = item.icon

  return (
    <div className="stat-card">
      <div className="stat-card-top">
        <div className={`stat-icon ${item.color}`}>
          <Icon size={22} />
        </div>

        <button className="more-button" aria-label="More options">
          <MoreHorizontal size={20} />
        </button>
      </div>

      <p className="stat-title">{item.title}</p>
      <h2 className="stat-value">{item.value}</h2>

      <div className="stat-bottom">
        <span className={item.positive ? 'trend-up' : 'trend-down'}>
          {item.positive
            ? <ArrowUpRight size={15} />
            : <ArrowDownRight size={15} />}
          {item.change}
        </span>
        <span className="stat-description">{item.description}</span>
      </div>
    </div>
  )
}

export default function Dashboard() {
  return (
    <div className="dashboard-page">
      <div className="page-heading">
        <div>
          <h1>Dashboard Overview</h1>
          <p>Welcome back! Here's what's happening at your school.</p>
        </div>

        <button className="date-button">
          <CalendarDays size={17} />
          Academic Year 2026
        </button>
      </div>

      <section className="stats-grid">
        {statistics.map((item) => (
          <StatCard key={item.title} item={item} />
        ))}
      </section>

      <section className="dashboard-grid">
        <div className="panel activity-panel">
          <div className="panel-heading">
            <div>
              <h3>Recent Activity</h3>
              <p>Latest updates from your school</p>
            </div>

            <button className="text-button">View all</button>
          </div>

          <div className="activity-list">
            {activities.map((activity, index) => (
              <div className="activity-item" key={index}>
                <div className={`activity-indicator ${activity.color}`} />
                <div className="activity-content">
                  <strong>{activity.title}</strong>
                  <p>{activity.detail}</p>
                  <span>{activity.time}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="panel events-panel">
          <div className="panel-heading">
            <div>
              <h3>Upcoming Events</h3>
              <p>Important school activities</p>
            </div>

            <button className="text-button">View calendar</button>
          </div>

          <div className="events-list">
            {events.map((event) => (
              <div className="event-item" key={event.title}>
                <div className="event-date">
                  <strong>{event.day}</strong>
                  <span>{event.month}</span>
                </div>

                <div className="event-details">
                  <strong>{event.title}</strong>
                  <span>{event.detail}</span>
                  <small>
                    <Clock size={13} />
                    {event.time}
                  </small>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <div className="dashboard-note">
        <div>
          <strong>Dashboard preview</strong>
          <p>
            These figures and activities are sample data. We'll connect
            the dashboard to your FastAPI backend in a later milestone.
          </p>
        </div>
      </div>
    </div>
  )
}

import { useLocation, Link } from 'react-router-dom'

const links = [
  { to: '/',         label: 'Home',     icon: '🏠' },
  { to: '/search',   label: 'Search',   icon: '🔍' },
  { to: '/evaluate', label: 'Evaluate', icon: '📊' },
]

export default function Navbar() {
  const { pathname } = useLocation()

  return (
    <nav className="navbar">
      <div className="navbar-inner">
        <Link to="/" className="navbar-logo">📄 ISR Research</Link>
        <div className="navbar-nav">
          {links.map(l => (
            <Link
              key={l.to}
              to={l.to}
              className={`nav-link ${pathname === l.to ? 'active' : ''}`}
            >
              {l.icon} <span>{l.label}</span>
            </Link>
          ))}
        </div>
      </div>
    </nav>
  )
}

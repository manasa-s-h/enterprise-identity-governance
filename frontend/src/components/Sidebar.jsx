
const navigation = [
  {
    section: 'MAIN MENU',
    items: [
      { name: 'Overview', icon: '◫' },
      { name: 'Employees', icon: '♙' },
      { name: 'Roles & Permissions', icon: '◈' },
      { name: 'Access Requests', icon: '⇄' },
      { name: 'Access Reviews', icon: '☑' },
    ],
  },
  {
    section: 'SECURITY',
    items: [
      { name: 'Zero Trust Policies', icon: '⬡' },
      { name: 'Audit Logs', icon: '▤' },
      { name: 'Organizational Hierarchy', icon: '⌘' },
    ],
  },
]

function Sidebar({
  activePage,
  setActivePage,
  pendingRequestCount,
  pendingReviewCount,
  username,
  canViewAuditLogs,
  onLogout,
}) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">◆</div>
        <div>
          <h2>
            IDENTITY<span>GUARD</span>
          </h2>
          <p>Enterprise Security Platform</p>
        </div>
      </div>

      <div className="workspace">
        <div className="workspace-avatar">E</div>
        <div className="workspace-info">
          <strong>Enterprise Workspace</strong>
          <span>Administrator</span>
        </div>
        <span className="workspace-arrow">⌄</span>
      </div>

      <nav className="navigation">
        {navigation.map((group) => (
          <div className="nav-group" key={group.section}>
            <p className="nav-heading">{group.section}</p>

            {group.items
              .filter(
                (item) =>
                  item.name !== 'Audit Logs' || canViewAuditLogs !== false
              )
              .map((item) => (
                <button
                  key={item.name}
                  className={`nav-item ${
                    activePage === item.name ? 'active' : ''
                  }`}
                  onClick={() => setActivePage(item.name)}
                >
                  <span className="nav-icon">{item.icon}</span>
                  <span>{item.name}</span>

                  {item.name === 'Access Requests' &&
                    pendingRequestCount > 0 && (
                      <span className="nav-count">
                        {pendingRequestCount}
                      </span>
                    )}

                  {item.name === 'Access Reviews' &&
                    pendingReviewCount > 0 && (
                      <span className="nav-count">
                        {pendingReviewCount}
                      </span>
                    )}
                </button>
              ))}
          </div>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="security-status">
          <span className="status-dot"></span>
          <div>
            <strong>Security status</strong>
            <p>Platform operational</p>
          </div>
        </div>

        <div className="profile">
          <div className="profile-avatar">A</div>
          <div className="profile-info">
            <strong>{username || 'Admin User'}</strong>
            <span>System Administrator</span>
          </div>
          <button
            className="profile-menu"
            onClick={onLogout}
            title="Sign out"
            aria-label="Sign out"
          >
            ↪
          </button>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar


import { useState } from 'react'

const API_URL = 'http://localhost:8001'

// Displays one employee and allows their reporting structure to expand.
function HierarchyNode({ employee, token, initialChildren = null, isRoot = false }) {
  const [children, setChildren] = useState(initialChildren || [])
  const [expanded, setExpanded] = useState(isRoot)
  const [loaded, setLoaded] = useState(initialChildren !== null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function toggleReports() {
    if (expanded) {
      setExpanded(false)
      return
    }

    if (loaded) {
      setExpanded(true)
      return
    }

    setLoading(true)
    setError('')

    try {
      const response = await fetch(
        `${API_URL}/employees/${encodeURIComponent(employee.employee_id)}/direct-reports`,
        {
          headers: token
            ? { Authorization: `Bearer ${token}` }
            : {},
          credentials: token ? 'same-origin' : 'include',
         }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to load direct reports.')
      }

      setChildren(data)
      setLoaded(true)
      setExpanded(true)
    } catch (err) {
      setError(err.message || 'Unable to load direct reports.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ marginLeft: isRoot ? '0' : '28px', marginTop: '12px' }}>
      <div
        style={{
          border: '1px solid #dbe2ea',
          borderRadius: '10px',
          padding: '14px',
          background: '#ffffff',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: '12px',
          flexWrap: 'wrap',
        }}
      >
        <div>
          <strong>
            {employee.first_name} {employee.last_name}
          </strong>
          <p style={{ margin: '5px 0', color: '#64748b' }}>
            {employee.employee_id} · {employee.job_title || 'No job title'}
          </p>
          <p style={{ margin: '0', color: '#64748b', fontSize: '13px' }}>
            {employee.department || 'No department'} ·{' '}
            {employee.is_active ? 'ACTIVE' : 'INACTIVE'}
          </p>
        </div>

        <button
          type="button"
          className="secondary-button"
          onClick={toggleReports}
          disabled={loading}
        >
          {loading
            ? 'Loading...'
            : expanded
              ? 'Collapse'
              : loaded
                ? `Expand (${children.length})`
                : 'Load Reports'}
        </button>
      </div>

      {error && (
        <div className="assignment-error" style={{ marginTop: '8px' }}>
          {error}
        </div>
      )}

      {expanded && (
        <div
          style={{
            marginLeft: '12px',
            paddingLeft: '12px',
            borderLeft: '2px solid #cbd5e1',
          }}
        >
          {children.length === 0 ? (
            <p style={{ color: '#64748b', margin: '12px 0' }}>
              No direct reports.
            </p>
          ) : (
            children.map((child) => (
              <HierarchyNode
                key={child.id}
                employee={child}
                token={token}
              />
            ))
          )}
        </div>
      )}
    </div>
  )
}

function OrganizationalHierarchy({ token, employees }) {
  const [managerId, setManagerId] = useState('EMP004')
  const [directReports, setDirectReports] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [loaded, setLoaded] = useState(false)

  async function loadHierarchy() {
    if (!managerId) {
      setError('Please select a manager.')
      return
    }

    setLoading(true)
    setError('')
    setLoaded(false)
    setDirectReports([])

    try {
      const response = await fetch(
        `${API_URL}/employees/${encodeURIComponent(managerId)}/direct-reports`,
         {
           headers: token
              ? { Authorization: `Bearer ${token}` }
              : {},
           credentials: token ? 'same-origin' : 'include',
         }
      )

      const data = await response.json()

      if (response.status === 401) {
        setError('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to load reporting hierarchy.')
      }

      setDirectReports(data)
      setLoaded(true)
    } catch (err) {
      setError(err.message || 'Unable to load reporting hierarchy.')
    } finally {
      setLoading(false)
    }
  }

  const selectedManager = employees.find(
    (employee) => employee.employee_id === managerId
  )

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <h2>Organizational Hierarchy</h2>
          <p>
            Explore employee reporting relationships across multiple levels.
          </p>
        </div>

        <span className="sample-label">LIVE BACKEND DATA</span>
      </div>

      <div className="review-information">
        <strong>Reporting structure</strong>
        <p>
          Select an employee to view their direct reports. Expand each employee
          to explore additional reporting levels.
        </p>
      </div>

      <div className="create-employee-form">
        <div className="create-field">
          <label htmlFor="hierarchy-manager">Select Manager</label>

          <select
            id="hierarchy-manager"
            value={managerId}
            onChange={(event) => {
              setManagerId(event.target.value)
              setDirectReports([])
              setLoaded(false)
              setError('')
            }}
          >
            <option value="">Select an employee</option>

            {employees
              .filter((employee) => employee.is_active)
              .map((employee) => (
                <option
                  key={employee.id}
                  value={employee.employee_id}
                >
                  {employee.first_name} {employee.last_name} (
                  {employee.employee_id})
                </option>
              ))}
          </select>
        </div>

        <div className="create-employee-actions">
          <button
            type="button"
            className="primary-button"
            onClick={loadHierarchy}
            disabled={loading || !managerId}
          >
            {loading ? 'Loading...' : 'Load Hierarchy'}
          </button>

          <button
            type="button"
            className="secondary-button"
            onClick={loadHierarchy}
            disabled={loading || !managerId}
          >
            Refresh
          </button>
        </div>
      </div>

      {error && (
        <div className="assignment-error">
          {error}
        </div>
      )}

      {selectedManager && (
        <div className="section-heading">
          <div>
            <h2>Reporting Structure</h2>
            <p>
              Selected manager: {selectedManager.first_name}{' '}
              {selectedManager.last_name} ({selectedManager.employee_id})
            </p>
          </div>
        </div>
      )}

      {loaded && selectedManager && (
        <>
          <div className="stats-grid">
            <article className="stat-card">
              <div className="stat-top">
                <span>Direct Reports</span>
                <span className="stat-icon purple">♙</span>
              </div>
              <h3>{directReports.length}</h3>
              <p className="stat-description">
                Employees reporting directly to this manager
              </p>
            </article>

            <article className="stat-card">
              <div className="stat-top">
                <span>Active Reports</span>
                <span className="stat-icon green">✓</span>
              </div>
              <h3>
                {directReports.filter((employee) => employee.is_active).length}
              </h3>
              <p className="stat-description">
                Active direct reports
              </p>
            </article>
          </div>

          <div className="section-heading">
            <div>
              <h2>Organization Tree</h2>
              <p>
                Select Expand or Load Reports on an employee to view the next
                reporting level.
              </p>
            </div>
          </div>

          <HierarchyNode
            key={selectedManager.employee_id}
            employee={selectedManager}
            token={token}
            initialChildren={directReports}
            isRoot={true}
          />
        </>
      )}
    </section>
  )
}

export default OrganizationalHierarchy

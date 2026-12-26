
import { useState } from 'react'

const API_URL = 'http://127.0.0.1:8001'

function EmployeeDeactivation({
  employee,
  token,
  onDeactivated,
}) {
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState(null)

  const handleDeactivate = async () => {
    const confirmed = window.confirm(
      `Are you sure you want to deactivate ${employee.first_name} ${employee.last_name} (${employee.employee_id})?`
    )

    if (!confirmed) return

    setLoading(true)
    setMessage(null)

    try {
      const response = await fetch(
        `${API_URL}/employees/${employee.employee_id}/deactivate`,
        {
          method: 'PATCH',
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      )

      const data = await response.json().catch(() => ({}))

      if (!response.ok) {
        throw new Error(
          data.detail || 'Employee deactivation failed.'
        )
      }

      setMessage({
        type: 'success',
        text: data.message || 'Employee deactivated successfully.',
      })

      if (onDeactivated) {
        await onDeactivated()
      }
    } catch (error) {
      setMessage({
        type: 'error',
        text: error.message,
      })
    } finally {
      setLoading(false)
    }
  }

  if (!employee.is_active) {
    return <span className="no-role-label">Inactive</span>
  }

  return (
    <div className="employee-deactivation">
      <button
        type="button"
        className="secondary-button"
        onClick={handleDeactivate}
        disabled={loading || !token}
      >
        {loading ? 'Deactivating...' : 'Deactivate'}
      </button>

      {message && (
        <p
          className={
            message.type === 'success'
              ? 'assignment-success'
              : 'assignment-error'
          }
        >
          {message.text}
        </p>
      )}
    </div>
  )
}

export default EmployeeDeactivation

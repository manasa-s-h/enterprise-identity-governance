import { useEffect, useState } from 'react'
import './App.css'
import OrganizationalHierarchy from './OrganizationalHierarchy'
import Sidebar from './components/Sidebar'
import EmployeeDeactivation from './components/EmployeeDeactivation'
import keycloak from './keycloak'

const API_URL = 'http://localhost:8001'

const emptyEmployeeForm = {
  employee_id: '',
  first_name: '',
  last_name: '',
  email: '',
  department: '',
  job_title: '',
  manager_id: '',
}

const emptyEditForm = {
  department: '',
  job_title: '',
}

function App() {
  const [activePage, setActivePage] = useState('Overview')

  // Authentication
  const [token, setToken] = useState(
    () => sessionStorage.getItem('access_token') || ''
  )
  const [bffAuthenticated, setBffAuthenticated] = useState(false)
  const [authChecking, setAuthChecking] = useState(true)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [loginError, setLoginError] = useState('')
  const [loading, setLoading] = useState(false)

  // Employees
  const [employees, setEmployees] = useState([])
  const [employeesLoading, setEmployeesLoading] = useState(false)
  const [employeeError, setEmployeeError] = useState('')

  // Create employee
  const [showCreateEmployee, setShowCreateEmployee] = useState(false)
  const [employeeForm, setEmployeeForm] = useState(emptyEmployeeForm)
  const [creatingEmployee, setCreatingEmployee] = useState(false)
  const [createEmployeeMessage, setCreateEmployeeMessage] = useState(null)

  // Edit employee
  const [editingEmployeeId, setEditingEmployeeId] = useState('')
  const [editEmployeeForm, setEditEmployeeForm] = useState(emptyEditForm)
  const [savingEmployeeEdit, setSavingEmployeeEdit] = useState(false)
  const [loadingEmployeeEdit, setLoadingEmployeeEdit] = useState(false)
  const [editEmployeeMessage, setEditEmployeeMessage] = useState(null)

  // Employee roles
  const [employeeRoles, setEmployeeRoles] = useState({})
  const [employeeRolesLoading, setEmployeeRolesLoading] = useState(false)
  const [employeeRolesError, setEmployeeRolesError] = useState('')
  const [selectedRoleByEmployee, setSelectedRoleByEmployee] = useState({})
  const [assigningEmployeeId, setAssigningEmployeeId] = useState('')
  const [removingRoleKey, setRemovingRoleKey] = useState('')
  const [assignmentMessages, setAssignmentMessages] = useState({})

  // Roles and permissions
  const [roles, setRoles] = useState([])
  const [rolesLoading, setRolesLoading] = useState(false)
  const [rolesError, setRolesError] = useState('')
  const [permissions, setPermissions] = useState([])
  const [permissionsLoading, setPermissionsLoading] = useState(false)
  const [permissionsError, setPermissionsError] = useState('')
  const [rolePermissions, setRolePermissions] = useState([])
  const [rolePermissionsLoading, setRolePermissionsLoading] = useState(false)
  const [rolePermissionsError, setRolePermissionsError] = useState('')

  // Access requests
  const [accessRequests, setAccessRequests] = useState([])
  const [accessRequestsLoading, setAccessRequestsLoading] = useState(false)
  const [accessRequestsError, setAccessRequestsError] = useState('')
  const [processingRequestId, setProcessingRequestId] = useState(null)
  const [requestMessage, setRequestMessage] = useState(null)

  // Access reviews
  const [accessReviews, setAccessReviews] = useState([])
  const [accessReviewsLoading, setAccessReviewsLoading] = useState(false)
  const [accessReviewsError, setAccessReviewsError] = useState('')
  const [processingReviewId, setProcessingReviewId] = useState(null)
  const [reviewMessage, setReviewMessage] = useState(null)
  const [reviewComments, setReviewComments] = useState({})

  // Audit logs
  const [auditLogs, setAuditLogs] = useState([])
  const [auditLogsLoading, setAuditLogsLoading] = useState(false)
  const [auditLogsError, setAuditLogsError] = useState('')

  // Zero Trust evaluation
  const [zeroTrustPermission, setZeroTrustPermission] = useState('')
  const [zeroTrustDeviceTrusted, setZeroTrustDeviceTrusted] = useState('true')
  const [zeroTrustRiskLevel, setZeroTrustRiskLevel] = useState('LOW')
  const [zeroTrustLoading, setZeroTrustLoading] = useState(false)
  const [zeroTrustError, setZeroTrustError] = useState('')
  const [zeroTrustResult, setZeroTrustResult] = useState(null)

  // Access request metrics
  const pendingRequestCount = accessRequests.filter(
    (request) => request.status === 'PENDING'
  ).length

  const approvedRequestCount = accessRequests.filter(
    (request) => request.status === 'APPROVED'
  ).length

  const rejectedRequestCount = accessRequests.filter(
    (request) => request.status === 'REJECTED'
  ).length

  // Access review metrics (assigned to the signed-in reviewer)
  const pendingReviewCount = accessReviews.filter(
    (review) => review.decision === 'PENDING'
  ).length

  const approvedReviewCount = accessReviews.filter(
    (review) => review.decision === 'APPROVED'
  ).length

  const revokedReviewCount = accessReviews.filter(
    (review) => review.decision === 'REVOKED'
  ).length

  // Zero Trust metrics from recorded audit events
  const zeroTrustAllowCount = auditLogs.filter(
    (log) => log.action === 'ZERO_TRUST_ALLOW'
  ).length

  const zeroTrustDenyCount = auditLogs.filter(
    (log) => log.action === 'ZERO_TRUST_DENY'
  ).length

  // Employee statistics
  const totalEmployees = employees.length

  const activeEmployees = employees.filter(
    (employee) => employee.is_active
  ).length

  const inactiveEmployees = totalEmployees - activeEmployees

  // Show unavailable metrics instead of incorrectly displaying zero.
  function metricValue(isLoading, error, value) {
    if (isLoading) return '...'
    if (error) return '—'
    return value
  }
  async function handleLogout(message = '') {
    const authProvider = sessionStorage.getItem('auth_provider')
        // Delete the backend-managed BFF session and clear its cookie.
    try {
      const response = await fetch(`${API_URL}/auth/keycloak/logout`, {
        method: 'POST',
        credentials: 'include',
      })

      if (!response.ok) {
        console.error('BFF logout failed:', response.status)
      }
    } catch (error) {
      console.error('BFF logout request failed:', error)
    }

    sessionStorage.removeItem('access_token')
    sessionStorage.removeItem('auth_provider')

    setToken('')
    setBffAuthenticated(false)
    setEmployees([])
    setEmployeeRoles({})
    setSelectedRoleByEmployee({})
    setAssignmentMessages({})
    setRemovingRoleKey('')
    setRoles([])
    setPermissions([])
    setRolePermissions([])

    setAccessRequests([])
    setAccessRequestsLoading(false)
    setAccessRequestsError('')
    setProcessingRequestId(null)
    setRequestMessage(null)

    setAccessReviews([])
    setAccessReviewsLoading(false)
    setAccessReviewsError('')
    setProcessingReviewId(null)
    setReviewMessage(null)
    setReviewComments({})

    setAuditLogs([])
    setAuditLogsLoading(false)
    setAuditLogsError('')

    setZeroTrustPermission('')
    setZeroTrustDeviceTrusted('true')
    setZeroTrustRiskLevel('LOW')
    setZeroTrustLoading(false)
    setZeroTrustError('')
    setZeroTrustResult(null)

    setEmployeeError('')
    setEmployeeRolesError('')
    setRolesError('')
    setPermissionsError('')
    setRolePermissionsError('')
    setShowCreateEmployee(false)
    setEmployeeForm(emptyEmployeeForm)
    setCreateEmployeeMessage(null)
    setEditingEmployeeId('')
    setEditEmployeeForm(emptyEditForm)
    setEditEmployeeMessage(null)
    setUsername('')
    setPassword('')
    setLoginError(message)
    setActivePage('Overview')
        if (authProvider === 'keycloak') {
      keycloak.logout({
        redirectUri: window.location.origin,
      })
    }
  }
    // Automatically refresh Keycloak access tokens
  useEffect(() => {
    if (sessionStorage.getItem('auth_provider') !== 'keycloak') {
      return
    }

    const refreshInterval = setInterval(async () => {
      try {
        const refreshed = await keycloak.updateToken(30)

        if (refreshed && keycloak.token) {
          sessionStorage.setItem('access_token', keycloak.token)
          setToken(keycloak.token)
        }
      } catch (error) {
        console.error('Keycloak token refresh failed:', error)
        handleLogout('Your session has expired. Please sign in again.')
      }
    }, 20000)

    return () => clearInterval(refreshInterval)
  }, [])
  // Shared API request handler for local JWT and Keycloak BFF authentication
async function apiFetch(url, options = {}, accessToken = token) {
  const headers = {
    ...options.headers,
  }

  if (accessToken) {
    headers.Authorization = `Bearer ${accessToken}`
  }

  return fetch(url, {
    ...options,
    headers,
    credentials: accessToken ? 'same-origin' : 'include',
  })
}
  // Load employee role assignments
  async function loadEmployeeRoles(accessToken, employeeList) {
    if (!employeeList || employeeList.length === 0) {
      setEmployeeRoles({})
      return
    }

    setEmployeeRolesLoading(true)
    setEmployeeRolesError('')

    try {
      const results = await Promise.all(
        employeeList.map(async (employee) => {
          const response = await apiFetch(
            `${API_URL}/roles/employee/${employee.employee_id}`,
            {},
            accessToken
          )

          if (response.status === 401) {
            throw new Error('SESSION_EXPIRED')
          }

          if (!response.ok) {
            return {
              employeeId: employee.employee_id,
              roles: [],
              error: `Unable to load roles for ${employee.employee_id}.`,
            }
          }

          const data = await response.json()

          return {
            employeeId: employee.employee_id,
            roles: data.roles || [],
            error: '',
          }
        })
      )

      const roleMap = {}

      results.forEach((result) => {
        roleMap[result.employeeId] = {
          roles: result.roles,
          error: result.error,
        }
      })

      setEmployeeRoles(roleMap)

      const failedResults = results.filter((result) => result.error)

      if (failedResults.length > 0) {
        setEmployeeRolesError(
          `Unable to load role assignments for ${failedResults.length} employee(s).`
        )
      }
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setEmployeeRolesError(
          error.message || 'Unable to load employee role assignments.'
        )
      }
    } finally {
      setEmployeeRolesLoading(false)
    }
  }

  // Load employees
  async function loadEmployees(accessToken) {
    setEmployeesLoading(true)
    setEmployeeError('')

    try {
      const response = await apiFetch(
        `${API_URL}/employees/`,
        {},
        accessToken
      )

      if (response.status === 401) {
        throw new Error('SESSION_EXPIRED')
      }

      if (!response.ok) {
        throw new Error('Unable to load employee data.')
      }

      const data = await response.json()
      setEmployees(data)

      await loadEmployeeRoles(accessToken, data)
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setEmployeeError(error.message || 'Unable to load employees.')
      }
    } finally {
      setEmployeesLoading(false)
    }
  }

  // Load audit logs
  async function loadAuditLogs(accessToken) {
    setAuditLogsLoading(true)
    setAuditLogsError('')

    try {
      const response = await apiFetch(
        `${API_URL}/audit-logs/`,
        {},
        accessToken
      )

      if (response.status === 401) {
        throw new Error('SESSION_EXPIRED')
      }

      if (response.status === 403) {
        throw new Error(
          'Your account does not have permission to view audit logs. The audit:view permission is required.'
        )
      }

      if (!response.ok) {
        throw new Error('Unable to load audit logs.')
      }

      setAuditLogs(await response.json())
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setAuditLogsError(error.message || 'Unable to load audit logs.')
      }
    } finally {
      setAuditLogsLoading(false)
    }
  }

  // Create employee
  async function handleCreateEmployee(event) {
    event.preventDefault()
    setCreatingEmployee(true)
    setCreateEmployeeMessage(null)

    const employeePayload = {
      employee_id: employeeForm.employee_id.trim(),
      first_name: employeeForm.first_name.trim(),
      last_name: employeeForm.last_name.trim(),
      email: employeeForm.email.trim(),
      department: employeeForm.department.trim(),
      job_title: employeeForm.job_title.trim(),
      manager_id: employeeForm.manager_id
        ? Number(employeeForm.manager_id)
        : null,
    }

    try {
      const response = await fetch(`${API_URL}/employees/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(employeePayload),
      })

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to create employee.')
      }

      setCreateEmployeeMessage({
        type: 'success',
        text: `Employee ${data.employee_id} created successfully. The baseline Employee role was automatically assigned.`,
      })

      setEmployeeForm(emptyEmployeeForm)
      setShowCreateEmployee(false)

      await loadEmployees(token)
      await loadAuditLogs(token)
    } catch (error) {
      setCreateEmployeeMessage({
        type: 'error',
        text: error.message || 'Unable to create employee.',
      })
    } finally {
      setCreatingEmployee(false)
    }
  }

  // Open edit employee form
  async function handleEditEmployee(employee) {
    if (!employee.is_active) {
      setEditEmployeeMessage({
        type: 'error',
        text: 'Inactive employees cannot be moved.',
      })
      return
    }

    setLoadingEmployeeEdit(true)
    setEditEmployeeMessage(null)

    try {
      const response = await fetch(
        `${API_URL}/employees/${employee.employee_id}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to load employee details.')
      }

      if (!data.is_active) {
        throw new Error('Inactive employees cannot be moved.')
      }

      if (!data.manager_id) {
        throw new Error(
          'Assign an active reporting manager before moving this employee.'
        )
      }

      setShowCreateEmployee(false)
      setCreateEmployeeMessage(null)
      setEditingEmployeeId(data.employee_id)

      setEditEmployeeForm({
        department: data.department || '',
        job_title: data.job_title || '',
      })

      setEditEmployeeMessage(null)
    } catch (error) {
      setEditEmployeeMessage({
        type: 'error',
        text: error.message || 'Unable to open employee details.',
      })
    } finally {
      setLoadingEmployeeEdit(false)
    }
  }

  // Save employee changes
  async function handleSaveEmployeeEdit(event) {
    event.preventDefault()
    if (!editingEmployeeId) return

    setSavingEmployeeEdit(true)
    setEditEmployeeMessage(null)

    try {
      const employeeResponse = await fetch(
        `${API_URL}/employees/${editingEmployeeId}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      const employeeData = await employeeResponse.json()

      if (employeeResponse.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!employeeResponse.ok) {
        throw new Error(
          employeeData.detail || 'Unable to verify employee details.'
        )
      }

      if (!employeeData.is_active) {
        throw new Error('Inactive employees cannot be moved.')
      }

      if (!employeeData.manager_id) {
        throw new Error(
          'Assign an active reporting manager before moving this employee.'
        )
      }

      const response = await fetch(
        `${API_URL}/employees/${editingEmployeeId}/move`,
        {
          method: 'PATCH',
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            department: editEmployeeForm.department.trim(),
            job_title: editEmployeeForm.job_title.trim(),
          }),
        }
      )

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to update employee.')
      }

      setEditEmployeeMessage({
        type: 'success',
        text:
          `Employee ${data.employee_id} updated successfully. ` +
          `${data.reviews_created} access review(s) created. ` +
          `Reviewer: ${data.reviewer_id}. Existing roles were preserved.`,
      })

      setEditingEmployeeId('')
      setEditEmployeeForm(emptyEditForm)

      await loadEmployees(token)
      await loadAccessReviews(token)
      await loadAuditLogs(token)
    } catch (error) {
      setEditEmployeeMessage({
        type: 'error',
        text: error.message || 'Unable to update employee.',
      })
    } finally {
      setSavingEmployeeEdit(false)
    }
  }

  // Assign a role
  async function handleAssignRole(employeeId) {
    const roleId = selectedRoleByEmployee[employeeId]

    if (!roleId) {
      setAssignmentMessages((previous) => ({
        ...previous,
        [employeeId]: {
          type: 'error',
          text: 'Please select a role first.',
        },
      }))
      return
    }

    setAssigningEmployeeId(employeeId)

    setAssignmentMessages((previous) => ({
      ...previous,
      [employeeId]: null,
    }))

    try {
      const response = await fetch(
        `${API_URL}/roles/assign/${employeeId}/${roleId}`,
        {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to assign role.')
      }

      setAssignmentMessages((previous) => ({
        ...previous,
        [employeeId]: {
          type: 'success',
          text: `${data.role} assigned successfully.`,
        },
      }))

      setSelectedRoleByEmployee((previous) => ({
        ...previous,
        [employeeId]: '',
      }))

      await loadEmployeeRoles(token, employees)
      await loadAuditLogs(token)
    } catch (error) {
      setAssignmentMessages((previous) => ({
        ...previous,
        [employeeId]: {
          type: 'error',
          text: error.message || 'Unable to assign role.',
        },
      }))
    } finally {
      setAssigningEmployeeId('')
    }
  }

  // Remove an assigned role
  async function handleRemoveRole(employeeId, role) {
    const confirmed = window.confirm(
      `Are you sure you want to remove the ${role.name} role from ${employeeId}?`
    )

    if (!confirmed) return

    const roleKey = `${employeeId}-${role.id}`
    setRemovingRoleKey(roleKey)

    setAssignmentMessages((previous) => ({
      ...previous,
      [employeeId]: null,
    }))

    try {
      const response = await fetch(
        `${API_URL}/roles/assign/${employeeId}/${role.id}`,
        {
          method: 'DELETE',
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to remove role.')
      }

      setAssignmentMessages((previous) => ({
        ...previous,
        [employeeId]: {
          type: 'success',
          text: `${data.role} removed successfully.`,
        },
      }))

      await loadEmployeeRoles(token, employees)
      await loadAuditLogs(token)
    } catch (error) {
      setAssignmentMessages((previous) => ({
        ...previous,
        [employeeId]: {
          type: 'error',
          text: error.message || 'Unable to remove role.',
        },
      }))
    } finally {
      setRemovingRoleKey('')
    }
  }

  // Load role-permission mappings
  async function loadRolePermissions(accessToken, roleList) {
    if (!roleList || roleList.length === 0) {
      setRolePermissions([])
      return
    }

    setRolePermissionsLoading(true)
    setRolePermissionsError('')

    try {
      const results = await Promise.all(
        roleList.map(async (role) => {
          const response = await apiFetch(
            `${API_URL}/role-permissions/${role.id}`,
            {},
            accessToken
          )

          if (response.status === 401) {
            throw new Error('SESSION_EXPIRED')
          }

          if (!response.ok) {
            return {
              roleId: role.id,
              roleName: role.name,
              permissions: [],
              error: `Unable to load permissions for ${role.name}.`,
            }
          }

          const data = await response.json()

          return {
            roleId: data.role_id,
            roleName: data.role_name,
            permissions: data.permissions || [],
            error: '',
          }
        })
      )

      setRolePermissions(results)
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setRolePermissionsError(
          error.message || 'Unable to load role-permission mappings.'
        )
      }
    } finally {
      setRolePermissionsLoading(false)
    }
  }

  // Load roles
  async function loadRoles(accessToken) {
    setRolesLoading(true)
    setRolesError('')

    try {
      const response = await apiFetch(
        `${API_URL}/roles/`,
        {},
        accessToken
      )

      if (response.status === 401) {
        throw new Error('SESSION_EXPIRED')
      }

      if (!response.ok) {
        throw new Error('Unable to load roles.')
      }

      const data = await response.json()
      setRoles(data)

      await loadRolePermissions(accessToken, data)
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setRolesError(error.message || 'Unable to load roles.')
      }
    } finally {
      setRolesLoading(false)
    }
  }

  // Load permissions
  async function loadPermissions(accessToken) {
    setPermissionsLoading(true)
    setPermissionsError('')

    try {
      const response = await apiFetch(
        `${API_URL}/permissions/`,
        {},
        accessToken
      )

      if (response.status === 401) {
        throw new Error('SESSION_EXPIRED')
      }

      if (response.status === 403) {
        throw new Error(
          'Your account does not have permission to view permissions.'
        )
      }

      if (!response.ok) {
        throw new Error('Unable to load permissions.')
      }

      const data = await response.json()
      setPermissions(data)
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setPermissionsError(error.message || 'Unable to load permissions.')
      }
    } finally {
      setPermissionsLoading(false)
    }
  }

  // Load access requests
  async function loadAccessRequests(accessToken) {
    setAccessRequestsLoading(true)
    setAccessRequestsError('')

    try {
      const response = await apiFetch(
        `${API_URL}/access-requests/`,
        {},
        accessToken
      )

      if (response.status === 401) {
        throw new Error('SESSION_EXPIRED')
      }

      if (response.status === 403) {
        throw new Error(
          'Your account does not have permission to review access requests.'
        )
      }

      if (!response.ok) {
        throw new Error('Unable to load access requests.')
      }

      setAccessRequests(await response.json())
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setAccessRequestsError(
          error.message || 'Unable to load access requests.'
        )
      }
    } finally {
      setAccessRequestsLoading(false)
    }
  }

  // Load access reviews assigned to the signed-in reviewer
  async function loadAccessReviews(accessToken) {
    setAccessReviewsLoading(true)
    setAccessReviewsError('')

    try {
      const response = await apiFetch(
        `${API_URL}/access-reviews/`,
        {},
        accessToken
      )

      if (response.status === 401) {
        throw new Error('SESSION_EXPIRED')
      }

      if (response.status === 403) {
        throw new Error(
          'Your account does not have permission to view access reviews. The access:review permission is required.'
        )
      }

      if (!response.ok) {
        throw new Error('Unable to load access reviews.')
      }

      setAccessReviews(await response.json())
    } catch (error) {
      if (error.message === 'SESSION_EXPIRED') {
        handleLogout('Your session expired. Please sign in again.')
      } else {
        setAccessReviewsError(
          error.message || 'Unable to load access reviews.'
        )
      }
    } finally {
      setAccessReviewsLoading(false)
    }
  }

  // Approve or revoke an access review
  async function handleDecideAccessReview(reviewId, decision) {
    setProcessingReviewId(reviewId)
    setReviewMessage(null)

    try {
      const response = await fetch(
        `${API_URL}/access-reviews/${reviewId}/decision`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            decision,
            comments: reviewComments[reviewId] || '',
          }),
        }
      )

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to process access review.')
      }

      setReviewMessage({
        type: 'success',
        text: `Access review #${reviewId} ${decision.toLowerCase()} successfully.`,
      })

      await loadAccessReviews(token)
      await loadAuditLogs(token)

      if (decision === 'REVOKED') {
        await loadEmployees(token)
      }
    } catch (error) {
      setReviewMessage({
        type: 'error',
        text: error.message || 'Unable to process access review.',
      })
    } finally {
      setProcessingReviewId(null)
    }
  }

  // Approve or reject an access request
  async function handleReviewAccessRequest(requestId, decision) {
    setProcessingRequestId(requestId)
    setRequestMessage(null)

    try {
      const response = await fetch(
        `${API_URL}/access-requests/${requestId}/review`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ decision }),
        }
      )

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to process access request.')
      }

      setRequestMessage({
        type: 'success',
        text: `Request #${requestId} ${decision.toLowerCase()} successfully.`,
      })

      await loadAccessRequests(token)
      await loadAuditLogs(token)

      if (decision === 'APPROVED') {
        await loadEmployees(token)
      }
    } catch (error) {
      setRequestMessage({
        type: 'error',
        text: error.message || 'Unable to process access request.',
      })
    } finally {
      setProcessingRequestId(null)
    }
  }

  // Evaluate Zero Trust access
  async function handleEvaluateZeroTrust(event) {
    event.preventDefault()

    if (!zeroTrustPermission) {
      setZeroTrustError('Please select a required permission.')
      return
    }

    setZeroTrustLoading(true)
    setZeroTrustError('')
    setZeroTrustResult(null)

    try {
      const queryParams = new URLSearchParams({
        device_trusted: zeroTrustDeviceTrusted,
        risk_level: zeroTrustRiskLevel,
      })

      const response = await fetch(
        `${API_URL}/zero-trust/evaluate/${encodeURIComponent(
          zeroTrustPermission
        )}?${queryParams.toString()}`,
        {
          method: 'GET',
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      )

      const data = await response.json()

      if (response.status === 401) {
        handleLogout('Your session expired. Please sign in again.')
        return
      }

      if (!response.ok) {
        throw new Error(
          data.detail || 'Unable to evaluate Zero Trust access.'
        )
      }

      setZeroTrustResult(data)

      // The evaluation creates an audit event in the backend.
      await loadAuditLogs(token)
    } catch (error) {
      setZeroTrustError(
        error.message || 'Unable to evaluate Zero Trust access.'
      )
    } finally {
      setZeroTrustLoading(false)
    }
  }

  // Login
  async function handleLogin(event) {
    event.preventDefault()
    setLoading(true)
    setLoginError('')

    try {
      const formData = new URLSearchParams()
      formData.append('username', username)
      formData.append('password', password)

      const response = await fetch(`${API_URL}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Login failed.')
      }

      sessionStorage.setItem('access_token', data.access_token)
      setToken(data.access_token)
      setPassword('')

      await Promise.all([
        loadEmployees(data.access_token),
        loadRoles(data.access_token),
        loadPermissions(data.access_token),
        loadAccessRequests(data.access_token),
        loadAccessReviews(data.access_token),
        loadAuditLogs(data.access_token),
      ])
    } catch (error) {
      sessionStorage.removeItem('access_token')
      setToken('')
      setLoginError(error.message || 'Unable to sign in.')
    } finally {
      setLoading(false)
    }
  }
  // Restore local or BFF session
useEffect(() => {
  async function restoreSession() {
    if (token) {
      loadEmployees(token)
      loadRoles(token)
      loadPermissions(token)
      loadAccessRequests(token)
      loadAccessReviews(token)
      loadAuditLogs(token)
      setAuthChecking(false)
      return
    }

    try {
      const response = await fetch(
        `${API_URL}/auth/keycloak/session`,
        {
          method: 'GET',
          credentials: 'include',
        }
      )

      if (response.ok) {
          const sessionData = await response.json()

  setUsername(sessionData.employee_id)
  setBffAuthenticated(true)

  await Promise.all([
    loadEmployees(),
    loadRoles(),
    loadPermissions(),
    loadAccessRequests(),
    loadAccessReviews(),
    loadAuditLogs(),
  ])
      } else {
        setBffAuthenticated(false)
      }
    } catch (error) {
      console.error('Unable to check Keycloak session:', error)
      setBffAuthenticated(false)
    } finally {
      setAuthChecking(false)
    }
  }

  restoreSession()
}, [])

  // Show loading while checking authentication
if (authChecking) {
  return <div className="login-page">Checking your session...</div>
}

// Login screen
if (!token && !bffAuthenticated) {
    return (
      <div className="login-page">
        <form className="login-card" onSubmit={handleLogin}>
          <div className="login-brand-icon">◆</div>

          <h1>
            IDENTITY<span>GUARD</span>
          </h1>

          <p className="login-platform">
            Enterprise Identity Governance Platform
          </p>

          <h2>Welcome back</h2>

          <p className="login-description">
            Sign in with your employee credentials.
          </p>

          <label htmlFor="username">Employee ID</label>
          <input
            id="username"
            type="text"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            placeholder="Enter employee ID"
            autoComplete="username"
            required
          />

          <label htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Enter password"
            autoComplete="current-password"
            required
          />

          {loginError && (
            <div className="login-error">{loginError}</div>
          )}

          <button
            className="primary-button login-button"
            type="submit"
            disabled={loading}
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>

                    <button
            className="primary-button login-button"
            type="button"
            onClick={() => {
              window.location.href = `${API_URL}/auth/keycloak/login`
            }}
          >
            Sign in with Keycloak
          </button>

          <p className="login-footer">
            Secure access · Development Environment
          </p>
        </form>
      </div>
    )
  }

  // Dashboard
  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
        pendingRequestCount={pendingRequestCount}
        pendingReviewCount={pendingReviewCount}
        username={username}
        onLogout={() => handleLogout()}
      />

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span className="breadcrumb-divider">/</span>
            <strong>{activePage}</strong>
          </div>

          <div className="topbar-actions">
            <span className="environment">
              <span></span> DEVELOPMENT
            </span>
            <button className="icon-button" aria-label="Notifications">
              ♧
            </button>
            <div className="topbar-avatar">A</div>
          </div>
        </header>

  <div className="page-content">
          {activePage === 'Overview' ? (
            <>
              <div className="page-heading">
                <div>
                  <p className="eyebrow">IDENTITY GOVERNANCE</p>
                  <h1>Security Overview</h1>
                  <p className="page-subtitle">
                    Monitor identities, manage access, and maintain your
                    security posture.
                  </p>
                </div>

                <div className="heading-actions">
                  <span className="last-updated">◷ Live backend data</span>
                  <button
                    className="primary-button"
                    onClick={() => setActivePage('Employees')}
                  >
                    + Manage Employees
                  </button>
                </div>
              </div>

              <section className="welcome-banner">
                <div>
                  <span className="banner-label">
                    ENTERPRISE IDENTITY GOVERNANCE
                  </span>
                  <h2>Identity security, under control.</h2>
                  <p>
                    Your centralized workspace for identity lifecycle
                    management, access governance, and Zero Trust security.
                  </p>
                </div>

                <div className="banner-art" aria-hidden="true">
                  <div className="orbit orbit-one"></div>
                  <div className="orbit orbit-two"></div>
                  <div className="shield">◆</div>
                </div>
              </section>

              {/* Identity metrics */}
              <div className="section-heading">
                <div>
                  <h2>Identity overview</h2>
                  <p>Employee accounts, roles, and permissions</p>
                </div>
                <span className="sample-label">LIVE BACKEND DATA</span>
              </div>

              {employeeError && (
                <div className="login-error">
                  {employeeError}
                  <button
                    className="text-button"
                    onClick={() => loadEmployees(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              <section className="stats-grid">
                <article className="stat-card">
                  <div className="stat-top">
                    <span>Total Employees</span>
                    <span className="stat-icon purple">♙</span>
                  </div>
                  <h3>
                    {metricValue(employeesLoading, employeeError, totalEmployees)}
                  </h3>
                  <p className="stat-description">
                    All employee accounts
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Active Employees</span>
                    <span className="stat-icon blue">♙</span>
                  </div>
                  <h3>
                    {metricValue(employeesLoading, employeeError, activeEmployees)}
                  </h3>
                  <p className="stat-description">
                    Employees with active accounts
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Inactive Employees</span>
                    <span className="stat-icon orange">♙</span>
                  </div>
                  <h3>
                    {metricValue(employeesLoading, employeeError, inactiveEmployees)}
                  </h3>
                  <p className="stat-description">
                    Deactivated employee accounts
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Configured Roles</span>
                    <span className="stat-icon orange">◈</span>
                  </div>
                  <h3>
                    {metricValue(rolesLoading, rolesError, roles.length)}
                  </h3>
                  <p className="stat-description">
                    Roles configured in the platform
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Configured Permissions</span>
                    <span className="stat-icon green">☑</span>
                  </div>
                  <h3>
                    {metricValue(
                      permissionsLoading,
                      permissionsError,
                      permissions.length
                    )}
                  </h3>
                  <p className="stat-description">
                    Permissions configured in the platform
                  </p>
                </article>
              </section>

              {/* Access request metrics */}
              <div className="section-heading">
                <div>
                  <h2>Access request overview</h2>
                  <p>Employee requests for additional role access</p>
                </div>
                <button
                  className="text-button"
                  onClick={() => setActivePage('Access Requests')}
                >
                  View requests →
                </button>
              </div>

              {accessRequestsError && (
                <div className="login-error">
                  {accessRequestsError}
                  <button
                    className="text-button"
                    onClick={() => loadAccessRequests(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              <section className="stats-grid">
                <article className="stat-card">
                  <div className="stat-top">
                    <span>Total Requests</span>
                    <span className="stat-icon purple">⇄</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessRequestsLoading,
                      accessRequestsError,
                      accessRequests.length
                    )}
                  </h3>
                  <p className="stat-description">
                    All access requests
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Pending Requests</span>
                    <span className="stat-icon orange">◷</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessRequestsLoading,
                      accessRequestsError,
                      pendingRequestCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Awaiting review and approval
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Approved Requests</span>
                    <span className="stat-icon green">✓</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessRequestsLoading,
                      accessRequestsError,
                      approvedRequestCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Requests approved
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Rejected Requests</span>
                    <span className="stat-icon orange">×</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessRequestsLoading,
                      accessRequestsError,
                      rejectedRequestCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Requests rejected
                  </p>
                </article>
              </section>

              {/* Access review metrics */}
              <div className="section-heading">
                <div>
                  <h2>My access reviews</h2>
                  <p>Reviews assigned to the signed-in reviewer</p>
                </div>
                <button
                  className="text-button"
                  onClick={() => setActivePage('Access Reviews')}
                >
                  View my reviews →
                </button>
              </div>

              {accessReviewsError && (
                <div className="login-error">
                  {accessReviewsError}
                  <button
                    className="text-button"
                    onClick={() => loadAccessReviews(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              <section className="stats-grid">
                <article className="stat-card">
                  <div className="stat-top">
                    <span>Total Assigned Reviews</span>
                    <span className="stat-icon purple">☑</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessReviewsLoading,
                      accessReviewsError,
                      accessReviews.length
                    )}
                  </h3>
                  <p className="stat-description">
                    Reviews assigned to your account
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Pending Reviews</span>
                    <span className="stat-icon orange">◷</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessReviewsLoading,
                      accessReviewsError,
                      pendingReviewCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Awaiting your decision
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Approved Reviews</span>
                    <span className="stat-icon green">✓</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessReviewsLoading,
                      accessReviewsError,
                      approvedReviewCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Roles retained after review
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Revoked Reviews</span>
                    <span className="stat-icon orange">×</span>
                  </div>
                  <h3>
                    {metricValue(
                      accessReviewsLoading,
                      accessReviewsError,
                      revokedReviewCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Roles revoked after review
                  </p>
                </article>
              </section>

              {/* Zero Trust metrics */}
              <div className="section-heading">
                <div>
                  <h2>Zero Trust security activity</h2>
                  <p>Recorded access evaluation decisions</p>
                </div>
                <button
                  className="text-button"
                  onClick={() => setActivePage('Zero Trust Policies')}
                >
                  Evaluate access →
                </button>
              </div>

              {auditLogsError && (
                <div className="login-error">
                  {auditLogsError}
                  <button
                    className="text-button"
                    onClick={() => loadAuditLogs(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              <section className="stats-grid">
                <article className="stat-card">
                  <div className="stat-top">
                    <span>Total Zero Trust Evaluations</span>
                    <span className="stat-icon purple">⬡</span>
                  </div>
                  <h3>
                    {metricValue(
                      auditLogsLoading,
                      auditLogsError,
                      zeroTrustAllowCount + zeroTrustDenyCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Recorded ALLOW and DENY decisions
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Access Allowed</span>
                    <span className="stat-icon green">✓</span>
                  </div>
                  <h3>
                    {metricValue(
                      auditLogsLoading,
                      auditLogsError,
                      zeroTrustAllowCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Zero Trust evaluations with ALLOW decisions
                  </p>
                </article>

                <article className="stat-card">
                  <div className="stat-top">
                    <span>Access Denied</span>
                    <span className="stat-icon orange">×</span>
                  </div>
                  <h3>
                    {metricValue(
                      auditLogsLoading,
                      auditLogsError,
                      zeroTrustDenyCount
                    )}
                  </h3>
                  <p className="stat-description">
                    Zero Trust evaluations with DENY decisions
                  </p>
                </article>
              </section>

              <div className="content-grid">
                <section className="panel activity-panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Recent activity</h2>
                      <p>Latest identity and access events</p>
                    </div>
                    <button
                      className="text-button"
                      onClick={() => setActivePage('Audit Logs')}
                    >
                      View audit logs →
                    </button>
                  </div>

                  {auditLogsLoading ? (
                    <p>Loading recent activity...</p>
                  ) : auditLogsError ? (
                    <div className="login-error">{auditLogsError}</div>
                  ) : auditLogs.length === 0 ? (
                    <div className="empty-activity">
                      <div className="empty-icon">▤</div>
                      <strong>No audit activity found</strong>
                      <p>
                        Recorded identity and access events will appear here.
                      </p>
                    </div>
                  ) : (
                    <div className="employee-table-wrapper">
                      <table className="employee-table">
                        <thead>
                          <tr>
                            <th>Action</th>
                            <th>Employee</th>
                            <th>Resource</th>
                            <th>Status</th>
                          </tr>
                        </thead>
                        <tbody>
                          {auditLogs.slice(0, 5).map((log) => (
                            <tr key={log.id}>
                              <td>{log.action}</td>
                              <td>{log.actor_employee_id || 'System'}</td>
                              <td>{log.resource}</td>
                              <td>{log.status}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </section>

                <section className="panel security-panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Security posture</h2>
                      <p>Platform protection status</p>
                    </div>
                    <span className="shield-small">◆</span>
                  </div>

                  <div className="security-overview">
                    <div className="security-circle">
                      <span>ZT</span>
                    </div>
                    <div>
                      <strong>Zero Trust framework</strong>
                      <p>Policy engine implemented</p>
                    </div>
                  </div>

                  {[
                    'Role-based access control',
                    'Audit logging',
                    'Access reviews',
                    'Zero Trust evaluation',
                  ].map((item) => (
                    <div className="security-row" key={item}>
                      <span>
                        <i className="mini-dot green-dot"></i>
                        {item}
                      </span>
                      <strong>Implemented</strong>
                    </div>
                  ))}
                </section>
              </div>

              <section className="panel quick-actions">
                <div className="panel-heading">
                  <div>
                    <h2>Quick access</h2>
                    <p>Navigate to common identity management tasks</p>
                  </div>
                </div>

                <div className="quick-action-grid">
                  {[
                    {
                      icon: '♙',
                      title: 'Employees',
                      detail: 'Manage employee identities',
                    },
                    {
                      icon: '◈',
                      title: 'Roles & Permissions',
                      detail: 'Manage access permissions',
                    },
                    {
                      icon: '⇄',
                      title: 'Access Requests',
                      detail: 'Review access requests',
                    },
                    {
                      icon: '⌘',
                      title: 'Organization',
                      detail: 'View reporting structure',
                    },
                    {
                      icon: '⬡',
                      title: 'Zero Trust Policies',
                      detail: 'Evaluate access decisions',
                    },
                  ].map((action) => (
                    <button
                      className="quick-action"
                      key={action.title}
                      onClick={() =>
                        setActivePage(
                          action.title === 'Organization'
                            ? 'Organizational Hierarchy'
                            : action.title
                        )
                      }
                    >
                      <span className="quick-icon">{action.icon}</span>
                      <span className="quick-copy">
                        <strong>{action.title}</strong>
                        <small>{action.detail}</small>
                      </span>
                      <span className="quick-arrow">→</span>
                    </button>
                  ))}
                </div>
              </section>
            </>
          ) : activePage === 'Employees' ? (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Employees</h2>
                  <p>
                    Create employee records, update employee details,
                    and manage assigned roles
                  </p>
                </div>

                <div className="employee-page-actions">
                  <button
                    className="primary-button"
                    onClick={() => {
                      setCreateEmployeeMessage(null)
                      setShowCreateEmployee((previous) => !previous)
                      setEditingEmployeeId('')
                      setEditEmployeeMessage(null)
                    }}
                  >
                    {showCreateEmployee ? 'Cancel' : '+ Create Employee'}
                  </button>

                  <button
                    className="primary-button"
                    onClick={() => loadEmployees(token)}
                    disabled={employeesLoading || employeeRolesLoading}
                  >
                    {employeesLoading || employeeRolesLoading
                      ? 'Refreshing...'
                      : 'Refresh Employees'}
                  </button>
                </div>
              </div>

              {createEmployeeMessage && (
                <div
                  className={
                    createEmployeeMessage.type === 'success'
                      ? 'assignment-success create-employee-message'
                      : 'assignment-error create-employee-message'
                  }
                >
                  {createEmployeeMessage.text}
                </div>
              )}

              {editEmployeeMessage && (
                <div
                  className={
                    editEmployeeMessage.type === 'success'
                      ? 'assignment-success edit-employee-message'
                      : 'assignment-error edit-employee-message'
                  }
                >
                  {editEmployeeMessage.text}
                </div>
              )}

              {showCreateEmployee && (
                <form
                  className="create-employee-form"
                  onSubmit={handleCreateEmployee}
                >
                  <div className="section-heading">
                    <div>
                      <h2>Create New Employee</h2>
                      <p>
                        Enter employee information to create an identity.
                        The Employee baseline role is assigned automatically.
                      </p>
                    </div>
                  </div>

                  <div className="create-employee-grid">
                    <div className="create-field">
                      <label htmlFor="new-employee-id">Employee ID *</label>
                      <input
                        id="new-employee-id"
                        type="text"
                        value={employeeForm.employee_id}
                        onChange={(event) =>
                          setEmployeeForm((previous) => ({
                            ...previous,
                            employee_id: event.target.value,
                          }))
                        }
                        placeholder="Example: EMP006"
                        required
                      />
                    </div>

                    <div className="create-field">
                      <label htmlFor="new-first-name">First Name *</label>
                      <input
                        id="new-first-name"
                        type="text"
                        value={employeeForm.first_name}
                        onChange={(event) =>
                          setEmployeeForm((previous) => ({
                            ...previous,
                            first_name: event.target.value,
                          }))
                        }
                        placeholder="First name"
                        required
                      />
                    </div>

                    <div className="create-field">
                      <label htmlFor="new-last-name">Last Name *</label>
                      <input
                        id="new-last-name"
                        type="text"
                        value={employeeForm.last_name}
                        onChange={(event) =>
                          setEmployeeForm((previous) => ({
                            ...previous,
                            last_name: event.target.value,
                          }))
                        }
                        placeholder="Last name"
                        required
                      />
                    </div>

                    <div className="create-field">
                      <label htmlFor="new-email">Email *</label>
                      <input
                        id="new-email"
                        type="email"
                        value={employeeForm.email}
                        onChange={(event) =>
                          setEmployeeForm((previous) => ({
                            ...previous,
                            email: event.target.value,
                          }))
                        }
                        placeholder="employee@example.com"
                        required
                      />
                    </div>

                    <div className="create-field">
                      <label htmlFor="new-department">Department *</label>
                      <input
                        id="new-department"
                        type="text"
                        value={employeeForm.department}
                        onChange={(event) =>
                          setEmployeeForm((previous) => ({
                            ...previous,
                            department: event.target.value,
                          }))
                        }
                        placeholder="Example: Engineering"
                        required
                      />
                    </div>

                    <div className="create-field">
                      <label htmlFor="new-job-title">Job Title *</label>
                      <input
                        id="new-job-title"
                        type="text"
                        value={employeeForm.job_title}
                        onChange={(event) =>
                          setEmployeeForm((previous) => ({
                            ...previous,
                            job_title: event.target.value,
                          }))
                        }
                        placeholder="Example: IAM Engineer"
                        required
                      />
                    </div>

                    <div className="create-field">
                      <label htmlFor="new-manager">Reporting Manager</label>
                      <select
                        id="new-manager"
                        value={employeeForm.manager_id}
                        onChange={(event) =>
                          setEmployeeForm((previous) => ({
                            ...previous,
                            manager_id: event.target.value,
                          }))
                        }
                      >
                        <option value="">No manager assigned</option>
                        {employees
                          .filter((employee) => employee.is_active)
                          .map((manager) => (
                            <option key={manager.id} value={manager.id}>
                              {manager.first_name} {manager.last_name} (
                              {manager.employee_id})
                            </option>
                          ))}
                      </select>
                      <small>Only active employees can be selected.</small>
                    </div>
                  </div>

                  <div className="create-employee-actions">
                    <button
                      type="button"
                      className="secondary-button"
                      onClick={() => {
                        setShowCreateEmployee(false)
                        setEmployeeForm(emptyEmployeeForm)
                        setCreateEmployeeMessage(null)
                      }}
                      disabled={creatingEmployee}
                    >
                      Cancel
                    </button>

                    <button
                      type="submit"
                      className="primary-button"
                      disabled={creatingEmployee}
                    >
                      {creatingEmployee
                        ? 'Creating Employee...'
                        : 'Create Employee'}
                    </button>
                  </div>
                </form>
              )}

              {editingEmployeeId && (
                <form
                  className="create-employee-form edit-employee-form"
                  onSubmit={handleSaveEmployeeEdit}
                >
                  <div className="section-heading">
                    <div>
                      <h2>Edit Employee: {editingEmployeeId}</h2>
                      <p>
                        Update the department and job title. Existing roles
                        will be preserved and sent for manager access review.
                      </p>
                    </div>
                  </div>

                  <div className="create-employee-grid">
                    <div className="create-field">
                      <label htmlFor="edit-department">Department *</label>
                      <input
                        id="edit-department"
                        type="text"
                        value={editEmployeeForm.department}
                        onChange={(event) =>
                          setEditEmployeeForm((previous) => ({
                            ...previous,
                            department: event.target.value,
                          }))
                        }
                        placeholder="Example: Engineering"
                        required
                      />
                    </div>

                    <div className="create-field">
                      <label htmlFor="edit-job-title">Job Title *</label>
                      <input
                        id="edit-job-title"
                        type="text"
                        value={editEmployeeForm.job_title}
                        onChange={(event) =>
                          setEditEmployeeForm((previous) => ({
                            ...previous,
                            job_title: event.target.value,
                          }))
                        }
                        placeholder="Example: Senior IAM Engineer"
                        required
                      />
                    </div>
                  </div>

                  <div className="create-employee-actions">
                    <button
                      type="button"
                      className="secondary-button"
                      onClick={() => {
                        setEditingEmployeeId('')
                        setEditEmployeeForm(emptyEditForm)
                        setEditEmployeeMessage(null)
                      }}
                      disabled={savingEmployeeEdit}
                    >
                      Cancel
                    </button>

                    <button
                      type="submit"
                      className="primary-button"
                      disabled={
                        savingEmployeeEdit ||
                        !editEmployeeForm.department.trim() ||
                        !editEmployeeForm.job_title.trim()
                      }
                    >
                      {savingEmployeeEdit
                        ? 'Saving Changes...'
                        : 'Save Changes'}
                    </button>
                  </div>
                </form>
              )}

              {employeeError && (
                <p className="login-error">{employeeError}</p>
              )}

              {employeeRolesError && (
                <p className="login-error">{employeeRolesError}</p>
              )}

              {employeesLoading ? (
                <p>Loading employees...</p>
              ) : employees.length === 0 ? (
                <p>No employee records found.</p>
              ) : (
                <div className="employee-table-wrapper">
                  <table className="employee-table">
                    <thead>
                      <tr>
                        <th>Employee ID</th>
                        <th>Name</th>
                        <th>Department</th>
                        <th>Job Title</th>
                        <th>Assigned Roles</th>
                        <th>Status</th>
                        <th>Assign Role</th>
                        <th>Edit</th>
                        <th>Deactivate</th>
                      </tr>
                    </thead>

                    <tbody>
                      {employees.map((employee) => {
                        const assignment =
                          employeeRoles[employee.employee_id]

                        return (
                          <tr key={employee.id}>
                            <td>{employee.employee_id}</td>
                            <td>
                              {employee.first_name} {employee.last_name}
                            </td>
                            <td>{employee.department}</td>
                            <td>{employee.job_title}</td>

                            <td>
                              {employeeRolesLoading && !assignment ? (
                                'Loading...'
                              ) : assignment?.error ? (
                                'Unavailable'
                              ) : assignment?.roles?.length > 0 ? (
                                <div className="employee-role-list">
                                  {assignment.roles.map((role) => {
                                    const roleKey =
                                      `${employee.employee_id}-${role.id}`

                                    return (
                                      <span
                                        className="employee-role-badge role-removal-badge"
                                        key={role.id}
                                      >
                                        {role.name}
                                        <button
                                          type="button"
                                          className="remove-role-button"
                                          title={`Remove ${role.name}`}
                                          aria-label={`Remove ${role.name} from ${employee.employee_id}`}
                                          disabled={
                                            removingRoleKey === roleKey
                                          }
                                          onClick={() =>
                                            handleRemoveRole(
                                              employee.employee_id,
                                              role
                                            )
                                          }
                                        >
                                          {removingRoleKey === roleKey
                                            ? '...'
                                            : '×'}
                                        </button>
                                      </span>
                                    )
                                  })}
                                </div>
                              ) : (
                                <span className="no-role-label">
                                  No roles assigned
                                </span>
                              )}
                            </td>

                            <td>
                              {employee.is_active ? 'Active' : 'Inactive'}
                            </td>

                            <td>
                              {employee.is_active ? (
                                <div className="role-assignment-control">
                                  <select
                                    value={
                                      selectedRoleByEmployee[
                                        employee.employee_id
                                      ] || ''
                                    }
                                    onChange={(event) =>
                                      setSelectedRoleByEmployee(
                                        (previous) => ({
                                          ...previous,
                                          [employee.employee_id]:
                                            event.target.value,
                                        })
                                      )
                                    }
                                    disabled={
                                      assigningEmployeeId ===
                                      employee.employee_id
                                    }
                                  >
                                    <option value="">Select role</option>

                                    {roles
                                      .filter(
                                        (role) =>
                                          !assignment?.roles?.some(
                                            (assignedRole) =>
                                              assignedRole.id === role.id
                                          )
                                      )
                                      .map((role) => (
                                        <option
                                          key={role.id}
                                          value={role.id}
                                        >
                                          {role.name}
                                        </option>
                                      ))}
                                  </select>

                                  <button
                                    type="button"
                                    className="primary-button assign-role-button"
                                    onClick={() =>
                                      handleAssignRole(employee.employee_id)
                                    }
                                    disabled={
                                      !selectedRoleByEmployee[
                                        employee.employee_id
                                      ] ||
                                      assigningEmployeeId ===
                                        employee.employee_id ||
                                      !token
                                    }
                                  >
                                    {assigningEmployeeId ===
                                    employee.employee_id
                                      ? 'Assigning...'
                                      : 'Assign'}
                                  </button>

                                  {assignmentMessages[
                                    employee.employee_id
                                  ] && (
                                    <p
                                      className={
                                        assignmentMessages[
                                          employee.employee_id
                                        ].type === 'success'
                                          ? 'assignment-success'
                                          : 'assignment-error'
                                      }
                                    >
                                      {
                                        assignmentMessages[
                                          employee.employee_id
                                        ].text
                                      }
                                    </p>
                                  )}
                                </div>
                              ) : (
                                <span className="no-role-label">
                                  Inactive employee
                                </span>
                              )}
                            </td>

                            <td>
                              {!employee.is_active ? (
                                <span className="no-role-label">
                                  Unavailable
                                </span>
                              ) : !employee.manager_id ? (
                                <span className="no-role-label">
                                  Assign manager first
                                </span>
                              ) : (
                                <button
                                  type="button"
                                  className="secondary-button edit-employee-button"
                                  onClick={() => handleEditEmployee(employee)}
                                  disabled={
                                    savingEmployeeEdit ||
                                    loadingEmployeeEdit
                                  }
                                >
                                  {loadingEmployeeEdit &&
                                  editingEmployeeId === employee.employee_id
                                    ? 'Loading...'
                                    : 'Edit'}
                                </button>
                              )}
                            </td>
                                                        <td>
                              <EmployeeDeactivation
                                employee={employee}
                                token={token}
                                onDeactivated={() => loadEmployees(token)}
                              />
                            </td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              )}

              {employeeRolesLoading && employees.length > 0 && (
                <p className="employee-role-loading">
                  Loading employee role assignments...
                </p>
              )}
            </section>
          ) : activePage === 'Roles & Permissions' ? (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Roles & Permissions</h2>
                  <p>
                    Role and permission inventory from your identity
                    governance platform
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => loadRoles(token)}
                  disabled={rolesLoading || rolePermissionsLoading}
                >
                  {rolesLoading || rolePermissionsLoading
                    ? 'Refreshing...'
                    : 'Refresh Roles'}
                </button>
              </div>

              <div className="section-heading">
                <div>
                  <h2>Configured Roles</h2>
                  <p>
                    {rolesLoading
                      ? 'Loading roles...'
                      : `${roles.length} roles found`}
                  </p>
                </div>
              </div>

              {rolesError && (
                <div className="login-error">
                  {rolesError}
                  <button
                    className="text-button"
                    onClick={() => loadRoles(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              {rolesLoading ? (
                <p>Loading roles from backend...</p>
              ) : roles.length === 0 ? (
                <p>No roles found.</p>
              ) : (
                <div className="employee-table-wrapper">
                  <table className="employee-table">
                    <thead>
                      <tr>
                        <th>Role ID</th>
                        <th>Role Name</th>
                        <th>Description</th>
                      </tr>
                    </thead>
                    <tbody>
                      {roles.map((role) => (
                        <tr key={role.id}>
                          <td>{role.id}</td>
                          <td><strong>{role.name}</strong></td>
                          <td>
                            {role.description || 'No description available'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              <div className="section-heading">
                <div>
                  <h2>Configured Permissions</h2>
                  <p>
                    {permissionsLoading
                      ? 'Loading permissions...'
                      : `${permissions.length} permissions found`}
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => loadPermissions(token)}
                  disabled={permissionsLoading}
                >
                  {permissionsLoading
                    ? 'Refreshing...'
                    : 'Refresh Permissions'}
                </button>
              </div>

              {permissionsError && (
                <div className="login-error">
                  {permissionsError}
                  <button
                    className="text-button"
                    onClick={() => loadPermissions(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              {permissionsLoading ? (
                <p>Loading permissions from backend...</p>
              ) : permissions.length === 0 ? (
                <p>No permissions found.</p>
              ) : (
                <div className="employee-table-wrapper">
                  <table className="employee-table">
                    <thead>
                      <tr>
                        <th>Permission ID</th>
                        <th>Permission Name</th>
                        <th>Description</th>
                      </tr>
                    </thead>
                    <tbody>
                      {permissions.map((permission) => (
                        <tr key={permission.id}>
                          <td>{permission.id}</td>
                          <td><strong>{permission.name}</strong></td>
                          <td>
                            {permission.description ||
                              'No description available'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              <div className="section-heading">
                <div>
                  <h2>Role-Permission Mapping</h2>
                  <p>Permissions assigned to each role</p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => loadRolePermissions(token, roles)}
                  disabled={
                    rolePermissionsLoading || roles.length === 0
                  }
                >
                  {rolePermissionsLoading
                    ? 'Refreshing...'
                    : 'Refresh Mappings'}
                </button>
              </div>

              {rolePermissionsError && (
                <div className="login-error">
                  {rolePermissionsError}
                </div>
              )}

              {rolePermissionsLoading ? (
                <p>Loading role-permission mappings...</p>
              ) : rolePermissions.length === 0 ? (
                <p>No role-permission mapping data available.</p>
              ) : (
                <div className="role-mapping-list">
                  {rolePermissions.map((mapping) => (
                    <article
                      className="role-mapping-card"
                      key={mapping.roleId}
                    >
                      <div className="role-mapping-header">
                        <div>
                          <h3>{mapping.roleName}</h3>
                          <p>
                            {mapping.permissions.length}{' '}
                            {mapping.permissions.length === 1
                              ? 'permission assigned'
                              : 'permissions assigned'}
                          </p>
                        </div>
                        <span className="role-mapping-id">
                          Role #{mapping.roleId}
                        </span>
                      </div>

                      {mapping.error ? (
                        <p className="login-error">{mapping.error}</p>
                      ) : mapping.permissions.length === 0 ? (
                        <p className="role-empty-message">
                          No permissions assigned to this role.
                        </p>
                      ) : (
                        <div className="role-permission-list">
                          {mapping.permissions.map((permission) => (
                            <div
                              className="role-permission-item"
                              key={permission.id}
                            >
                              <div>
                                <strong>{permission.name}</strong>
                                <p>{permission.description}</p>
                              </div>
                              <span className="permission-check">✓</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </article>
                  ))}
                </div>
              )}
            </section>
          ) : activePage === 'Access Requests' ? (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Access Requests</h2>
                  <p>
                    Review employee requests for additional role access.
                    Roles are assigned only after approval.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => loadAccessRequests(token)}
                  disabled={accessRequestsLoading}
                >
                  {accessRequestsLoading
                    ? 'Refreshing...'
                    : 'Refresh Requests'}
                </button>
              </div>

              <div className="section-heading">
                <div>
                  <h2>Request Summary</h2>
                  <p>
                    {accessRequests.length} total request(s) ·{' '}
                    {pendingRequestCount} pending
                  </p>
                </div>
              </div>

              {requestMessage && (
                <div
                  className={
                    requestMessage.type === 'success'
                      ? 'assignment-success'
                      : 'assignment-error'
                  }
                >
                  {requestMessage.text}
                </div>
              )}

              {accessRequestsError && (
                <div className="login-error">
                  {accessRequestsError}
                  <button
                    className="text-button"
                    onClick={() => loadAccessRequests(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              {accessRequestsLoading ? (
                <p>Loading access requests...</p>
              ) : accessRequests.length === 0 ? (
                <div className="empty-activity">
                  <div className="empty-icon">⇄</div>
                  <strong>No access requests found</strong>
                  <p>
                    New employee access requests will appear here when
                    submitted.
                  </p>
                </div>
              ) : (
                <div className="employee-table-wrapper">
                  <table className="employee-table">
                    <thead>
                      <tr>
                        <th>Request ID</th>
                        <th>Employee</th>
                        <th>Requested Role</th>
                        <th>Justification</th>
                        <th>Status</th>
                        <th>Created</th>
                        <th>Reviewed By</th>
                        <th>Actions</th>
                      </tr>
                    </thead>

                    <tbody>
                      {accessRequests.map((request) => {
                        const employee = employees.find(
                          (item) =>
                            item.employee_id === request.employee_id
                        )

                        const role = roles.find(
                          (item) => item.id === request.role_id
                        )

                        const isProcessing =
                          processingRequestId === request.id

                        return (
                          <tr key={request.id}>
                            <td>#{request.id}</td>
                            <td>
                              <strong>{request.employee_id}</strong>
                              {employee && (
                                <small className="request-employee-name">
                                  {employee.first_name} {employee.last_name}
                                </small>
                              )}
                            </td>
                            <td>
                              {role
                                ? role.name
                                : `Role #${request.role_id}`}
                            </td>
                            <td>{request.justification}</td>
                            <td>
                              <span
                                className={`request-status ${
                                  request.status.toLowerCase()
                                }`}
                              >
                                {request.status}
                              </span>
                            </td>
                            <td>
                              {request.created_at
                                ? new Date(
                                    request.created_at
                                  ).toLocaleString()
                                : '—'}
                            </td>
                            <td>{request.reviewed_by || '—'}</td>
                            <td>
                              {request.status === 'PENDING' ? (
                                <div className="request-action-buttons">
                                  <button
                                    type="button"
                                    className="primary-button"
                                    onClick={() =>
                                      handleReviewAccessRequest(
                                        request.id,
                                        'APPROVED'
                                      )
                                    }
                                    disabled={
                                      processingRequestId !== null
                                    }
                                  >
                                    {isProcessing
                                      ? 'Processing...'
                                      : 'Approve'}
                                  </button>

                                  <button
                                    type="button"
                                    className="secondary-button"
                                    onClick={() =>
                                      handleReviewAccessRequest(
                                        request.id,
                                        'REJECTED'
                                      )
                                    }
                                    disabled={
                                      processingRequestId !== null
                                    }
                                  >
                                    Reject
                                  </button>
                                </div>
                              ) : (
                                <span className="no-role-label">
                                  No action available
                                </span>
                              )}
                            </td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          ) : activePage === 'Access Reviews' ? (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Access Reviews</h2>
                  <p>
                    Review existing employee role assignments and decide
                    whether access should be retained or revoked.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => loadAccessReviews(token)}
                  disabled={accessReviewsLoading}
                >
                  {accessReviewsLoading
                    ? 'Refreshing...'
                    : 'Refresh Reviews'}
                </button>
              </div>

              <div className="section-heading">
                <div>
                  <h2>Review Summary</h2>
                  <p>
                    {accessReviews.length} total review(s) ·{' '}
                    {pendingReviewCount} pending
                  </p>
                </div>
                <span className="sample-label">LIVE BACKEND DATA</span>
              </div>

              <div className="review-information">
                <strong>How access reviews work</strong>
                <p>
                  These reviews evaluate roles employees already have.
                  Approving retains the role. Revoking removes the role
                  from the employee.
                </p>
                <p>
                  Only reviews assigned to your signed-in account are
                  displayed. For example, sign in as EMP004 to see reviews
                  assigned to EMP004.
                </p>
              </div>

              {reviewMessage && (
                <div
                  className={
                    reviewMessage.type === 'success'
                      ? 'assignment-success'
                      : 'assignment-error'
                  }
                >
                  {reviewMessage.text}
                </div>
              )}

              {accessReviewsError && (
                <div className="login-error">
                  {accessReviewsError}
                  <button
                    className="text-button"
                    onClick={() => loadAccessReviews(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              {accessReviewsLoading ? (
                <p>Loading access reviews...</p>
              ) : accessReviews.length === 0 ? (
                <div className="empty-activity">
                  <div className="empty-icon">☑</div>
                  <strong>No access reviews assigned</strong>
                  <p>
                    There are currently no access reviews assigned to
                    your signed-in account.
                  </p>
                </div>
              ) : (
                <div className="employee-table-wrapper">
                  <table className="employee-table">
                    <thead>
                      <tr>
                        <th>Review ID</th>
                        <th>Employee</th>
                        <th>Role</th>
                        <th>Reviewer</th>
                        <th>Decision</th>
                        <th>Created</th>
                        <th>Comments</th>
                        <th>Actions</th>
                      </tr>
                    </thead>

                    <tbody>
                      {accessReviews.map((review) => {
                        const employee = employees.find(
                          (item) =>
                            item.employee_id === review.employee_id
                        )

                        const role = roles.find(
                          (item) => item.id === review.role_id
                        )

                        const isProcessing =
                          processingReviewId === review.id

                        return (
                          <tr key={review.id}>
                            <td>#{review.id}</td>
                            <td>
                              <strong>{review.employee_id}</strong>
                              {employee && (
                                <small className="request-employee-name">
                                  {employee.first_name} {employee.last_name}
                                </small>
                              )}
                            </td>
                            <td>
                              {role
                                ? role.name
                                : `Role #${review.role_id}`}
                            </td>
                            <td>{review.reviewer_id}</td>
                            <td>
                              <span
                                className={`request-status ${
                                  review.decision.toLowerCase()
                                }`}
                              >
                                {review.decision}
                              </span>
                            </td>
                            <td>
                              {review.created_at
                                ? new Date(
                                    review.created_at
                                  ).toLocaleString()
                                : '—'}
                            </td>
                            <td>
                              {review.decision === 'PENDING' ? (
                                <textarea
                                  rows="2"
                                  maxLength="1000"
                                  placeholder="Optional reviewer comments"
                                  value={reviewComments[review.id] || ''}
                                  onChange={(event) =>
                                    setReviewComments((previous) => ({
                                      ...previous,
                                      [review.id]: event.target.value,
                                    }))
                                  }
                                  disabled={isProcessing}
                                />
                              ) : (
                                review.comments || '—'
                              )}
                            </td>
                            <td>
                              {review.decision === 'PENDING' ? (
                                <div className="request-action-buttons">
                                  <button
                                    type="button"
                                    className="primary-button"
                                    onClick={() =>
                                      handleDecideAccessReview(
                                        review.id,
                                        'APPROVED'
                                      )
                                    }
                                    disabled={
                                      processingReviewId !== null
                                    }
                                  >
                                    {isProcessing
                                      ? 'Processing...'
                                      : 'Approve'}
                                  </button>

                                  <button
                                    type="button"
                                    className="secondary-button"
                                    onClick={() =>
                                      handleDecideAccessReview(
                                        review.id,
                                        'REVOKED'
                                      )
                                    }
                                    disabled={
                                      processingReviewId !== null
                                    }
                                  >
                                    Revoke
                                  </button>
                                </div>
                              ) : (
                                <span className="no-role-label">
                                  Completed
                                  {review.reviewed_at && (
                                    <>
                                      <br />
                                      {new Date(
                                        review.reviewed_at
                                      ).toLocaleDateString()}
                                    </>
                                  )}
                                </span>
                              )}
                            </td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          ) : activePage === 'Zero Trust Policies' ? (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Zero Trust Access Evaluation</h2>
                  <p>
                    Evaluate employee access using identity permissions,
                    device trust, and risk level.
                  </p>
                </div>

                <span className="sample-label">LIVE BACKEND EVALUATION</span>
              </div>

              <div className="review-information">
                <strong>How Zero Trust evaluation works</strong>
                <p>
                  Every access attempt is evaluated using the signed-in
                  employee's identity, assigned roles and permissions,
                  device trust status, and risk level.
                </p>
                <p>
                  High-risk access attempts and untrusted devices are denied.
                  LOW and MEDIUM risk can be allowed when all other checks pass.
                </p>
              </div>

              <div className="section-heading">
                <div>
                  <h2>Evaluate an access request</h2>
                  <p>
                    Choose the permission and conditions to evaluate.
                  </p>
                </div>
              </div>

              {permissionsLoading ? (
                <p>Loading available permissions...</p>
              ) : permissionsError ? (
                <div className="login-error">
                  {permissionsError}
                  <button
                    className="text-button"
                    onClick={() => loadPermissions(token)}
                  >
                    Retry
                  </button>
                </div>
              ) : permissions.length === 0 ? (
                <div className="empty-activity">
                  <strong>No permissions available</strong>
                  <p>
                    Configure permissions before evaluating access.
                  </p>
                </div>
              ) : (
                <form
                  className="create-employee-form"
                  onSubmit={handleEvaluateZeroTrust}
                >
                  <div className="create-employee-grid">
                    <div className="create-field">
                      <label htmlFor="zero-trust-permission">
                        Required Permission *
                      </label>
                      <select
                        id="zero-trust-permission"
                        value={zeroTrustPermission}
                        onChange={(event) => {
                          setZeroTrustPermission(event.target.value)
                          setZeroTrustResult(null)
                          setZeroTrustError('')
                        }}
                        required
                      >
                        <option value="">Select a permission</option>
                        {permissions.map((permission) => (
                          <option
                            key={permission.id}
                            value={permission.name}
                          >
                            {permission.name}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="create-field">
                      <label htmlFor="zero-trust-device">
                        Device Trust *
                      </label>
                      <select
                        id="zero-trust-device"
                        value={zeroTrustDeviceTrusted}
                        onChange={(event) => {
                          setZeroTrustDeviceTrusted(event.target.value)
                          setZeroTrustResult(null)
                          setZeroTrustError('')
                        }}
                      >
                        <option value="true">Trusted Device</option>
                        <option value="false">Untrusted Device</option>
                      </select>
                    </div>

                    <div className="create-field">
                      <label htmlFor="zero-trust-risk">
                        Risk Level *
                      </label>
                      <select
                        id="zero-trust-risk"
                        value={zeroTrustRiskLevel}
                        onChange={(event) => {
                          setZeroTrustRiskLevel(event.target.value)
                          setZeroTrustResult(null)
                          setZeroTrustError('')
                        }}
                      >
                        <option value="LOW">LOW</option>
                        <option value="MEDIUM">MEDIUM</option>
                        <option value="HIGH">HIGH</option>
                      </select>
                    </div>
                  </div>

                  <div className="create-employee-actions">
                    <button
                      type="button"
                      className="secondary-button"
                      onClick={() => {
                        setZeroTrustPermission('')
                        setZeroTrustDeviceTrusted('true')
                        setZeroTrustRiskLevel('LOW')
                        setZeroTrustResult(null)
                        setZeroTrustError('')
                      }}
                      disabled={zeroTrustLoading}
                    >
                      Reset
                    </button>

                    <button
                      type="submit"
                      className="primary-button"
                      disabled={zeroTrustLoading || !zeroTrustPermission}
                    >
                      {zeroTrustLoading
                        ? 'Evaluating Access...'
                        : 'Evaluate Access'}
                    </button>
                  </div>
                </form>
              )}

              {zeroTrustError && (
                <div className="assignment-error">
                  {zeroTrustError}
                </div>
              )}

              {zeroTrustResult && (
                <div className="zero-trust-result">
                  <div className="section-heading">
                    <div>
                      <h2>Evaluation Result</h2>
                      <p>
                        Backend decision for the current access attempt
                      </p>
                    </div>
                    <span
                      className={`request-status ${
                        zeroTrustResult.decision.toLowerCase()
                      }`}
                    >
                      {zeroTrustResult.decision}
                    </span>
                  </div>

                  <div className="employee-table-wrapper">
                    <table className="employee-table">
                      <tbody>
                        <tr>
                          <th>Employee ID</th>
                          <td>{zeroTrustResult.employee_id}</td>
                        </tr>
                        <tr>
                          <th>Employee Name</th>
                          <td>{zeroTrustResult.employee_name}</td>
                        </tr>
                        <tr>
                          <th>Required Permission</th>
                          <td>{zeroTrustResult.required_permission}</td>
                        </tr>
                        <tr>
                          <th>Device Trusted</th>
                          <td>
                            {zeroTrustResult.device_trusted
                              ? 'Yes'
                              : 'No'}
                          </td>
                        </tr>
                        <tr>
                          <th>Risk Level</th>
                          <td>{zeroTrustResult.risk_level}</td>
                        </tr>
                        <tr>
                          <th>Decision</th>
                          <td>
                            <strong>{zeroTrustResult.decision}</strong>
                          </td>
                        </tr>
                        <tr>
                          <th>Reason</th>
                          <td>{zeroTrustResult.reason}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>

                  <div
                    className={
                      zeroTrustResult.decision === 'ALLOW'
                        ? 'assignment-success'
                        : 'assignment-error'
                    }
                  >
                    {zeroTrustResult.decision === 'ALLOW'
                      ? 'Access granted. All Zero Trust checks passed.'
                      : 'Access denied. The Zero Trust policy rejected this access attempt.'}
                  </div>

                  <p className="stat-description">
                    This evaluation has also been recorded in Audit Logs.
                  </p>

                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() => setActivePage('Audit Logs')}
                  >
                    View Audit Logs →
                  </button>
                </div>
              )}
            </section>
          ) : activePage === 'Audit Logs' ? (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Audit Logs</h2>
                  <p>
                    Monitor identity lifecycle, access management, and
                    security-related activities across the platform.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => loadAuditLogs(token)}
                  disabled={auditLogsLoading}
                >
                  {auditLogsLoading ? 'Refreshing...' : 'Refresh Audit Logs'}
                </button>
              </div>

              <div className="section-heading">
                <div>
                  <h2>Audit Activity</h2>
                  <p>
                    {auditLogsLoading
                      ? 'Loading audit records...'
                      : `${auditLogs.length} audit record(s) found`}
                  </p>
                </div>
                <span className="sample-label">LIVE BACKEND DATA</span>
              </div>

              {auditLogsError && (
                <div className="login-error">
                  {auditLogsError}
                  <button
                    className="text-button"
                    onClick={() => loadAuditLogs(token)}
                  >
                    Retry
                  </button>
                </div>
              )}

              {auditLogsLoading ? (
                <p>Loading audit logs from backend...</p>
              ) : auditLogs.length === 0 && !auditLogsError ? (
                <div className="empty-activity">
                  <div className="empty-icon">▤</div>
                  <strong>No audit records found</strong>
                  <p>
                    Audit events will appear here when users perform
                    activities recorded by the platform.
                  </p>
                </div>
              ) : auditLogs.length > 0 ? (
                <div className="employee-table-wrapper">
                  <table className="employee-table">
                    <thead>
                      <tr>
                        <th>Log ID</th>
                        <th>Actor</th>
                        <th>Action</th>
                        <th>Resource</th>
                        <th>Details</th>
                        <th>Status</th>
                        <th>Date & Time</th>
                      </tr>
                    </thead>

                    <tbody>
                      {auditLogs.map((log) => (
                        <tr key={log.id}>
                          <td>#{log.id}</td>
                          <td>{log.actor_employee_id || 'System'}</td>
                          <td><strong>{log.action}</strong></td>
                          <td>{log.resource || '—'}</td>
                          <td>{log.details || 'No additional details'}</td>
                          <td>
                            <span
                              className={`request-status ${
                                (log.status || '').toLowerCase()
                              }`}
                            >
                              {log.status || 'UNKNOWN'}
                            </span>
                          </td>
                          <td>
                            {log.created_at
                              ? new Date(log.created_at).toLocaleString()
                              : '—'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : null}
            </section>
          ) : activePage === 'Organizational Hierarchy' ? (
            <OrganizationalHierarchy
              token={token}
              employees={employees}
            />
          ) : (
            <section className="placeholder-page panel">
              <div className="placeholder-icon">◆</div>
              <p className="eyebrow">IDENTITY GOVERNANCE</p>
              <h1>{activePage}</h1>
              <p>
                This section will connect to your existing FastAPI
                backend. We will build and test this module step by step.
              </p>
              <button
                className="primary-button"
                onClick={() => setActivePage('Overview')}
              >
                ← Back to Overview
              </button>
            </section>
          )}

          <footer className="footer">
            <span>
              IdentityGuard · Enterprise Identity Governance Platform
            </span>
            <span>Development Environment</span>
          </footer>
        </div>
      </main>
    </div>
  )
}
export default App
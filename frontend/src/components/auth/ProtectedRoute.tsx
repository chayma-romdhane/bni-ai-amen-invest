import { Navigate, Outlet } from 'react-router-dom'
import { useAppStore } from '@/hooks/useAppStore'
import { homeByRole } from '@/utils/labels'
import type { UserRole } from '@/types'

export function ProtectedRoute({ roles }: { roles?: UserRole[] }) {
  const { currentUser } = useAppStore()
  if (!currentUser) return <Navigate to="/login" replace />
  if (roles && !roles.includes(currentUser.role)) {
    return <Navigate to={homeByRole[currentUser.role]} replace />
  }
  return <Outlet />
}

export function GuestRoute() {
  const { currentUser } = useAppStore()
  if (currentUser) return <Navigate to={homeByRole[currentUser.role]} replace />
  return <Outlet />
}

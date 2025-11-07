import React, { Suspense, lazy } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Skeleton from '../components/ui/skeleton'
import RouteErrorBoundary from '../components/RouteErrorBoundary'
const Login = lazy(() => import('../pages/Login'))
const AuthCallback = lazy(() => import('../pages/AuthCallback'))
const Dashboard = lazy(() => import('../pages/Dashboard'))
const CRMProject = lazy(() => import('../pages/CRMProject'))
const CRMTasks = lazy(() => import('../pages/CRMTasks'))
const Settings = lazy(() => import('../pages/Settings'))
const SignalsCalendar = lazy(() => import('../pages/SignalsCalendar'))
const SignalsDrive = lazy(() => import('../pages/SignalsDrive'))
const SignalsGmail = lazy(() => import('../pages/SignalsGmail'))
const ChatPro = lazy(() => import('../pages/ChatPro'))
import GuardedRoute from '../components/GuardedRoute'
import AppShell from '../app/AppShell'

export default function AppRouter() {
  return (
    <Routes>
      <Route
        path="/login"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <Login />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/auth/callback"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <AuthCallback />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/dashboard"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><Dashboard /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/crm/project/:external_id"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><CRMProject /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/crm/tasks"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><CRMTasks /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/settings"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><Settings /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/signals/calendar"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><SignalsCalendar /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/signals/drive"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><SignalsDrive /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/signals/gmail"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><SignalsGmail /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route
        path="/chat"
        element={
          <RouteErrorBoundary>
            <Suspense fallback={<Skeleton className="h-24 w-full" />}> 
              <GuardedRoute element={<AppShell><ChatPro /></AppShell>} />
            </Suspense>
          </RouteErrorBoundary>
        }
      />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
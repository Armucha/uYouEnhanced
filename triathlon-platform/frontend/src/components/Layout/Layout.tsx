import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Activity, BarChart2, Calendar, MessageSquare, Settings, Zap } from 'lucide-react'
import clsx from 'clsx'

const navItems = [
  { path: '/', label: 'Dashboard', icon: Activity },
  { path: '/calendar', label: 'Training Plan', icon: Calendar },
  { path: '/analytics', label: 'Analytics', icon: BarChart2 },
  { path: '/coach', label: 'AI Coach', icon: MessageSquare },
  { path: '/settings', label: 'Settings', icon: Settings },
]

interface LayoutProps {
  children: React.ReactNode
  athleteName?: string
}

export function Layout({ children, athleteName }: LayoutProps) {
  const location = useLocation()

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-56 bg-gray-900 border-r border-gray-800 flex flex-col">
        <div className="p-5 border-b border-gray-800">
          <div className="flex items-center gap-2">
            <Zap className="w-6 h-6 text-blue-400" />
            <div>
              <div className="font-bold text-sm">TriCoach AI</div>
              <div className="text-xs text-gray-500">Triathlon Platform</div>
            </div>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {navItems.map(({ path, label, icon: Icon }) => (
            <Link
              key={path}
              to={path}
              className={clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                location.pathname === path
                  ? 'bg-blue-600/20 text-blue-400 border border-blue-600/30'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800'
              )}
            >
              <Icon className="w-4 h-4" />
              {label}
            </Link>
          ))}
        </nav>

        {athleteName && (
          <div className="p-4 border-t border-gray-800">
            <div className="text-xs text-gray-500">Signed in as</div>
            <div className="text-sm font-medium text-gray-200 truncate">{athleteName}</div>
          </div>
        )}
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto">
        {children}
      </main>
    </div>
  )
}

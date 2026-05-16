import { useQuery } from '@tanstack/react-query'
import { TrendingUp, TrendingDown, Minus, AlertTriangle, CheckCircle, Clock } from 'lucide-react'
import { api } from '../../services/api'
import { FitnessChart } from './FitnessChart'
import { RecoveryCard } from './RecoveryCard'
import type { AppConfig } from '../../types'
import clsx from 'clsx'

interface DashboardProps {
  config: AppConfig
}

function MetricCard({
  label,
  value,
  sub,
  color,
  trend,
}: {
  label: string
  value: string | number
  sub?: string
  color?: string
  trend?: 'up' | 'down' | 'stable'
}) {
  const TrendIcon = trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : Minus
  return (
    <div className="card">
      <div className="metric-label mb-1">{label}</div>
      <div className={clsx('metric-value', color || 'text-white')}>{value}</div>
      {sub && (
        <div className="flex items-center gap-1 mt-1 text-xs text-gray-400">
          {trend && <TrendIcon className="w-3 h-3" />}
          {sub}
        </div>
      )}
    </div>
  )
}

function DisciplineBadge({ discipline, ctl, change }: { discipline: string; ctl: number; change: number }) {
  const colors = { bike: 'orange', run: 'green', swim: 'sky' }
  const color = colors[discipline as keyof typeof colors] || 'gray'
  const isPositive = change >= 0
  return (
    <div className={`card border-l-4 border-${color}-500`}>
      <div className="flex items-center justify-between mb-2">
        <span className={`badge badge-${discipline}`}>{discipline.toUpperCase()}</span>
        <span className={clsx('text-sm font-medium', isPositive ? 'text-green-400' : 'text-red-400')}>
          {isPositive ? '+' : ''}{change.toFixed(1)}
        </span>
      </div>
      <div className={`text-2xl font-bold text-${color}-400`}>{ctl.toFixed(1)}</div>
      <div className="text-xs text-gray-500 mt-1">CTL (4-week change)</div>
    </div>
  )
}

export function Dashboard({ config }: DashboardProps) {
  const { data: stats, isLoading: statsLoading, error: statsError } = useQuery({
    queryKey: ['athlete-stats', config.apiKey, config.athleteId],
    queryFn: () => api.getAthleteStats(config.apiKey, config.athleteId),
    enabled: !!config.apiKey,
  })

  const { data: fitness } = useQuery({
    queryKey: ['fitness-history', config.apiKey, config.athleteId],
    queryFn: () => api.getFitnessHistory(config.apiKey, config.athleteId, 90),
    enabled: !!config.apiKey,
  })

  const { data: summary } = useQuery({
    queryKey: ['performance-summary', config.apiKey, config.athleteId],
    queryFn: () => api.getPerformanceSummary(config.apiKey, config.athleteId),
    enabled: !!config.apiKey,
  })

  const { data: recovery } = useQuery({
    queryKey: ['recovery', config.apiKey, config.athleteId],
    queryFn: () => api.getRecoveryStatus(config.apiKey, config.athleteId),
    enabled: !!config.apiKey,
  })

  if (!config.apiKey) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <AlertTriangle className="w-12 h-12 text-yellow-400 mx-auto mb-4" />
          <h2 className="text-xl font-bold mb-2">Configure Your Account</h2>
          <p className="text-gray-400 mb-4">Add your Intervals.icu API key in Settings to get started.</p>
        </div>
      </div>
    )
  }

  if (statsLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center text-gray-400">
          <Clock className="w-8 h-8 mx-auto mb-3 animate-spin" />
          <p>Loading athlete data...</p>
        </div>
      </div>
    )
  }

  if (statsError) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center text-red-400">
          <AlertTriangle className="w-10 h-10 mx-auto mb-3" />
          <p>Failed to load data. Check your API key and athlete ID.</p>
        </div>
      </div>
    )
  }

  const current = stats?.current_fitness
  const progressions = summary?.discipline_progressions || []

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">{stats?.profile.name || 'Athlete'}</h1>
          <p className="text-gray-400 text-sm">
            FTP: {stats?.profile.ftp ? `${stats.profile.ftp}W` : 'Not set'} &bull;{' '}
            LTHR: {stats?.profile.lthr ? `${stats.profile.lthr} bpm` : 'Not set'}
          </p>
        </div>
        {recovery && (
          <div className={clsx(
            'flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium',
            recovery.status === 'fresh' || recovery.status === 'optimal'
              ? 'bg-green-500/20 text-green-400'
              : recovery.status === 'tired' || recovery.status === 'overreaching'
              ? 'bg-yellow-500/20 text-yellow-400'
              : 'bg-red-500/20 text-red-400'
          )}>
            {recovery.status === 'fresh' || recovery.status === 'optimal'
              ? <CheckCircle className="w-4 h-4" />
              : <AlertTriangle className="w-4 h-4" />}
            {recovery.status.replace('_', ' ').toUpperCase()} &bull; {recovery.readiness_score}/100
          </div>
        )}
      </div>

      {/* PMC Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          label="CTL (Fitness)"
          value={current ? current.ctl.toFixed(1) : '—'}
          sub="Chronic Training Load"
          color="text-blue-400"
          trend="up"
        />
        <MetricCard
          label="ATL (Fatigue)"
          value={current ? current.atl.toFixed(1) : '—'}
          sub="Acute Training Load"
          color="text-orange-400"
        />
        <MetricCard
          label="TSB (Form)"
          value={current ? current.tsb.toFixed(1) : '—'}
          sub={current && current.tsb > 5 ? 'Fresh & ready' : 'Building fitness'}
          color={current && current.tsb > 5 ? 'text-green-400' : 'text-yellow-400'}
        />
        <MetricCard
          label="7-Day Load"
          value={stats?.seven_day_load ? `${stats.seven_day_load}` : '—'}
          sub={`28-day: ${stats?.twenty_eight_day_load || '—'} TSS`}
          color="text-purple-400"
        />
      </div>

      {/* Fitness Chart */}
      {fitness && fitness.length > 0 && (
        <div className="card">
          <h2 className="font-semibold mb-4">Performance Management Chart (90 days)</h2>
          <FitnessChart data={fitness} />
        </div>
      )}

      {/* Discipline Breakdown */}
      {progressions.length > 0 && (
        <div>
          <h2 className="font-semibold mb-3">Discipline Fitness</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {progressions.map(prog => (
              <DisciplineBadge
                key={prog.discipline}
                discipline={prog.discipline}
                ctl={prog.current_fitness}
                change={prog.four_week_change}
              />
            ))}
          </div>
        </div>
      )}

      {/* Recovery & Insights */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {recovery && <RecoveryCard recovery={recovery} />}

        {summary && summary.key_insights.length > 0 && (
          <div className="card">
            <h2 className="font-semibold mb-3">Key Insights</h2>
            <ul className="space-y-2">
              {summary.key_insights.map((insight, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-gray-300">
                  <span className="text-blue-400 mt-0.5">•</span>
                  {insight}
                </li>
              ))}
            </ul>
            {summary.action_items.length > 0 && (
              <>
                <div className="border-t border-gray-800 my-3" />
                <h3 className="text-sm font-medium mb-2 text-yellow-400">Action Items</h3>
                <ul className="space-y-1">
                  {summary.action_items.map((item, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-400">
                      <span className="text-yellow-500 mt-0.5">→</span>
                      {item}
                    </li>
                  ))}
                </ul>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

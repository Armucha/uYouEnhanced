import { useQuery } from '@tanstack/react-query'
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  RadialBarChart,
  RadialBar,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  Legend,
} from 'recharts'
import { format, parseISO } from 'date-fns'
import { TrendingUp, TrendingDown, Minus, AlertTriangle, Shield } from 'lucide-react'
import clsx from 'clsx'
import { api } from '../../services/api'
import type { AppConfig } from '../../types'

interface AnalyticsProps {
  config: AppConfig
}

const DISCIPLINE_COLORS = {
  Ride: '#f97316',
  Run: '#22c55e',
  Swim: '#0ea5e9',
  VirtualRide: '#f97316',
  VirtualRun: '#22c55e',
  Other: '#8b5cf6',
}

function TrendBadge({ direction }: { direction: string }) {
  const Icon = direction === 'improving' ? TrendingUp : direction === 'declining' ? TrendingDown : Minus
  const color = direction === 'improving' ? 'text-green-400' : direction === 'declining' ? 'text-red-400' : 'text-gray-400'
  return <Icon className={clsx('w-4 h-4', color)} />
}

function ForecastCard({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div className="card text-center">
      <div className="text-xs text-gray-400 mb-1">{label}</div>
      <div className={clsx('text-2xl font-bold', color)}>{value.toFixed(1)}</div>
      <div className="text-xs text-gray-500 mt-0.5">CTL</div>
    </div>
  )
}

export function Analytics({ config }: AnalyticsProps) {
  const { data: summary, isLoading } = useQuery({
    queryKey: ['performance-summary', config.apiKey, config.athleteId],
    queryFn: () => api.getPerformanceSummary(config.apiKey, config.athleteId),
    enabled: !!config.apiKey,
  })

  const { data: injuryRisk } = useQuery({
    queryKey: ['injury-risk', config.apiKey, config.athleteId],
    queryFn: () => api.getInjuryRisk(config.apiKey, config.athleteId),
    enabled: !!config.apiKey,
  })

  const { data: trends } = useQuery({
    queryKey: ['trends', config.apiKey, config.athleteId],
    queryFn: () => api.getTrends(config.apiKey, config.athleteId, 90),
    enabled: !!config.apiKey,
  })

  if (!config.apiKey) {
    return (
      <div className="flex items-center justify-center h-full">
        <p className="text-gray-400">Configure your API key in Settings.</p>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <p className="text-gray-400">Loading analytics...</p>
      </div>
    )
  }

  const overallTrend = trends?.find(t => t.discipline === 'overall')
  const trendChartData = overallTrend?.dates.map((d, i) => ({
    date: format(parseISO(d), 'MMM d'),
    CTL: overallTrend.values[i] ?? undefined,
  })) || []

  const predictions = summary?.predictive_analytics
  const distribution = summary?.training_distribution || {}
  const pieData = Object.entries(distribution).map(([name, value]) => ({ name, value }))

  const progressions = summary?.discipline_progressions || []

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">Performance Analytics</h1>

      {/* Predictions */}
      {predictions && (
        <div>
          <h2 className="font-semibold mb-3">CTL Forecast</h2>
          <div className="grid grid-cols-3 gap-3">
            <ForecastCard label="4-Week Forecast" value={predictions.predicted_ctl_4weeks} color="text-blue-400" />
            <ForecastCard label="8-Week Forecast" value={predictions.predicted_ctl_8weeks} color="text-indigo-400" />
            <ForecastCard label="12-Week Forecast" value={predictions.predicted_ctl_12weeks} color="text-purple-400" />
          </div>
        </div>
      )}

      {/* CTL Trend Chart */}
      {trendChartData.length > 0 && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold">Fitness Trend (90 days)</h2>
            {overallTrend && (
              <div className="flex items-center gap-1 text-sm">
                <TrendBadge direction={overallTrend.trend_direction} />
                <span className="text-gray-400 capitalize">{overallTrend.trend_direction}</span>
              </div>
            )}
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <AreaChart data={trendChartData}>
              <defs>
                <linearGradient id="ctlGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#6b7280' }} tickLine={false} interval={12} />
              <YAxis tick={{ fontSize: 10, fill: '#6b7280' }} tickLine={false} />
              <Tooltip
                contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: '8px', fontSize: '12px' }}
              />
              <Area type="monotone" dataKey="CTL" stroke="#3b82f6" fill="url(#ctlGrad)" strokeWidth={2} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Discipline Progressions */}
      {progressions.length > 0 && (
        <div className="card">
          <h2 className="font-semibold mb-4">Discipline Progression</h2>
          <div className="space-y-4">
            {progressions.map(prog => (
              <div key={prog.discipline} className="space-y-1">
                <div className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2">
                    <span className={`badge badge-${prog.discipline}`}>{prog.discipline.toUpperCase()}</span>
                    <span className="text-gray-300">
                      {prog.current_fitness.toFixed(1)} CTL
                    </span>
                    {prog.threshold_estimate && (
                      <span className="text-gray-500 text-xs">
                        Threshold: {prog.threshold_estimate.toFixed(0)}{prog.discipline === 'bike' ? 'W' : ''}
                      </span>
                    )}
                  </div>
                  <div className="text-right">
                    <span className={clsx('text-xs', prog.four_week_change >= 0 ? 'text-green-400' : 'text-red-400')}>
                      {prog.four_week_change >= 0 ? '+' : ''}{prog.four_week_change.toFixed(1)} (4w)
                    </span>
                  </div>
                </div>
                <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                  <div
                    className={clsx(
                      'h-full rounded-full',
                      prog.discipline === 'bike' ? 'bg-orange-500' :
                      prog.discipline === 'run' ? 'bg-green-500' : 'bg-sky-500'
                    )}
                    style={{ width: `${Math.min(prog.current_vs_peak_pct, 100)}%` }}
                  />
                </div>
                <div className="text-xs text-gray-500">
                  {prog.current_vs_peak_pct.toFixed(0)}% of peak ({prog.peak_fitness.toFixed(1)} CTL)
                  {prog.vo2max_estimate && ` | VO2max est: ${prog.vo2max_estimate} ml/kg/min`}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Training Distribution + Injury Risk */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {pieData.length > 0 && (
          <div className="card">
            <h2 className="font-semibold mb-3">Training Distribution (2 weeks)</h2>
            <div className="flex items-center">
              <ResponsiveContainer width="60%" height={160}>
                <PieChart>
                  <Pie data={pieData} cx="50%" cy="50%" innerRadius={40} outerRadius={70} dataKey="value" paddingAngle={3}>
                    {pieData.map((entry) => (
                      <Cell
                        key={entry.name}
                        fill={DISCIPLINE_COLORS[entry.name as keyof typeof DISCIPLINE_COLORS] || '#6b7280'}
                      />
                    ))}
                  </Pie>
                  <Tooltip
                    formatter={(value: number) => [`${value.toFixed(1)}%`, 'TSS Share']}
                    contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: '8px', fontSize: '12px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
              <div className="flex-1 space-y-1.5">
                {pieData.map(entry => (
                  <div key={entry.name} className="flex items-center gap-2 text-xs">
                    <div
                      className="w-2.5 h-2.5 rounded-full"
                      style={{ background: DISCIPLINE_COLORS[entry.name as keyof typeof DISCIPLINE_COLORS] || '#6b7280' }}
                    />
                    <span className="text-gray-400">{entry.name}</span>
                    <span className="text-white ml-auto">{entry.value.toFixed(1)}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {injuryRisk && (
          <div className="card">
            <div className="flex items-center gap-2 mb-3">
              <Shield className="w-4 h-4 text-blue-400" />
              <h2 className="font-semibold">Injury Risk Assessment</h2>
            </div>
            <div className="flex items-end gap-3 mb-4">
              <div className={clsx(
                'text-4xl font-bold',
                injuryRisk.risk_level === 'low' ? 'text-green-400' :
                injuryRisk.risk_level === 'medium' ? 'text-yellow-400' : 'text-red-400'
              )}>
                {injuryRisk.injury_risk_score}
              </div>
              <div className="text-gray-400 text-sm mb-1">/100</div>
              <div className={clsx(
                'badge ml-2 mb-1',
                injuryRisk.risk_level === 'low' ? 'bg-green-500/20 text-green-400' :
                injuryRisk.risk_level === 'medium' ? 'bg-yellow-500/20 text-yellow-400' : 'bg-red-500/20 text-red-400'
              )}>
                {injuryRisk.risk_level.toUpperCase()} RISK
              </div>
            </div>
            <div className="space-y-1 text-sm text-gray-400">
              <div>ACWR: <span className="text-white">{injuryRisk.acwr}</span> (optimal: 0.8–1.3)</div>
              <div>TSB: <span className="text-white">{injuryRisk.tsb}</span></div>
            </div>
            {injuryRisk.recommendations?.length > 0 && (
              <div className="mt-3 space-y-1">
                {injuryRisk.recommendations.slice(0, 2).map((r: string, i: number) => (
                  <p key={i} className="text-xs text-gray-400">• {r}</p>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Predictive recommendations */}
      {predictions?.recommendations && predictions.recommendations.length > 0 && (
        <div className="card">
          <h2 className="font-semibold mb-3">Predictive Recommendations</h2>
          <ul className="space-y-2">
            {predictions.recommendations.map((rec, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-gray-300">
                <AlertTriangle className="w-3 h-3 text-yellow-400 mt-0.5 shrink-0" />
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

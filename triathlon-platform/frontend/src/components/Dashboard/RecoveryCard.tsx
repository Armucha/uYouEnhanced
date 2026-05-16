import clsx from 'clsx'
import { Moon, Heart, AlertTriangle, CheckCircle } from 'lucide-react'
import type { RecoveryStatus } from '../../types'

interface RecoveryCardProps {
  recovery: RecoveryStatus
}

const statusConfig = {
  fresh: { label: 'Fresh', color: 'text-blue-400', bg: 'bg-blue-500/10' },
  optimal: { label: 'Optimal', color: 'text-green-400', bg: 'bg-green-500/10' },
  tired: { label: 'Tired', color: 'text-yellow-400', bg: 'bg-yellow-500/10' },
  overreaching: { label: 'Overreaching', color: 'text-orange-400', bg: 'bg-orange-500/10' },
  overtraining_risk: { label: 'Overtraining Risk', color: 'text-red-400', bg: 'bg-red-500/10' },
  unknown: { label: 'Unknown', color: 'text-gray-400', bg: 'bg-gray-500/10' },
}

const loadColors = {
  rest: 'text-gray-400',
  easy: 'text-green-400',
  moderate: 'text-yellow-400',
  hard: 'text-red-400',
}

export function RecoveryCard({ recovery }: RecoveryCardProps) {
  const config = statusConfig[recovery.status] || statusConfig.unknown
  const isAlert = recovery.status === 'overreaching' || recovery.status === 'overtraining_risk'

  return (
    <div className={clsx('card', isAlert && 'border-orange-700/50')}>
      <div className="flex items-center justify-between mb-4">
        <h2 className="font-semibold">Recovery Status</h2>
        {isAlert
          ? <AlertTriangle className="w-4 h-4 text-orange-400" />
          : <CheckCircle className="w-4 h-4 text-green-400" />}
      </div>

      {/* Readiness gauge */}
      <div className="mb-4">
        <div className="flex items-end justify-between mb-1">
          <span className={clsx('text-4xl font-bold', config.color)}>
            {recovery.readiness_score}
          </span>
          <span className="text-gray-500 text-sm">/100</span>
        </div>
        <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
          <div
            className={clsx(
              'h-full rounded-full transition-all',
              recovery.readiness_score >= 70 ? 'bg-green-500' :
              recovery.readiness_score >= 45 ? 'bg-yellow-500' : 'bg-red-500'
            )}
            style={{ width: `${recovery.readiness_score}%` }}
          />
        </div>
        <div className="flex items-center gap-2 mt-2">
          <span className={clsx('badge', config.bg, config.color)}>{config.label}</span>
          <span className="text-xs text-gray-400">TSB: {recovery.tsb.toFixed(1)}</span>
        </div>
      </div>

      <div className="flex items-center justify-between py-2 border-t border-gray-800">
        <span className="text-sm text-gray-400">Recommended today</span>
        <span className={clsx('text-sm font-semibold capitalize', loadColors[recovery.recommended_load])}>
          {recovery.recommended_load}
        </span>
      </div>

      {recovery.sleep_quality !== undefined && recovery.sleep_quality !== null && (
        <div className="flex items-center gap-2 mt-2 text-sm text-gray-400">
          <Moon className="w-3 h-3" />
          Sleep quality: {recovery.sleep_quality}/10
        </div>
      )}

      {recovery.notes.length > 0 && (
        <div className="mt-3 space-y-1">
          {recovery.notes.map((note, i) => (
            <p key={i} className="text-xs text-orange-300 flex items-start gap-1">
              <span>!</span> {note}
            </p>
          ))}
        </div>
      )}
    </div>
  )
}

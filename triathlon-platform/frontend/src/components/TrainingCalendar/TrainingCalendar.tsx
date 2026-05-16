import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { format, parseISO, addWeeks } from 'date-fns'
import { Calendar, ChevronLeft, ChevronRight, Upload, Zap, Clock, Target } from 'lucide-react'
import clsx from 'clsx'
import { api } from '../../services/api'
import { GoalForm } from './GoalForm'
import type { AppConfig, TrainingPlan, PlannedWorkout } from '../../types'

interface TrainingCalendarProps {
  config: AppConfig
}

const disciplineColors: Record<string, string> = {
  swim: 'border-sky-500 bg-sky-500/10 text-sky-300',
  bike: 'border-orange-500 bg-orange-500/10 text-orange-300',
  run: 'border-green-500 bg-green-500/10 text-green-300',
  strength: 'border-purple-500 bg-purple-500/10 text-purple-300',
  rest: 'border-gray-700 bg-gray-800/50 text-gray-500',
  brick: 'border-yellow-500 bg-yellow-500/10 text-yellow-300',
}

const periodColors: Record<string, string> = {
  base: 'bg-blue-500/20 text-blue-300',
  build: 'bg-orange-500/20 text-orange-300',
  peak: 'bg-red-500/20 text-red-300',
  race: 'bg-purple-500/20 text-purple-300',
  recovery: 'bg-green-500/20 text-green-300',
  transition: 'bg-gray-500/20 text-gray-300',
}

function WorkoutCard({ workout }: { workout: PlannedWorkout }) {
  const [expanded, setExpanded] = useState(false)
  const colorClass = disciplineColors[workout.discipline] || disciplineColors.rest
  const durationMin = Math.round(workout.duration_target_secs / 60)

  return (
    <div
      className={clsx('border rounded-lg p-3 cursor-pointer transition-all', colorClass)}
      onClick={() => setExpanded(!expanded)}
    >
      <div className="flex items-center justify-between mb-1">
        <span className="text-xs font-semibold uppercase tracking-wider opacity-70">
          {workout.discipline}
        </span>
        {workout.is_key_session && (
          <span className="text-xs bg-yellow-500/20 text-yellow-400 px-1 rounded">KEY</span>
        )}
      </div>
      <div className="font-medium text-sm leading-tight">{workout.name}</div>
      <div className="flex items-center gap-3 mt-1 text-xs opacity-60">
        {durationMin > 0 && <span className="flex items-center gap-1"><Clock className="w-3 h-3" />{durationMin}min</span>}
        {workout.tss_target && <span className="flex items-center gap-1"><Target className="w-3 h-3" />{workout.tss_target} TSS</span>}
      </div>

      {expanded && (
        <div className="mt-2 pt-2 border-t border-current/20 space-y-1">
          <p className="text-xs opacity-80">{workout.description}</p>
          {workout.rationale && (
            <p className="text-xs opacity-60 italic">{workout.rationale}</p>
          )}
        </div>
      )}
    </div>
  )
}

export function TrainingCalendar({ config }: TrainingCalendarProps) {
  const [plan, setPlan] = useState<TrainingPlan | null>(null)
  const [currentWeekOffset, setCurrentWeekOffset] = useState(0)
  const [showGoalForm, setShowGoalForm] = useState(false)

  const generateMutation = useMutation({
    mutationFn: (goal: any) => api.generateTrainingPlan(config.apiKey, config.athleteId, goal),
    onSuccess: (data) => {
      setPlan(data)
      setShowGoalForm(false)
    },
  })

  const syncMutation = useMutation({
    mutationFn: () => api.syncPlanToIntervals(config.apiKey, config.athleteId, plan!),
  })

  const displayedWeeks = plan?.weeks.slice(currentWeekOffset, currentWeekOffset + 4) || []
  const totalWeeks = plan?.total_weeks || 0
  const canGoBack = currentWeekOffset > 0
  const canGoForward = currentWeekOffset + 4 < totalWeeks

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Training Plan</h1>
          {plan && (
            <p className="text-gray-400 text-sm mt-0.5">
              {plan.total_weeks} weeks &bull; {plan.periodization_model}
            </p>
          )}
        </div>
        <div className="flex gap-2">
          {plan && (
            <button
              onClick={() => syncMutation.mutate()}
              disabled={syncMutation.isPending}
              className="btn-secondary flex items-center gap-2"
            >
              <Upload className="w-4 h-4" />
              {syncMutation.isPending ? 'Syncing...' : 'Sync to Intervals.icu'}
            </button>
          )}
          <button
            onClick={() => setShowGoalForm(true)}
            className="btn-primary flex items-center gap-2"
          >
            <Zap className="w-4 h-4" />
            {plan ? 'Regenerate Plan' : 'Generate Plan'}
          </button>
        </div>
      </div>

      {syncMutation.isSuccess && (
        <div className="card bg-green-900/20 border-green-700/50 text-green-400 text-sm">
          Synced {(syncMutation.data as any)?.synced_count} workouts to Intervals.icu
        </div>
      )}

      {showGoalForm && (
        <GoalForm
          onSubmit={(goal) => generateMutation.mutate(goal)}
          onCancel={() => setShowGoalForm(false)}
          isLoading={generateMutation.isPending}
        />
      )}

      {generateMutation.isPending && (
        <div className="card text-center py-12 text-gray-400">
          <Zap className="w-8 h-8 mx-auto mb-3 text-blue-400 animate-pulse" />
          <p>Generating your personalized training plan...</p>
          <p className="text-sm mt-1 text-gray-500">Applying adaptive periodization model</p>
        </div>
      )}

      {plan && !generateMutation.isPending && (
        <>
          {/* Plan summary */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <div className="card text-center">
              <div className="metric-value text-blue-400">{plan.total_weeks}</div>
              <div className="metric-label">Total Weeks</div>
            </div>
            <div className="card text-center">
              <div className="metric-value text-green-400">{plan.target_peak_ctl?.toFixed(0) || '—'}</div>
              <div className="metric-label">Target Peak CTL</div>
            </div>
            <div className="card text-center">
              <div className="metric-value text-orange-400">{plan.weeks.reduce((s, w) => s + w.target_tss, 0).toLocaleString()}</div>
              <div className="metric-label">Total TSS</div>
            </div>
            <div className="card text-center">
              <div className="metric-value text-purple-400">{plan.race_date || '—'}</div>
              <div className="metric-label">Race Date</div>
            </div>
          </div>

          {/* Recommendations */}
          {plan.recommendations.length > 0 && (
            <div className="card">
              <h3 className="font-semibold mb-3">Coach Recommendations</h3>
              <ul className="space-y-2">
                {plan.recommendations.map((rec, i) => (
                  <li key={i} className="text-sm text-gray-300 flex items-start gap-2">
                    <span className="text-blue-400 mt-0.5 shrink-0">•</span>
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Week navigation */}
          <div className="flex items-center justify-between">
            <h2 className="font-semibold">Weekly Schedule</h2>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setCurrentWeekOffset(o => Math.max(0, o - 4))}
                disabled={!canGoBack}
                className="btn-secondary p-1.5 disabled:opacity-30"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="text-sm text-gray-400">
                Weeks {currentWeekOffset + 1}–{Math.min(currentWeekOffset + 4, totalWeeks)} of {totalWeeks}
              </span>
              <button
                onClick={() => setCurrentWeekOffset(o => Math.min(totalWeeks - 4, o + 4))}
                disabled={!canGoForward}
                className="btn-secondary p-1.5 disabled:opacity-30"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Weeks grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
            {displayedWeeks.map(week => (
              <div key={week.week_number} className="card space-y-3">
                <div className="flex items-start justify-between">
                  <div>
                    <div className="text-xs text-gray-500">Week {week.week_number}</div>
                    <div className="font-medium text-sm">
                      {format(parseISO(week.start_date), 'MMM d')} – {format(parseISO(week.end_date), 'MMM d')}
                    </div>
                  </div>
                  <span className={clsx('badge', periodColors[week.period_type] || '')}>
                    {week.period_type}
                  </span>
                </div>

                <p className="text-xs text-gray-400">{week.weekly_focus}</p>

                <div className="flex gap-3 text-xs text-gray-400">
                  <span>TSS: <span className="text-white">{week.target_tss}</span></span>
                  <span>{week.target_hours}h</span>
                </div>

                <div className="space-y-2">
                  {week.workouts.map(workout => (
                    <WorkoutCard key={workout.id} workout={workout} />
                  ))}
                </div>

                {week.coaching_notes && (
                  <p className="text-xs text-gray-500 italic border-t border-gray-800 pt-2">
                    {week.coaching_notes}
                  </p>
                )}
              </div>
            ))}
          </div>
        </>
      )}

      {!plan && !generateMutation.isPending && !showGoalForm && (
        <div className="card text-center py-16">
          <Calendar className="w-12 h-12 mx-auto mb-4 text-gray-600" />
          <h2 className="text-lg font-semibold mb-2">No Training Plan Yet</h2>
          <p className="text-gray-400 mb-4">Generate a personalized plan based on your goals and current fitness.</p>
          <button onClick={() => setShowGoalForm(true)} className="btn-primary">
            Get Started
          </button>
        </div>
      )}
    </div>
  )
}

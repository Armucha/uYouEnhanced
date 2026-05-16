import { useState } from 'react'
import { X } from 'lucide-react'
import type { UserGoal } from '../../types'

interface GoalFormProps {
  onSubmit: (goal: UserGoal) => void
  onCancel: () => void
  isLoading: boolean
}

const GOAL_TYPES = [
  { value: 'race_preparation', label: 'Race Preparation' },
  { value: 'endurance_improvement', label: 'Endurance Improvement' },
  { value: 'ftp_development', label: 'FTP Development' },
  { value: 'pace_optimization', label: 'Pace Optimization' },
  { value: 'recovery_management', label: 'Recovery Management' },
  { value: 'injury_prevention', label: 'Injury Prevention' },
]

const RACE_DISTANCES = [
  { value: 'sprint', label: 'Sprint Triathlon' },
  { value: 'olympic', label: 'Olympic Triathlon' },
  { value: '70.3', label: 'Half Ironman (70.3)' },
  { value: 'ironman', label: 'Full Ironman' },
  { value: 'half_marathon', label: 'Half Marathon' },
  { value: 'marathon', label: 'Marathon' },
  { value: '5k', label: '5K Run' },
  { value: '10k', label: '10K Run' },
]

const DISCIPLINES = ['swim', 'bike', 'run']

export function GoalForm({ onSubmit, onCancel, isLoading }: GoalFormProps) {
  const [goalType, setGoalType] = useState('race_preparation')
  const [description, setDescription] = useState('')
  const [raceDate, setRaceDate] = useState('')
  const [raceDistance, setRaceDistance] = useState('olympic')
  const [raceName, setRaceName] = useState('')
  const [targetFtp, setTargetFtp] = useState('')
  const [weeklyHours, setWeeklyHours] = useState('10')
  const [priorities, setPriorities] = useState<string[]>([])

  const toggleDiscipline = (d: string) => {
    setPriorities(prev =>
      prev.includes(d) ? prev.filter(x => x !== d) : [...prev, d]
    )
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const goal: UserGoal = {
      goal_type: goalType,
      description: description || GOAL_TYPES.find(g => g.value === goalType)?.label || goalType,
      race_date: raceDate || undefined,
      race_distance: raceDistance || undefined,
      race_name: raceName || undefined,
      target_ftp: targetFtp ? parseInt(targetFtp) : undefined,
      weekly_hours_available: weeklyHours ? parseFloat(weeklyHours) : 10,
      priority_disciplines: priorities,
    }
    onSubmit(goal)
  }

  return (
    <div className="card border-blue-700/40">
      <div className="flex items-center justify-between mb-5">
        <h2 className="font-semibold text-lg">Set Your Training Goal</h2>
        <button onClick={onCancel} className="text-gray-400 hover:text-white">
          <X className="w-5 h-5" />
        </button>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1">Goal Type</label>
            <select
              value={goalType}
              onChange={e => setGoalType(e.target.value)}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
            >
              {GOAL_TYPES.map(g => (
                <option key={g.value} value={g.value}>{g.label}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm text-gray-400 mb-1">Weekly Hours Available</label>
            <input
              type="number"
              min="3"
              max="25"
              step="0.5"
              value={weeklyHours}
              onChange={e => setWeeklyHours(e.target.value)}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {goalType === 'race_preparation' && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">Race Date</label>
              <input
                type="date"
                value={raceDate}
                onChange={e => setRaceDate(e.target.value)}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Race Distance</label>
              <select
                value={raceDistance}
                onChange={e => setRaceDistance(e.target.value)}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              >
                {RACE_DISTANCES.map(d => (
                  <option key={d.value} value={d.value}>{d.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Race Name (optional)</label>
              <input
                type="text"
                value={raceName}
                onChange={e => setRaceName(e.target.value)}
                placeholder="e.g. Ironman Barcelona"
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>
        )}

        {goalType === 'ftp_development' && (
          <div>
            <label className="block text-sm text-gray-400 mb-1">Target FTP (watts)</label>
            <input
              type="number"
              value={targetFtp}
              onChange={e => setTargetFtp(e.target.value)}
              placeholder="e.g. 280"
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
            />
          </div>
        )}

        <div>
          <label className="block text-sm text-gray-400 mb-2">Priority Disciplines (optional)</label>
          <div className="flex gap-2">
            {DISCIPLINES.map(d => (
              <button
                key={d}
                type="button"
                onClick={() => toggleDiscipline(d)}
                className={`px-4 py-1.5 rounded-full text-sm font-medium border transition-colors ${
                  priorities.includes(d)
                    ? `badge-${d} border-current`
                    : 'border-gray-700 text-gray-400 hover:border-gray-500'
                }`}
              >
                {d.charAt(0).toUpperCase() + d.slice(1)}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-sm text-gray-400 mb-1">Custom Description (optional)</label>
          <textarea
            value={description}
            onChange={e => setDescription(e.target.value)}
            placeholder="Any specific notes about your goal..."
            rows={2}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500 resize-none"
          />
        </div>

        <div className="flex gap-3 pt-2">
          <button type="submit" disabled={isLoading} className="btn-primary flex-1">
            {isLoading ? 'Generating...' : 'Generate Training Plan'}
          </button>
          <button type="button" onClick={onCancel} className="btn-secondary">
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}

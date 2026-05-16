export interface AthleteProfile {
  id: string
  name: string
  email?: string
  sex?: string
  weight?: number
  ftp?: number
  lthr?: number
  run_ftp?: number
  swim_threshold?: number
  timezone?: string
}

export interface FitnessMetrics {
  date: string
  ctl: number
  atl: number
  tsb: number
  ctl_run?: number
  atl_run?: number
  ctl_ride?: number
  atl_ride?: number
  ctl_swim?: number
  atl_swim?: number
  ramprate?: number
}

export interface WellnessData {
  date: string
  hrv?: number
  rhr?: number
  sleep_secs?: number
  sleep_quality?: number
  fatigue?: number
  mood?: number
  motivation?: number
  soreness?: number
  weight?: number
}

export interface Activity {
  id: string
  date: string
  name: string
  sport_type: string
  distance?: number
  moving_time?: number
  average_heartrate?: number
  average_watts?: number
  normalized_power?: number
  tss?: number
  training_load?: number
}

export interface RecoveryStatus {
  date: string
  status: 'fresh' | 'optimal' | 'tired' | 'overreaching' | 'overtraining_risk' | 'unknown'
  tsb: number
  readiness_score: number
  recommended_load: 'rest' | 'easy' | 'moderate' | 'hard'
  hrv_trend?: string
  sleep_quality?: number
  notes: string[]
}

export interface AthleteStats {
  profile: AthleteProfile
  current_fitness?: FitnessMetrics
  recent_wellness?: WellnessData
  seven_day_load?: number
  twenty_eight_day_load?: number
  peak_ctl?: number
}

export interface DisciplineProgression {
  discipline: string
  current_fitness: number
  four_week_change: number
  twelve_week_change: number
  peak_fitness: number
  peak_fitness_date?: string
  current_vs_peak_pct: number
  vo2max_estimate?: number
  threshold_estimate?: number
}

export interface PredictiveAnalytics {
  athlete_id: string
  forecast_date: string
  predicted_ctl_4weeks: number
  predicted_ctl_8weeks: number
  predicted_ctl_12weeks: number
  injury_risk_score: number
  overtraining_risk: 'low' | 'medium' | 'high'
  race_readiness?: number
  predicted_ftp?: number
  recommendations: string[]
}

export interface PerformanceTrend {
  discipline: string
  metric: string
  dates: string[]
  values: (number | null)[]
  trend_direction: 'improving' | 'declining' | 'stable'
  trend_rate?: number
  confidence: number
}

export interface GoalProgress {
  goal_type: string
  current_value?: number
  target_value?: number
  progress_pct?: number
  weeks_remaining?: number
  on_track: boolean
  notes: string
}

export interface PerformanceSummary {
  athlete_id: string
  generated_at: string
  fitness_trends: PerformanceTrend[]
  recovery_status: RecoveryStatus
  discipline_progressions: DisciplineProgression[]
  predictive_analytics: PredictiveAnalytics
  goal_progress: GoalProgress[]
  weekly_compliance: number
  training_distribution: Record<string, number>
  key_insights: string[]
  action_items: string[]
}

export interface WorkoutInterval {
  duration_secs: number
  power_target?: number
  pace_target?: string
  hr_zone?: string
  rpe?: number
  description: string
}

export interface PlannedWorkout {
  id: string
  date: string
  discipline: string
  name: string
  description: string
  duration_target_secs: number
  tss_target?: number
  intervals: WorkoutInterval[]
  zone_distribution: Record<string, number>
  rationale: string
  is_key_session: boolean
  period_type: string
}

export interface TrainingWeek {
  week_number: number
  start_date: string
  end_date: string
  period_type: string
  workouts: PlannedWorkout[]
  target_tss: number
  target_hours: number
  key_sessions: string[]
  weekly_focus: string
  coaching_notes: string
}

export interface TrainingPlan {
  id: string
  athlete_id: string
  goal_type: string
  goal_description: string
  race_date?: string
  race_distance?: string
  created_at: string
  weeks: TrainingWeek[]
  total_weeks: number
  periodization_model: string
  target_peak_ctl?: number
  recommendations: string[]
}

export interface UserGoal {
  goal_type: string
  description: string
  race_date?: string
  race_distance?: string
  race_name?: string
  target_ftp?: number
  target_run_pace?: string
  weekly_hours_available?: number
  priority_disciplines?: string[]
}

export interface AppConfig {
  apiKey: string
  athleteId: string
  anthropicKey: string
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

import axios from 'axios'
import type {
  AthleteStats,
  FitnessMetrics,
  RecoveryStatus,
  PerformanceSummary,
  PredictiveAnalytics,
  PerformanceTrend,
  TrainingPlan,
  UserGoal,
  DisciplineProgression,
  Activity,
} from '../types'

const BASE_URL = '/api/v1'

function buildParams(apiKey: string, athleteId: string, extra?: Record<string, unknown>) {
  return { api_key: apiKey, athlete_id: athleteId, ...extra }
}

export const api = {
  async getAthleteStats(apiKey: string, athleteId: string): Promise<AthleteStats> {
    const { data } = await axios.get(`${BASE_URL}/athlete/stats`, {
      params: buildParams(apiKey, athleteId),
    })
    return data
  },

  async getFitnessHistory(apiKey: string, athleteId: string, days = 90): Promise<FitnessMetrics[]> {
    const { data } = await axios.get(`${BASE_URL}/athlete/fitness-history`, {
      params: buildParams(apiKey, athleteId, { days }),
    })
    return data
  },

  async getActivities(apiKey: string, athleteId: string, days = 30): Promise<Activity[]> {
    const { data } = await axios.get(`${BASE_URL}/athlete/activities`, {
      params: buildParams(apiKey, athleteId, { days }),
    })
    return data
  },

  async getRecoveryStatus(apiKey: string, athleteId: string): Promise<RecoveryStatus> {
    const { data } = await axios.get(`${BASE_URL}/athlete/recovery`, {
      params: buildParams(apiKey, athleteId),
    })
    return data
  },

  async getPerformanceSummary(apiKey: string, athleteId: string): Promise<PerformanceSummary> {
    const { data } = await axios.get(`${BASE_URL}/analytics/performance-summary`, {
      params: buildParams(apiKey, athleteId),
    })
    return data
  },

  async getPredictions(apiKey: string, athleteId: string, goal?: UserGoal): Promise<PredictiveAnalytics> {
    const { data } = await axios.post(
      `${BASE_URL}/analytics/predict`,
      goal || null,
      { params: buildParams(apiKey, athleteId) }
    )
    return data
  },

  async getTrends(apiKey: string, athleteId: string, days = 90): Promise<PerformanceTrend[]> {
    const { data } = await axios.get(`${BASE_URL}/analytics/trends`, {
      params: buildParams(apiKey, athleteId, { days }),
    })
    return data
  },

  async getInjuryRisk(apiKey: string, athleteId: string) {
    const { data } = await axios.get(`${BASE_URL}/analytics/injury-risk`, {
      params: buildParams(apiKey, athleteId),
    })
    return data
  },

  async generateTrainingPlan(apiKey: string, athleteId: string, goal: UserGoal): Promise<TrainingPlan> {
    const { data } = await axios.post(
      `${BASE_URL}/training/generate-plan`,
      goal,
      { params: buildParams(apiKey, athleteId) }
    )
    return data
  },

  async syncPlanToIntervals(apiKey: string, athleteId: string, plan: TrainingPlan) {
    const { data } = await axios.post(
      `${BASE_URL}/training/sync-plan`,
      plan,
      { params: buildParams(apiKey, athleteId) }
    )
    return data
  },

  async getDisciplineProgression(apiKey: string, athleteId: string, discipline: string): Promise<DisciplineProgression> {
    const { data } = await axios.get(`${BASE_URL}/training/discipline-progression`, {
      params: buildParams(apiKey, athleteId, { discipline }),
    })
    return data
  },

  async sendChatMessage(
    message: string,
    apiKey: string,
    athleteId: string,
    sessionId = 'default'
  ) {
    const { data } = await axios.post(`${BASE_URL}/chat/message`, {
      message,
      api_key: apiKey,
      athlete_id: athleteId,
      session_id: sessionId,
    })
    return data
  },

  async resetChatSession(athleteId: string, sessionId = 'default') {
    await axios.delete(`${BASE_URL}/chat/session/${athleteId}/${sessionId}`)
  },
}

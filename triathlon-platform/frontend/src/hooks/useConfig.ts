import { useState, useCallback } from 'react'
import type { AppConfig } from '../types'

const STORAGE_KEY = 'triathlon_platform_config'

function loadConfig(): AppConfig {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) return JSON.parse(stored)
  } catch {}
  return { apiKey: '', athleteId: 'i0', anthropicKey: '' }
}

export function useConfig() {
  const [config, setConfigState] = useState<AppConfig>(loadConfig)

  const setConfig = useCallback((updates: Partial<AppConfig>) => {
    setConfigState(prev => {
      const next = { ...prev, ...updates }
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
      return next
    })
  }, [])

  const isConfigured = Boolean(config.apiKey && config.athleteId)

  return { config, setConfig, isConfigured }
}

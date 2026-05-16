import { useState } from 'react'
import { Eye, EyeOff, Save, ExternalLink } from 'lucide-react'
import type { AppConfig } from '../../types'

interface SettingsProps {
  config: AppConfig
  onSave: (updates: Partial<AppConfig>) => void
}

export function Settings({ config, onSave }: SettingsProps) {
  const [apiKey, setApiKey] = useState(config.apiKey)
  const [athleteId, setAthleteId] = useState(config.athleteId)
  const [anthropicKey, setAnthropicKey] = useState(config.anthropicKey)
  const [showApiKey, setShowApiKey] = useState(false)
  const [showAnthropicKey, setShowAnthropicKey] = useState(false)
  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    onSave({ apiKey, athleteId, anthropicKey })
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="p-6 max-w-2xl">
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      <div className="space-y-6">
        {/* Intervals.icu */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold">Intervals.icu Connection</h2>
            <a
              href="https://intervals.icu/settings"
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-blue-400 hover:text-blue-300 flex items-center gap-1"
            >
              Get API key <ExternalLink className="w-3 h-3" />
            </a>
          </div>

          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">API Key</label>
              <div className="relative">
                <input
                  type={showApiKey ? 'text' : 'password'}
                  value={apiKey}
                  onChange={e => setApiKey(e.target.value)}
                  placeholder="Your Intervals.icu API key"
                  className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm pr-10 focus:outline-none focus:border-blue-500"
                />
                <button
                  type="button"
                  onClick={() => setShowApiKey(!showApiKey)}
                  className="absolute right-3 top-2.5 text-gray-400 hover:text-gray-200"
                >
                  {showApiKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              <p className="text-xs text-gray-500 mt-1">
                Find in Intervals.icu Settings → API. Keep this private.
              </p>
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1">Athlete ID</label>
              <input
                type="text"
                value={athleteId}
                onChange={e => setAthleteId(e.target.value)}
                placeholder="i0 (your account) or a specific ID"
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              />
              <p className="text-xs text-gray-500 mt-1">
                Use <code className="text-blue-400">i0</code> for your own account, or a specific athlete ID for coaching.
              </p>
            </div>
          </div>
        </div>

        {/* AI Coach */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold">AI Coach (Claude)</h2>
            <a
              href="https://console.anthropic.com"
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-blue-400 hover:text-blue-300 flex items-center gap-1"
            >
              Get API key <ExternalLink className="w-3 h-3" />
            </a>
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">Anthropic API Key</label>
            <div className="relative">
              <input
                type={showAnthropicKey ? 'text' : 'password'}
                value={anthropicKey}
                onChange={e => setAnthropicKey(e.target.value)}
                placeholder="sk-ant-..."
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm pr-10 focus:outline-none focus:border-blue-500"
              />
              <button
                type="button"
                onClick={() => setShowAnthropicKey(!showAnthropicKey)}
                className="absolute right-3 top-2.5 text-gray-400 hover:text-gray-200"
              >
                {showAnthropicKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Required for the AI coaching chatbot. Used server-side via your backend .env file.
            </p>
          </div>
        </div>

        {/* Backend config note */}
        <div className="card bg-gray-800/50 border-gray-700">
          <h3 className="font-medium mb-2 text-sm">Backend Configuration</h3>
          <p className="text-xs text-gray-400 mb-3">
            The AI Coach and API calls are proxied through your local FastAPI backend.
            Create a <code className="text-blue-400">.env</code> file in the backend directory:
          </p>
          <pre className="bg-gray-900 rounded-lg p-3 text-xs text-green-400 overflow-x-auto">
{`INTERVALS_API_KEY=your_key_here
INTERVALS_ATHLETE_ID=i0
ANTHROPIC_API_KEY=sk-ant-...`}
          </pre>
        </div>

        <button
          onClick={handleSave}
          className="btn-primary flex items-center gap-2 w-full justify-center"
        >
          <Save className="w-4 h-4" />
          {saved ? 'Saved!' : 'Save Settings'}
        </button>
      </div>
    </div>
  )
}

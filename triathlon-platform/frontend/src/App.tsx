import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Layout } from './components/Layout/Layout'
import { Dashboard } from './components/Dashboard/Dashboard'
import { TrainingCalendar } from './components/TrainingCalendar/TrainingCalendar'
import { Analytics } from './components/Analytics/Analytics'
import { AiCoach } from './components/AiCoach/AiCoach'
import { Settings } from './components/Settings/Settings'
import { useConfig } from './hooks/useConfig'

export default function App() {
  const { config, setConfig } = useConfig()

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="*"
          element={
            <Layout athleteName={undefined}>
              <Routes>
                <Route path="/" element={<Dashboard config={config} />} />
                <Route path="/calendar" element={<TrainingCalendar config={config} />} />
                <Route path="/analytics" element={<Analytics config={config} />} />
                <Route path="/coach" element={<AiCoach config={config} />} />
                <Route
                  path="/settings"
                  element={<Settings config={config} onSave={setConfig} />}
                />
              </Routes>
            </Layout>
          }
        />
      </Routes>
    </BrowserRouter>
  )
}

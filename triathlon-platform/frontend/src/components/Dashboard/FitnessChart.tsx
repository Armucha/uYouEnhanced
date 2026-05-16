import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts'
import { format, parseISO } from 'date-fns'
import type { FitnessMetrics } from '../../types'

interface FitnessChartProps {
  data: FitnessMetrics[]
}

export function FitnessChart({ data }: FitnessChartProps) {
  const formatted = data.map(d => ({
    ...d,
    dateLabel: format(parseISO(d.date), 'MMM d'),
    tsb: Math.round(d.tsb * 10) / 10,
    ctl: Math.round(d.ctl * 10) / 10,
    atl: Math.round(d.atl * 10) / 10,
  }))

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (!active || !payload) return null
    return (
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-3 text-xs">
        <p className="font-medium mb-1">{label}</p>
        {payload.map((entry: any) => (
          <p key={entry.name} style={{ color: entry.color }}>
            {entry.name}: {entry.value}
          </p>
        ))}
      </div>
    )
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={formatted} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
        <XAxis
          dataKey="dateLabel"
          tick={{ fontSize: 11, fill: '#6b7280' }}
          tickLine={false}
          interval={Math.floor(formatted.length / 8)}
        />
        <YAxis tick={{ fontSize: 11, fill: '#6b7280' }} tickLine={false} />
        <Tooltip content={<CustomTooltip />} />
        <Legend
          wrapperStyle={{ fontSize: '12px', paddingTop: '8px' }}
          formatter={(value) => value.toUpperCase()}
        />
        <ReferenceLine y={0} stroke="#374151" strokeDasharray="4 4" />
        <Line
          type="monotone"
          dataKey="ctl"
          name="CTL"
          stroke="#3b82f6"
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 4 }}
        />
        <Line
          type="monotone"
          dataKey="atl"
          name="ATL"
          stroke="#f97316"
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 4 }}
        />
        <Line
          type="monotone"
          dataKey="tsb"
          name="TSB"
          stroke="#22c55e"
          strokeWidth={1.5}
          strokeDasharray="5 3"
          dot={false}
          activeDot={{ r: 4 }}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}

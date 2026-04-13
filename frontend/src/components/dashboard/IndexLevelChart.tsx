import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import type { IndexLevel } from '../../types'

interface IndexLevelChartProps {
    data: IndexLevel[]
}

export default function IndexLevelChart({ data }: IndexLevelChartProps) {
    const chartData = [...data]
        .sort((a, b) => a.date.localeCompare(b.date))
        .map((d) => ({
            date: d.date,
            PR: d.level_pr,
            NTR: d.level_ntr,
        }))

    if (chartData.length === 0) {
        return (
            <div className="flex items-center justify-center h-64 text-gray-400">
                No index data to display
            </div>
        )
    }

    return (
        <ResponsiveContainer width="100%" height={320}>
            <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis domain={['auto', 'auto']} tick={{ fontSize: 12 }} />
                <Tooltip
                    formatter={(value: number) => value.toFixed(2)}
                    labelFormatter={(label) => `Date: ${label}`}
                />
                <Legend />
                <Line type="monotone" dataKey="PR" stroke="#2563eb" strokeWidth={2} dot={false} name="Price Return" />
                <Line type="monotone" dataKey="NTR" stroke="#16a34a" strokeWidth={2} dot={false} name="Net Total Return" />
            </LineChart>
        </ResponsiveContainer>
    )
}

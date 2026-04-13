import { useEffect, useState } from 'react'
import { getIndexLevels, calculateIndex } from '../services/api'
import type { IndexLevel } from '../types'
import StatusBadge from '../components/common/StatusBadge'
import { formatNumber, formatPercent, formatDate } from '../utils/format'

export default function IndicesPage() {
    const [levels, setLevels] = useState<IndexLevel[]>([])
    const [isLoading, setIsLoading] = useState(false)
    const [calcDate, setCalcDate] = useState('')
    const [calcMessage, setCalcMessage] = useState('')

    const fetchLevels = async () => {
        setIsLoading(true)
        try {
            const res = await getIndexLevels()
            setLevels(res.data)
        } catch {
            // API not available
        }
        setIsLoading(false)
    }

    useEffect(() => {
        fetchLevels()
    }, [])

    const handleCalculate = async () => {
        if (!calcDate) return
        setCalcMessage('Calculating...')
        try {
            const res = await calculateIndex(calcDate)
            setCalcMessage(res.data.message)
            fetchLevels()
        } catch (err: unknown) {
            const message = err instanceof Error ? err.message : 'Calculation failed'
            setCalcMessage(message)
        }
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-900">Index Levels</h1>
                <button
                    onClick={fetchLevels}
                    disabled={isLoading}
                    className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 text-sm"
                >
                    Refresh
                </button>
            </div>

            {/* Calculate Panel */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                <h3 className="text-lg font-semibold mb-3">Calculate Index</h3>
                <div className="flex items-center gap-4">
                    <input
                        type="date"
                        value={calcDate}
                        onChange={(e) => setCalcDate(e.target.value)}
                        className="border border-gray-300 rounded-lg px-4 py-2 text-sm"
                    />
                    <button
                        onClick={handleCalculate}
                        disabled={!calcDate}
                        className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 text-sm"
                    >
                        Calculate
                    </button>
                    {calcMessage && <span className="text-sm text-gray-600">{calcMessage}</span>}
                </div>
            </div>

            {/* Levels Table */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                        <tr>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Index</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">PR Level</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">NTR Level</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Daily Return (PR)</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Divisor</th>
                            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase">Status</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                        {levels.map((level) => (
                            <tr key={level.id} className="hover:bg-gray-50">
                                <td className="px-4 py-3 text-sm font-medium">{formatDate(level.date)}</td>
                                <td className="px-4 py-3 text-sm">{level.index_name}</td>
                                <td className="px-4 py-3 text-sm text-right font-mono">{formatNumber(level.level_pr)}</td>
                                <td className="px-4 py-3 text-sm text-right font-mono">{formatNumber(level.level_ntr)}</td>
                                <td className={`px-4 py-3 text-sm text-right font-mono ${level.daily_return_pr != null && level.daily_return_pr >= 0 ? 'text-green-600' : 'text-red-600'
                                    }`}>
                                    {level.daily_return_pr != null ? formatPercent(level.daily_return_pr) : '—'}
                                </td>
                                <td className="px-4 py-3 text-sm text-right font-mono">{formatNumber(level.divisor, 4)}</td>
                                <td className="px-4 py-3 text-sm text-center">
                                    <StatusBadge status={level.status} />
                                </td>
                            </tr>
                        ))}
                        {levels.length === 0 && (
                            <tr>
                                <td colSpan={7} className="px-4 py-12 text-center text-gray-500">
                                    No index levels calculated yet. Use the Calculate panel above to get started.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    )
}

import { useEffect, useState } from 'react'
import { getValidationResults, runValidation, evaluatePublish } from '../services/api'
import type { ValidationResult } from '../types'
import StatusBadge from '../components/common/StatusBadge'
import { formatDateTime } from '../utils/format'

export default function ValidationPage() {
    const [results, setResults] = useState<ValidationResult[]>([])
    const [isLoading, setIsLoading] = useState(false)
    const [runDate, setRunDate] = useState('')
    const [message, setMessage] = useState('')
    const [filterStatus, setFilterStatus] = useState('')

    const fetchResults = async () => {
        setIsLoading(true)
        try {
            const res = await getValidationResults(filterStatus ? { status: filterStatus } : undefined)
            setResults(res.data)
        } catch {
            // API not available
        }
        setIsLoading(false)
    }

    useEffect(() => {
        fetchResults()
    }, [filterStatus])

    const handleRunValidation = async () => {
        if (!runDate) return
        setMessage('Running validation...')
        try {
            const res = await runValidation(runDate)
            setMessage(`${res.data.message} — ${res.data.passed} passed, ${res.data.failed} failed, ${res.data.warnings} warnings`)
            fetchResults()
        } catch (err: unknown) {
            const msg = err instanceof Error ? err.message : 'Validation failed'
            setMessage(msg)
        }
    }

    const handleEvaluatePublish = async () => {
        if (!runDate) return
        setMessage('Evaluating publish gate...')
        try {
            const res = await evaluatePublish(runDate)
            setMessage(`Publish decision: ${res.data.decision} — ${res.data.reason}`)
        } catch (err: unknown) {
            const msg = err instanceof Error ? err.message : 'Publish evaluation failed'
            setMessage(msg)
        }
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-900">Validation</h1>
                <select
                    value={filterStatus}
                    onChange={(e) => setFilterStatus(e.target.value)}
                    className="border border-gray-300 rounded-lg px-3 py-2 text-sm"
                >
                    <option value="">All Results</option>
                    <option value="PASS">Pass Only</option>
                    <option value="FAIL">Failures Only</option>
                    <option value="WARN">Warnings Only</option>
                </select>
            </div>

            {/* Run Validation Panel */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                <h3 className="text-lg font-semibold mb-3">Run Validation</h3>
                <div className="flex items-center gap-4 flex-wrap">
                    <input
                        type="date"
                        value={runDate}
                        onChange={(e) => setRunDate(e.target.value)}
                        className="border border-gray-300 rounded-lg px-4 py-2 text-sm"
                    />
                    <button
                        onClick={handleRunValidation}
                        disabled={!runDate || isLoading}
                        className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 text-sm"
                    >
                        Run Validation
                    </button>
                    <button
                        onClick={handleEvaluatePublish}
                        disabled={!runDate || isLoading}
                        className="px-4 py-2 bg-orange-600 text-white rounded-lg hover:bg-orange-700 disabled:opacity-50 text-sm"
                    >
                        Evaluate Publish
                    </button>
                </div>
                {message && <p className="text-sm text-gray-600 mt-3">{message}</p>}
            </div>

            {/* Results Table */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                        <tr>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Rule</th>
                            <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase">Status</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Ticker</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Message</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Checked At</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                        {results.map((r) => (
                            <tr key={r.id} className="hover:bg-gray-50">
                                <td className="px-4 py-3 text-sm font-medium text-gray-900">{r.rule_name}</td>
                                <td className="px-4 py-3 text-sm text-center">
                                    <StatusBadge status={r.status} />
                                </td>
                                <td className="px-4 py-3 text-sm font-mono">{r.affected_ticker || '—'}</td>
                                <td className="px-4 py-3 text-sm text-gray-600 max-w-md truncate">{r.message}</td>
                                <td className="px-4 py-3 text-sm text-gray-500">{formatDateTime(r.checked_at)}</td>
                            </tr>
                        ))}
                        {results.length === 0 && (
                            <tr>
                                <td colSpan={5} className="px-4 py-12 text-center text-gray-500">
                                    No validation results. Run validation using the panel above.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    )
}

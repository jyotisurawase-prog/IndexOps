import { useEffect, useState } from 'react'
import { getConstituents } from '../services/api'
import type { Constituent } from '../types'

export default function RebalancePage() {
    const [constituents, setConstituents] = useState<Constituent[]>([])
    const [isLoading, setIsLoading] = useState(false)

    useEffect(() => {
        const fetch = async () => {
            setIsLoading(true)
            try {
                const res = await getConstituents()
                setConstituents(res.data)
            } catch {
                // API not available
            }
            setIsLoading(false)
        }
        fetch()
    }, [])

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-900">Rebalance</h1>
            </div>

            {/* Current Constituents */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                <h3 className="text-lg font-semibold mb-3">Current Constituents ({constituents.length})</h3>
                <p className="text-sm text-gray-500 mb-4">
                    Equal-weight index — each constituent target weight: {constituents.length > 0 ? (100 / constituents.length).toFixed(2) : '—'}%
                </p>

                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                            <tr>
                                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Ticker</th>
                                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Weight</th>
                                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Shares</th>
                                <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase">Currency</th>
                                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Added</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-200">
                            {constituents.map((c) => (
                                <tr key={c.id} className="hover:bg-gray-50">
                                    <td className="px-4 py-3 text-sm font-mono font-bold">{c.ticker}</td>
                                    <td className="px-4 py-3 text-sm">{c.name}</td>
                                    <td className="px-4 py-3 text-sm text-right font-mono">
                                        {(c.weight * 100).toFixed(2)}%
                                    </td>
                                    <td className="px-4 py-3 text-sm text-right font-mono">
                                        {c.shares.toLocaleString()}
                                    </td>
                                    <td className="px-4 py-3 text-sm text-center">{c.currency}</td>
                                    <td className="px-4 py-3 text-sm text-gray-500">{c.added_date}</td>
                                </tr>
                            ))}
                            {constituents.length === 0 && !isLoading && (
                                <tr>
                                    <td colSpan={6} className="px-4 py-12 text-center text-gray-500">
                                        No constituents loaded. Ingest constituents data first.
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    )
}

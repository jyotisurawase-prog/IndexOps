import { useDashboardStore } from '../store/dashboardStore'
import { usePolling } from '../hooks/usePolling'
import IndexLevelChart from '../components/dashboard/IndexLevelChart'
import ValidationStatus from '../components/dashboard/ValidationStatus'
import StatusBadge from '../components/common/StatusBadge'
import { formatNumber, formatPercent, formatDateTime, severityColor } from '../utils/format'
import { POLL_INTERVAL } from '../utils/constants'

export default function DashboardPage() {
    const {
        latestLevel,
        recentLevels,
        activeIncidents,
        recentValidations,
        isLoading,
        fetchDashboardData,
    } = useDashboardStore()

    usePolling(fetchDashboardData, POLL_INTERVAL)

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
                <button
                    onClick={fetchDashboardData}
                    disabled={isLoading}
                    className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 text-sm font-medium"
                >
                    {isLoading ? 'Refreshing...' : 'Refresh'}
                </button>
            </div>

            {/* Summary Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                    <p className="text-sm text-gray-500">Latest PR Level</p>
                    <p className="text-2xl font-bold mt-1">
                        {latestLevel ? formatNumber(latestLevel.level_pr) : '—'}
                    </p>
                    {latestLevel?.daily_return_pr != null && (
                        <p className={`text-sm mt-1 ${latestLevel.daily_return_pr >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                            {latestLevel.daily_return_pr >= 0 ? '▲' : '▼'} {formatPercent(latestLevel.daily_return_pr)}
                        </p>
                    )}
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                    <p className="text-sm text-gray-500">Latest NTR Level</p>
                    <p className="text-2xl font-bold mt-1">
                        {latestLevel ? formatNumber(latestLevel.level_ntr) : '—'}
                    </p>
                    {latestLevel?.daily_return_ntr != null && (
                        <p className={`text-sm mt-1 ${latestLevel.daily_return_ntr >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                            {latestLevel.daily_return_ntr >= 0 ? '▲' : '▼'} {formatPercent(latestLevel.daily_return_ntr)}
                        </p>
                    )}
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                    <p className="text-sm text-gray-500">Publish Status</p>
                    <div className="mt-2">
                        {latestLevel ? (
                            <StatusBadge status={latestLevel.status} />
                        ) : (
                            <span className="text-gray-400">—</span>
                        )}
                    </div>
                    {latestLevel && (
                        <p className="text-xs text-gray-400 mt-2">{latestLevel.date}</p>
                    )}
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                    <p className="text-sm text-gray-500">Active Incidents</p>
                    <p className="text-2xl font-bold mt-1">
                        {activeIncidents.length}
                    </p>
                    {activeIncidents.length > 0 && (
                        <p className="text-sm text-red-600 mt-1">
                            {activeIncidents.filter((i) => i.severity === 'P1').length} P1,{' '}
                            {activeIncidents.filter((i) => i.severity === 'P2').length} P2
                        </p>
                    )}
                </div>
            </div>

            {/* Charts and Details */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Index Chart */}
                <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                    <h3 className="text-lg font-semibold mb-4">Index Level History</h3>
                    <IndexLevelChart data={recentLevels} />
                </div>

                {/* Validation & Incidents Sidebar */}
                <div className="space-y-6">
                    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                        <h3 className="text-lg font-semibold mb-3">Validation Status</h3>
                        <ValidationStatus results={recentValidations} />
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                        <h3 className="text-lg font-semibold mb-3">Active Incidents</h3>
                        {activeIncidents.length === 0 ? (
                            <p className="text-sm text-green-600">No active incidents</p>
                        ) : (
                            <div className="space-y-2">
                                {activeIncidents.slice(0, 5).map((inc) => (
                                    <div key={inc.id} className="flex items-start gap-2 text-sm">
                                        <span className={`inline-flex px-2 py-0.5 rounded text-xs font-medium ${severityColor(inc.severity)}`}>
                                            {inc.severity}
                                        </span>
                                        <div>
                                            <p className="font-medium text-gray-900">INC-{String(inc.id).padStart(3, '0')}</p>
                                            <p className="text-gray-600 truncate" style={{ maxWidth: '200px' }}>
                                                {inc.title}
                                            </p>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}

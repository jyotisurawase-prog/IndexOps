import { useDashboardStore } from '../../store/dashboardStore'

export default function Header() {
    const { latestLevel, activeIncidents } = useDashboardStore()

    return (
        <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
            <div>
                <h2 className="text-lg font-semibold text-gray-800">IndexOps Workbench</h2>
                <p className="text-sm text-gray-500">Index Operations Support System</p>
            </div>

            <div className="flex items-center gap-6">
                {latestLevel && (
                    <div className="text-right">
                        <p className="text-xs text-gray-500">Latest Level (PR)</p>
                        <p className="text-lg font-bold text-gray-900">
                            {latestLevel.level_pr.toLocaleString('en-US', { minimumFractionDigits: 2 })}
                        </p>
                    </div>
                )}

                {activeIncidents.length > 0 && (
                    <div className="flex items-center gap-2 bg-red-50 text-red-700 px-3 py-2 rounded-lg">
                        <span className="text-sm font-medium">
                            {activeIncidents.length} Active Incident{activeIncidents.length > 1 ? 's' : ''}
                        </span>
                    </div>
                )}

                <div className="w-8 h-8 bg-primary-600 text-white rounded-full flex items-center justify-center text-sm font-bold">
                    IO
                </div>
            </div>
        </header>
    )
}

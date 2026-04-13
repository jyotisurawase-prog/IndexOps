import { useEffect, useState } from 'react'
import { useIncidentStore } from '../store/incidentStore'
import StatusBadge from '../components/common/StatusBadge'
import { formatDateTime, severityColor } from '../utils/format'

export default function IncidentsPage() {
    const { incidents, isLoading, fetchIncidents, addIncident, editIncident } = useIncidentStore()
    const [showCreate, setShowCreate] = useState(false)
    const [filterStatus, setFilterStatus] = useState<string>('')
    const [newIncident, setNewIncident] = useState({
        severity: 'P3',
        title: '',
        description: '',
    })

    useEffect(() => {
        fetchIncidents(filterStatus ? { status: filterStatus } : undefined)
    }, [filterStatus, fetchIncidents])

    const handleCreate = async () => {
        if (!newIncident.title) return
        await addIncident(newIncident)
        setNewIncident({ severity: 'P3', title: '', description: '' })
        setShowCreate(false)
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-900">Incidents</h1>
                <div className="flex items-center gap-3">
                    <select
                        value={filterStatus}
                        onChange={(e) => setFilterStatus(e.target.value)}
                        className="border border-gray-300 rounded-lg px-3 py-2 text-sm"
                    >
                        <option value="">All Statuses</option>
                        <option value="OPEN">Open</option>
                        <option value="INVESTIGATING">Investigating</option>
                        <option value="RESOLVED">Resolved</option>
                        <option value="CLOSED">Closed</option>
                    </select>
                    <button
                        onClick={() => setShowCreate(!showCreate)}
                        className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium"
                    >
                        New Incident
                    </button>
                </div>
            </div>

            {/* Create Form */}
            {showCreate && (
                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5 space-y-4">
                    <h3 className="text-lg font-semibold">Create Incident</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Severity</label>
                            <select
                                value={newIncident.severity}
                                onChange={(e) => setNewIncident({ ...newIncident, severity: e.target.value })}
                                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
                            >
                                <option value="P1">P1 - Critical</option>
                                <option value="P2">P2 - Major</option>
                                <option value="P3">P3 - Moderate</option>
                                <option value="P4">P4 - Low</option>
                            </select>
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                            <input
                                type="text"
                                value={newIncident.title}
                                onChange={(e) => setNewIncident({ ...newIncident, title: e.target.value })}
                                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
                                placeholder="Brief incident title..."
                            />
                        </div>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                        <textarea
                            value={newIncident.description}
                            onChange={(e) => setNewIncident({ ...newIncident, description: e.target.value })}
                            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
                            rows={3}
                            placeholder="Describe the incident..."
                        />
                    </div>
                    <div className="flex gap-3">
                        <button
                            onClick={handleCreate}
                            disabled={!newIncident.title}
                            className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 text-sm"
                        >
                            Create
                        </button>
                        <button
                            onClick={() => setShowCreate(false)}
                            className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 text-sm"
                        >
                            Cancel
                        </button>
                    </div>
                </div>
            )}

            {/* Incidents List */}
            <div className="space-y-3">
                {incidents.map((inc) => (
                    <div key={inc.id} className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
                        <div className="flex items-start justify-between">
                            <div className="flex items-start gap-3">
                                <span className={`inline-flex px-2.5 py-1 rounded text-xs font-bold ${severityColor(inc.severity)}`}>
                                    {inc.severity}
                                </span>
                                <div>
                                    <p className="font-semibold text-gray-900">
                                        INC-{String(inc.id).padStart(3, '0')}: {inc.title}
                                    </p>
                                    {inc.description && (
                                        <p className="text-sm text-gray-600 mt-1">{inc.description}</p>
                                    )}
                                    <div className="flex items-center gap-4 mt-2 text-xs text-gray-500">
                                        <span>Created: {formatDateTime(inc.created_at)}</span>
                                        <span>By: {inc.created_by}</span>
                                        {inc.end_time && <span>Resolved: {formatDateTime(inc.end_time)}</span>}
                                    </div>
                                </div>
                            </div>

                            <div className="flex items-center gap-2">
                                <StatusBadge status={inc.status} />
                                {inc.status === 'OPEN' && (
                                    <button
                                        onClick={() => editIncident(inc.id, { status: 'INVESTIGATING' })}
                                        className="px-3 py-1 text-xs bg-yellow-100 text-yellow-800 rounded hover:bg-yellow-200"
                                    >
                                        Investigate
                                    </button>
                                )}
                                {inc.status === 'INVESTIGATING' && (
                                    <button
                                        onClick={() => editIncident(inc.id, { status: 'RESOLVED', resolution: 'Issue resolved' })}
                                        className="px-3 py-1 text-xs bg-green-100 text-green-800 rounded hover:bg-green-200"
                                    >
                                        Resolve
                                    </button>
                                )}
                            </div>
                        </div>

                        {(inc.suspected_cause || inc.mitigation || inc.resolution) && (
                            <div className="mt-3 pt-3 border-t border-gray-100 grid grid-cols-1 md:grid-cols-3 gap-3 text-sm">
                                {inc.suspected_cause && (
                                    <div>
                                        <p className="font-medium text-gray-500 text-xs">Suspected Cause</p>
                                        <p className="text-gray-700">{inc.suspected_cause}</p>
                                    </div>
                                )}
                                {inc.mitigation && (
                                    <div>
                                        <p className="font-medium text-gray-500 text-xs">Mitigation</p>
                                        <p className="text-gray-700">{inc.mitigation}</p>
                                    </div>
                                )}
                                {inc.resolution && (
                                    <div>
                                        <p className="font-medium text-gray-500 text-xs">Resolution</p>
                                        <p className="text-gray-700">{inc.resolution}</p>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                ))}

                {incidents.length === 0 && !isLoading && (
                    <div className="text-center py-12 text-gray-500">
                        No incidents found. System operating normally.
                    </div>
                )}
            </div>
        </div>
    )
}

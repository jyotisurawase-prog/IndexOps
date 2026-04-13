import type { ValidationResult } from '../../types'
import StatusBadge from '../common/StatusBadge'

interface ValidationStatusProps {
    results: ValidationResult[]
}

export default function ValidationStatus({ results }: ValidationStatusProps) {
    const failed = results.filter((r) => r.status === 'FAIL')
    const warnings = results.filter((r) => r.status === 'WARN')

    if (results.length === 0) {
        return (
            <div className="text-sm text-gray-500">No validation results</div>
        )
    }

    return (
        <div className="space-y-2">
            {failed.length > 0 && (
                <div className="space-y-1">
                    <p className="text-sm font-medium text-red-600">
                        {failed.length} Failed Validation{failed.length > 1 ? 's' : ''}
                    </p>
                    {failed.map((f) => (
                        <div key={f.id} className="flex items-center gap-2 text-sm">
                            <StatusBadge status={f.status} />
                            <span className="text-gray-700">{f.rule_name}</span>
                            {f.affected_ticker && (
                                <span className="text-gray-500">({f.affected_ticker})</span>
                            )}
                        </div>
                    ))}
                </div>
            )}

            {warnings.length > 0 && (
                <div className="space-y-1">
                    <p className="text-sm font-medium text-yellow-600">
                        {warnings.length} Warning{warnings.length > 1 ? 's' : ''}
                    </p>
                    {warnings.slice(0, 3).map((w) => (
                        <div key={w.id} className="flex items-center gap-2 text-sm">
                            <StatusBadge status={w.status} />
                            <span className="text-gray-700">{w.rule_name}</span>
                        </div>
                    ))}
                </div>
            )}

            {failed.length === 0 && warnings.length === 0 && (
                <p className="text-sm text-green-600 font-medium">All validations passed</p>
            )}
        </div>
    )
}

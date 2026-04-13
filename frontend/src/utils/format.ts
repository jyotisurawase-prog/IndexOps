export function formatNumber(value: number, decimals = 2): string {
    return value.toLocaleString('en-US', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals,
    })
}

export function formatPercent(value: number): string {
    return `${(value * 100).toFixed(4)}%`
}

export function formatDate(dateStr: string): string {
    return new Date(dateStr).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
    })
}

export function formatDateTime(dateStr: string): string {
    return new Date(dateStr).toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
    })
}

export function severityColor(severity: string): string {
    switch (severity) {
        case 'P1': return 'bg-red-100 text-red-800'
        case 'P2': return 'bg-orange-100 text-orange-800'
        case 'P3': return 'bg-yellow-100 text-yellow-800'
        case 'P4': return 'bg-blue-100 text-blue-800'
        default: return 'bg-gray-100 text-gray-800'
    }
}

export function statusColor(status: string): string {
    switch (status) {
        case 'PASS':
        case 'APPROVED':
        case 'FINAL':
        case 'RESOLVED':
        case 'CLOSED':
            return 'bg-green-100 text-green-800'
        case 'FAIL':
        case 'BLOCKED':
            return 'bg-red-100 text-red-800'
        case 'WARN':
        case 'REVIEW_REQUIRED':
        case 'INVESTIGATING':
            return 'bg-yellow-100 text-yellow-800'
        case 'OPEN':
        case 'CANDIDATE':
            return 'bg-blue-100 text-blue-800'
        default:
            return 'bg-gray-100 text-gray-800'
    }
}

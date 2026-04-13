// Domain types matching backend Pydantic schemas

export interface IndexLevel {
    id: number
    index_name: string
    date: string
    level_pr: number
    level_ntr: number
    daily_return_pr: number | null
    daily_return_ntr: number | null
    divisor: number
    status: string
    calculated_at: string
    published_at: string | null
}

export interface Price {
    id: number
    ticker: string
    date: string
    open: number | null
    high: number | null
    low: number | null
    close: number
    volume: number | null
    source: string
    ingested_at: string
    is_stale: boolean
}

export interface Constituent {
    id: number
    ticker: string
    name: string
    weight: number
    shares: number
    currency: string
    active: boolean
    added_date: string
    removed_date: string | null
}

export interface ValidationResult {
    id: number
    index_level_id: number
    rule_name: string
    status: 'PASS' | 'FAIL' | 'WARN'
    message: string
    affected_ticker: string | null
    checked_at: string
}

export interface Incident {
    id: number
    severity: string
    status: string
    title: string
    description: string | null
    start_time: string
    end_time: string | null
    impact: string | null
    suspected_cause: string | null
    mitigation: string | null
    resolution: string | null
    rca_notes: string | null
    created_by: string
    created_at: string
    updated_at: string
}

export interface PublishDecision {
    id: number
    index_level_id: number
    decision: string
    reason: string | null
    decided_by: string
    decided_at: string
}

export interface ValidationRunResponse {
    message: string
    total_rules: number
    passed: number
    failed: number
    warnings: number
    results: ValidationResult[]
}

export interface PriceIngestResponse {
    message: string
    records_inserted: number
    errors: string[]
}

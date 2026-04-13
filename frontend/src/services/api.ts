import axios from 'axios'
import type {
    IndexLevel,
    Price,
    Constituent,
    ValidationResult,
    ValidationRunResponse,
    Incident,
    PublishDecision,
    PriceIngestResponse,
} from '../types'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const api = axios.create({
    baseURL: API_URL,
    headers: { 'Content-Type': 'application/json' },
})

// Health
export const checkHealth = () => api.get('/health')

// Prices
export const getPrices = (params?: { ticker?: string; date?: string }) =>
    api.get<Price[]>('/prices/', { params })

export const ingestPrices = (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post<PriceIngestResponse>('/prices/ingest', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    })
}

// Indices
export const getIndexLevels = (params?: { index_name?: string; from?: string; to?: string }) =>
    api.get<IndexLevel[]>('/indices/levels', { params })

export const getLatestIndex = (indexName = 'INDEXOPS-EW') =>
    api.get<IndexLevel | null>('/indices/latest', { params: { index_name: indexName } })

export const calculateIndex = (date: string, indexName = 'INDEXOPS-EW') =>
    api.post('/indices/calculate', { date, index_name: indexName })

// Constituents
export const getConstituents = (activeOnly = true) =>
    api.get<Constituent[]>('/constituents/', { params: { active_only: activeOnly } })

// Validation
export const runValidation = (date: string) =>
    api.post<ValidationRunResponse>('/validation/run', null, { params: { date } })

export const getValidationResults = (params?: { date?: string; status?: string }) =>
    api.get<ValidationResult[]>('/validation/results', { params })

// Incidents
export const getIncidents = (params?: { status?: string; severity?: string }) =>
    api.get<Incident[]>('/incidents/', { params })

export const getIncident = (id: number) =>
    api.get<Incident>(`/incidents/${id}`)

export const createIncident = (data: {
    severity: string
    title: string
    description?: string
    impact?: string
    suspected_cause?: string
}) => api.post<Incident>('/incidents/', data)

export const updateIncident = (id: number, data: Partial<Incident>) =>
    api.patch<Incident>(`/incidents/${id}`, data)

// Publish
export const evaluatePublish = (date: string) =>
    api.post<PublishDecision>('/publish/evaluate', null, { params: { date } })

export const approvePublish = (date: string, approvedBy = 'admin') =>
    api.post<PublishDecision>('/publish/approve', null, { params: { date, approved_by: approvedBy } })

export const getPublishDecisions = () =>
    api.get<PublishDecision[]>('/publish/decisions')

export default api

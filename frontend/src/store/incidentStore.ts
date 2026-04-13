import { create } from 'zustand'
import type { Incident } from '../types'
import { getIncidents, createIncident, updateIncident } from '../services/api'

interface IncidentState {
    incidents: Incident[]
    isLoading: boolean
    error: string | null
    fetchIncidents: (params?: { status?: string; severity?: string }) => Promise<void>
    addIncident: (data: { severity: string; title: string; description?: string }) => Promise<void>
    editIncident: (id: number, data: Partial<Incident>) => Promise<void>
}

export const useIncidentStore = create<IncidentState>((set) => ({
    incidents: [],
    isLoading: false,
    error: null,

    fetchIncidents: async (params) => {
        set({ isLoading: true, error: null })
        try {
            const res = await getIncidents(params)
            set({ incidents: res.data, isLoading: false })
        } catch {
            set({ error: 'Failed to fetch incidents', isLoading: false })
        }
    },

    addIncident: async (data) => {
        try {
            await createIncident(data)
            const res = await getIncidents()
            set({ incidents: res.data })
        } catch {
            set({ error: 'Failed to create incident' })
        }
    },

    editIncident: async (id, data) => {
        try {
            await updateIncident(id, data)
            const res = await getIncidents()
            set({ incidents: res.data })
        } catch {
            set({ error: 'Failed to update incident' })
        }
    },
}))

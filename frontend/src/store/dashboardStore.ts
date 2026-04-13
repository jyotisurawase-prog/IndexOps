import { create } from 'zustand'
import type { IndexLevel, Incident, ValidationResult } from '../types'
import { getLatestIndex, getIndexLevels, getIncidents, getValidationResults } from '../services/api'

interface DashboardState {
    latestLevel: IndexLevel | null
    recentLevels: IndexLevel[]
    activeIncidents: Incident[]
    recentValidations: ValidationResult[]
    isLoading: boolean
    error: string | null
    fetchDashboardData: () => Promise<void>
}

export const useDashboardStore = create<DashboardState>((set) => ({
    latestLevel: null,
    recentLevels: [],
    activeIncidents: [],
    recentValidations: [],
    isLoading: false,
    error: null,

    fetchDashboardData: async () => {
        set({ isLoading: true, error: null })
        try {
            const [latestRes, levelsRes, incidentsRes, validationsRes] = await Promise.all([
                getLatestIndex().catch(() => ({ data: null })),
                getIndexLevels().catch(() => ({ data: [] })),
                getIncidents({ status: 'OPEN' }).catch(() => ({ data: [] })),
                getValidationResults({ status: 'FAIL' }).catch(() => ({ data: [] })),
            ])

            set({
                latestLevel: latestRes.data,
                recentLevels: levelsRes.data,
                activeIncidents: incidentsRes.data,
                recentValidations: validationsRes.data,
                isLoading: false,
            })
        } catch (err) {
            set({ error: 'Failed to fetch dashboard data', isLoading: false })
        }
    },
}))

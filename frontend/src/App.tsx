import { Routes, Route } from 'react-router-dom'
import MainLayout from './components/layout/MainLayout'
import DashboardPage from './pages/DashboardPage'
import IndicesPage from './pages/IndicesPage'
import IncidentsPage from './pages/IncidentsPage'
import ValidationPage from './pages/ValidationPage'
import RebalancePage from './pages/RebalancePage'

function App() {
    return (
        <MainLayout>
            <Routes>
                <Route path="/" element={<DashboardPage />} />
                <Route path="/indices" element={<IndicesPage />} />
                <Route path="/incidents" element={<IncidentsPage />} />
                <Route path="/validation" element={<ValidationPage />} />
                <Route path="/rebalance" element={<RebalancePage />} />
            </Routes>
        </MainLayout>
    )
}

export default App

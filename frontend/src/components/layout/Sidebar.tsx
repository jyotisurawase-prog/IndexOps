import { NavLink } from 'react-router-dom'

const navItems = [
    { path: '/', label: 'Dashboard', icon: '📊' },
    { path: '/indices', label: 'Index Levels', icon: '📈' },
    { path: '/validation', label: 'Validation', icon: '✅' },
    { path: '/incidents', label: 'Incidents', icon: '🚨' },
    { path: '/rebalance', label: 'Rebalance', icon: '⚖️' },
]

export default function Sidebar() {
    return (
        <aside className="w-64 bg-gray-900 text-white min-h-screen flex flex-col">
            <div className="p-6 border-b border-gray-700">
                <h1 className="text-xl font-bold">IndexOps</h1>
                <p className="text-gray-400 text-sm">Workbench</p>
            </div>

            <nav className="flex-1 p-4 space-y-1">
                {navItems.map((item) => (
                    <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) =>
                            `flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-colors ${isActive
                                ? 'bg-primary-600 text-white'
                                : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                            }`
                        }
                    >
                        <span>{item.icon}</span>
                        <span>{item.label}</span>
                    </NavLink>
                ))}
            </nav>

            <div className="p-4 border-t border-gray-700 text-xs text-gray-500">
                IndexOps Workbench v0.1.0
            </div>
        </aside>
    )
}

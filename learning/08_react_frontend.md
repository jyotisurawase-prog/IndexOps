# ⚛️ React Frontend — Building the Dashboard

> **Goal:** Understand how the React frontend is built, how data flows, and why we chose each technology.

---

## 📚 What Does the Frontend Do?

```
  The frontend is what users SEE and INTERACT with.

  ┌────────────────────────────────────────────────────────┐
  │  🖥️ Browser Window                                     │
  │  ┌─────────┬──────────────────────────────────────┐   │
  │  │         │  📊 Dashboard                         │   │
  │  │ Sidebar │  ┌────────┐ ┌────────┐ ┌────────┐   │   │
  │  │         │  │PR Level│ │NTR     │ │Active  │   │   │
  │  │ 📊 Dash │  │1010.65 │ │1011.00 │ │Incidents│  │   │
  │  │ 📈 Index│  └────────┘ └────────┘ │   0    │   │   │
  │  │ ✅ Valid │  ┌──────────────────────┘────────┘   │   │
  │  │ 🚨 Incid│  │  📈 Index Level Chart             │   │
  │  │ ⚖️ Rebal│  │  ╱╲  ╱╲╱╲  ╱╲                    │   │
  │  │         │  │ ╱  ╲╱    ╲╱  ╲                    │   │
  │  │         │  └────────────────────────────────────│   │
  │  └─────────┴──────────────────────────────────────┘   │
  │                                                        │
  └────────────────────────────────────────────────────────┘

  The frontend:
  1. Sends requests to the backend API (FastAPI)
  2. Receives data (JSON)
  3. Displays it beautifully
  4. Lets users take actions (calculate, create incidents, etc.)
```

---

## 🧩 Our Tech Stack — Why Each Tool?

```
  ┌─────────────────────────────────────────────────────────────┐
  │  Technology      │ What It Does        │ Why We Chose It    │
  ├──────────────────┼─────────────────────┼────────────────────┤
  │  React 18        │ Build UI components │ Most popular,      │
  │                  │                     │ huge community     │
  │                  │                     │                    │
  │  TypeScript      │ Type safety         │ Catches bugs       │
  │                  │ (like Python hints) │ before they happen │
  │                  │                     │                    │
  │  Vite            │ Dev server & build  │ Super fast!        │
  │                  │ tool                │ 10x faster than    │
  │                  │                     │ older tools        │
  │                  │                     │                    │
  │  Tailwind CSS    │ Styling             │ Write CSS in HTML  │
  │                  │                     │ No separate files  │
  │                  │                     │                    │
  │  Zustand         │ State management    │ Simple! Way easier │
  │                  │                     │ than Redux         │
  │                  │                     │                    │
  │  Recharts        │ Charts & graphs     │ Made for React,    │
  │                  │                     │ easy line charts   │
  │                  │                     │                    │
  │  Axios           │ HTTP requests       │ Better error       │
  │                  │ (talk to backend)   │ handling than fetch│
  │                  │                     │                    │
  │  React Router    │ Page navigation     │ Standard for React │
  │                  │ (URL → component)   │ single-page apps   │
  └──────────────────┴─────────────────────┴────────────────────┘
```

---

## 🏗️ Project Structure — The File Map

```
  frontend/src/
  │
  ├── main.tsx                  ← 🚀 Entry point (starts the app)
  ├── App.tsx                   ← 🗺️ Route definitions (URL → page)
  │
  ├── components/               ← 🧩 Reusable UI pieces
  │   ├── layout/
  │   │   ├── MainLayout.tsx    ← Page wrapper (sidebar + header + content)
  │   │   ├── Sidebar.tsx       ← Left navigation menu
  │   │   └── Header.tsx        ← Top bar with latest index level
  │   │
  │   ├── common/
  │   │   ├── StatusBadge.tsx   ← Colored status labels (PASS, FAIL, etc.)
  │   │   └── DataTable.tsx     ← Reusable table component
  │   │
  │   └── dashboard/
  │       ├── IndexLevelChart.tsx ← Line chart (PR + NTR over time)
  │       └── ValidationStatus.tsx ← Shows pass/fail/warn summary
  │
  ├── pages/                    ← 📄 Full page components
  │   ├── DashboardPage.tsx     ← Main overview with cards + charts
  │   ├── IndicesPage.tsx       ← Index levels table + calculate button
  │   ├── IncidentsPage.tsx     ← Incident list + create form
  │   ├── ValidationPage.tsx    ← Validation results + run button
  │   └── RebalancePage.tsx     ← Current constituents table
  │
  ├── services/
  │   └── api.ts                ← 📡 API client (all HTTP calls)
  │
  ├── store/
  │   ├── dashboardStore.ts     ← 🗃️ Dashboard data state (Zustand)
  │   └── incidentStore.ts      ← 🗃️ Incident data state (Zustand)
  │
  ├── hooks/
  │   └── usePolling.ts         ← 🔄 Auto-refresh every 30 seconds
  │
  ├── types/
  │   └── index.ts              ← 📝 TypeScript type definitions
  │
  └── utils/
      ├── format.ts             ← 🎨 Format numbers, dates, colors
      └── constants.ts          ← 📌 API URL, poll interval
```

---

## 📦 Key Concept: Components

```
  A component is a REUSABLE piece of UI:

  ┌──────────────────────────────────────────────────────────┐
  │  Just like LEGO bricks:                                  │
  │                                                          │
  │  StatusBadge component:                                  │
  │  ┌───────────┐  ┌───────────┐  ┌───────────┐           │
  │  │  ✅ PASS  │  │  ❌ FAIL  │  │  ⚠️ WARN  │           │
  │  └───────────┘  └───────────┘  └───────────┘           │
  │                                                          │
  │  Same component, different data = different appearance!  │
  │                                                          │
  │  Code:                                                   │
  │  ┌─────────────────────────────────────────────────┐    │
  │  │ function StatusBadge({ status }) {               │    │
  │  │   const color = statusColor(status)              │    │
  │  │   return <span className={color}>{status}</span> │    │
  │  │ }                                                │    │
  │  └─────────────────────────────────────────────────┘    │
  │                                                          │
  │  Usage:                                                  │
  │  <StatusBadge status="PASS" />  → green badge            │
  │  <StatusBadge status="FAIL" />  → red badge              │
  │  <StatusBadge status="WARN" />  → yellow badge           │
  └──────────────────────────────────────────────────────────┘
```

---

## 🧠 Key Concept: Component Hierarchy

```
  Components are nested like Russian dolls:

  App.tsx (top level)
    └── MainLayout (sidebar + header + content area)
          ├── Sidebar (navigation links)
          ├── Header (logo + latest index level)
          │
          └── [Content — one of these pages]:
                │
                ├── DashboardPage
                │     ├── Summary Cards (4 stat boxes)
                │     ├── IndexLevelChart (Recharts line chart)
                │     ├── ValidationStatus (pass/fail summary)
                │     └── Active Incidents list
                │
                ├── IndicesPage
                │     ├── Calculate Panel (date input + button)
                │     └── Levels Table (all calculated levels)
                │
                ├── IncidentsPage
                │     ├── Filter dropdown
                │     ├── Create Form (when "New" clicked)
                │     └── Incident Cards (list)
                │
                ├── ValidationPage
                │     ├── Run Validation Panel
                │     └── Results Table
                │
                └── RebalancePage
                      └── Constituents Table
```

---

## 🗺️ How Routing Works

```
  React Router maps URLs to page components:

  URL Path            →    Component Rendered
  ─────────────────────────────────────────────
  /                   →    DashboardPage
  /indices            →    IndicesPage
  /validation         →    ValidationPage
  /incidents          →    IncidentsPage
  /rebalance          →    RebalancePage

  When you click "Incidents" in the sidebar:
  1. Browser URL changes to /incidents
  2. React Router sees the new URL
  3. It renders IncidentsPage inside MainLayout
  4. No page reload! (Single Page Application)

  ┌──────────────────────────────────────────────┐
  │  Code in App.tsx:                            │
  │                                              │
  │  <Routes>                                    │
  │    <Route path="/" element={<Dashboard />} />│
  │    <Route path="/indices" element={...} />   │
  │    <Route path="/incidents" element={...} /> │
  │  </Routes>                                   │
  └──────────────────────────────────────────────┘
```

---

## 🗃️ State Management with Zustand

```
  Problem: Multiple components need the SAME data.

  ┌─────────────────────────────────────────────────────────────┐
  │  Header shows latest index level                            │
  │  Dashboard shows latest index level                         │
  │  Both need the SAME data!                                   │
  │                                                             │
  │  Without state management:                                  │
  │  Each component fetches separately = 2 API calls 😢        │
  │                                                             │
  │  With Zustand:                                              │
  │  ONE shared store fetches ONCE, both read from it 😊       │
  └─────────────────────────────────────────────────────────────┘

  ┌──────────────────────────────────────────────────┐
  │                                                  │
  │           ┌───────────────────┐                  │
  │           │  Zustand Store    │                  │
  │           │                   │                  │
  │           │  latestLevel: ... │                  │
  │           │  incidents: [..]  │                  │
  │           │  isLoading: false │                  │
  │           │                   │                  │
  │           │  fetchData()      │                  │
  │           └───────┬───────────┘                  │
  │                   │                              │
  │          ┌────────┼────────┐                     │
  │          │        │        │                     │
  │          ▼        ▼        ▼                     │
  │     ┌────────┐ ┌────┐ ┌───────┐                 │
  │     │ Header │ │Dash│ │Sidebar│                  │
  │     │        │ │    │ │       │                  │
  │     │"1010"  │ │"📊"│ │"0 inc"│                  │
  │     └────────┘ └────┘ └───────┘                  │
  │                                                  │
  │  All components read from the SAME store.        │
  │  When data updates, ALL components re-render.    │
  │                                                  │
  └──────────────────────────────────────────────────┘

  Code example:
  ┌─────────────────────────────────────────────────┐
  │ // Create store                                  │
  │ const useDashboardStore = create((set) => ({     │
  │   latestLevel: null,                             │
  │   isLoading: false,                              │
  │                                                  │
  │   fetchData: async () => {                       │
  │     set({ isLoading: true })                     │
  │     const data = await api.getLatestIndex()      │
  │     set({ latestLevel: data, isLoading: false }) │
  │   }                                              │
  │ }))                                              │
  │                                                  │
  │ // Use in any component                          │
  │ function Header() {                              │
  │   const { latestLevel } = useDashboardStore()    │
  │   return <p>{latestLevel?.level_pr}</p>          │
  │ }                                                │
  └─────────────────────────────────────────────────┘
```

---

## 🎨 Styling with Tailwind CSS

```
  Instead of writing CSS in separate files,
  you write utility classes directly in HTML/JSX:

  ┌─────────────────────────────────────────────────────────────┐
  │  TRADITIONAL CSS:                                           │
  │                                                             │
  │  styles.css:                                                │
  │  .card {                                                    │
  │    background: white;                                       │
  │    border-radius: 12px;                                     │
  │    padding: 20px;                                           │
  │    box-shadow: 0 1px 3px rgba(0,0,0,0.1);                 │
  │  }                                                          │
  │                                                             │
  │  component.tsx:                                             │
  │  <div className="card">content</div>                       │
  ├─────────────────────────────────────────────────────────────┤
  │  TAILWIND CSS (what we use):                                │
  │                                                             │
  │  No CSS file needed!                                        │
  │                                                             │
  │  component.tsx:                                             │
  │  <div className="bg-white rounded-xl p-5 shadow-sm">      │
  │    content                                                  │
  │  </div>                                                     │
  │                                                             │
  │  Each class = one style:                                    │
  │  bg-white    → background: white                            │
  │  rounded-xl  → border-radius: 12px                          │
  │  p-5         → padding: 20px                                │
  │  shadow-sm   → subtle box shadow                            │
  └─────────────────────────────────────────────────────────────┘

  You learn the class names and can style ANYTHING
  without ever writing a .css file!
```

---

## 🔄 Auto-Refresh with usePolling

```
  The dashboard refreshes every 30 seconds automatically:

  ┌──────────────────────────────────────────────────┐
  │                                                  │
  │  0 sec:  Fetch data ───► Show on screen         │
  │  ...                                             │
  │  30 sec: Fetch again ──► Update screen           │
  │  ...                                             │
  │  60 sec: Fetch again ──► Update screen           │
  │  ...                                             │
  │  (continues until user leaves the page)          │
  │                                                  │
  │  Code:                                           │
  │  usePolling(fetchDashboardData, 30000)           │
  │                                                  │
  │  This means: "Call fetchDashboardData every       │
  │  30,000 milliseconds (30 seconds)"               │
  │                                                  │
  └──────────────────────────────────────────────────┘
```

---

## 📡 API Service — Talking to the Backend

```
  All API calls are in ONE file: services/api.ts

  ┌────────────────────────────────────────────────────────────┐
  │                                                            │
  │  Frontend Component                       Backend API      │
  │  ┌──────────────────┐                  ┌──────────────┐   │
  │  │ DashboardPage    │                  │ FastAPI       │   │
  │  │                  │  getIndexLevels() │              │   │
  │  │ "Show me the     │ ───────────────► │ GET /indices/ │   │
  │  │  index chart"    │                  │ levels       │   │
  │  │                  │ ◄─────────────── │              │   │
  │  │                  │  JSON response   │              │   │
  │  └──────────────────┘                  └──────────────┘   │
  │                                                            │
  │  services/api.ts:                                          │
  │  ┌──────────────────────────────────────────────────────┐ │
  │  │ const api = axios.create({                           │ │
  │  │   baseURL: 'http://localhost:8000/api/v1'            │ │
  │  │ })                                                   │ │
  │  │                                                      │ │
  │  │ export const getIndexLevels = () =>                  │ │
  │  │   api.get('/indices/levels')                         │ │
  │  │                                                      │ │
  │  │ export const calculateIndex = (date) =>              │ │
  │  │   api.post('/indices/calculate', { date })           │ │
  │  └──────────────────────────────────────────────────────┘ │
  │                                                            │
  │  Every API call is a simple one-liner.                     │
  │  Components just call these functions.                     │
  └────────────────────────────────────────────────────────────┘
```

---

## ❓ Interview Practice Questions

1. **"Why Zustand over Redux?"**
   > *Zustand is much simpler — no boilerplate (actions, reducers, dispatchers), less code, easier to learn. Redux is powerful but overkill for our use case. Zustand stores are just functions with useState-like API. For a project this size with 2 stores, Zustand is the right fit.*

2. **"How do you handle API errors in the frontend?"**
   > *Each API call is wrapped in try/catch. On failure, we set an error state in the Zustand store ("Failed to fetch data") which the UI displays. We also use .catch() in Promise.all for dashboard data so one failed call doesn't break the whole page. The store's isLoading flag prevents double-clicks.*

3. **"Explain your component hierarchy."**
   > *App → MainLayout (Sidebar + Header + content) → Pages (Dashboard, Indices, etc.) → Feature components (charts, tables) → Common components (StatusBadge, DataTable). Each level gets more specific. Common components are reused everywhere.*

---

← [07 — FastAPI Architecture](./07_fastapi_architecture.md) | **Next:** [09 — Database Design](./09_database_design.md) →

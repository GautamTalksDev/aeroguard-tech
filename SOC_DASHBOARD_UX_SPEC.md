# AeroGuard SOC Dashboard - UI/UX Specification

**Version:** 1.0  
**Date:** 2026-01-25  
**Status:** Specification (Not Implemented)

---

## Table of Contents

1. [Screen Map (Routes)](#screen-map-routes)
2. [Component Hierarchy](#component-hierarchy)
3. [Data Contracts](#data-contracts)
4. [Acceptance Criteria](#acceptance-criteria)
5. [Current UI Issues](#current-ui-issues)

---

## 1. Screen Map (Routes)

### Primary Routes

| Route | Component | Purpose | Auth Required |
|-------|-----------|---------|---------------|
| `/` | `SOCDashboard` | Main SOC/Triage console | No |
| `/internal/engine-console` | `EngineConsole` | Internal decision analysis tool | No |
| `/incidents/:id` | `IncidentDetailView` | Full-screen incident detail (NEW) | No |
| `/analytics` | `AnalyticsDashboard` | Metrics and trends (NEW) | No |
| `/audit` | `AuditTrailView` | Audit log viewer (NEW) | No |
| `/settings` | `SettingsView` | System configuration (NEW) | No |

### Route Structure

```
/ (SOCDashboard)
├── /internal/engine-console (EngineConsole)
├── /incidents/:id (IncidentDetailView) [NEW]
├── /analytics (AnalyticsDashboard) [NEW]
├── /audit (AuditTrailView) [NEW]
└── /settings (SettingsView) [NEW]
```

### Navigation Flow

```
SOCDashboard (Main)
  ├─> Click Incident → IncidentDetailPanel (Sidebar) OR /incidents/:id (Full Page)
  ├─> Click "Engine Console" → /internal/engine-console
  ├─> Click "Analytics" → /analytics [NEW]
  ├─> Click "Audit Trail" → /audit [NEW]
  └─> Click "Settings" → /settings [NEW]
```

---

## 2. Component Hierarchy

### 2.1 SOCDashboard (Main Component)

```
SOCDashboard
├── TopBar
│   ├── Title
│   ├── WebSocketStatusIndicator
│   ├── ModeToggle (Seed/Live)
│   ├── BlinkButtons (Donate Mission, Approve Freeze)
│   └── NavigationLinks (Engine Console, Analytics, Audit, Settings)
├── FallbackBanner (API offline warning)
└── DashboardGrid (3-column layout)
    ├── IncidentFeed (Left: 30%)
    │   ├── FilterBar
    │   │   ├── SeverityFilter
    │   │   ├── StatusFilter
    │   │   └── SortControls
    │   ├── IncidentList
    │   │   └── IncidentCard[] (clickable)
    │   └── PaginationControls
    ├── IncidentMap (Center: 40%)
    │   ├── MapCanvas (SVG/Canvas)
    │   ├── IncidentPins[]
    │   ├── MapControls (Zoom, Pan, Fit Bounds)
    │   └── MapLegend
    └── IncidentDetailPanel (Right: 30%)
        ├── IncidentHeader
        ├── IncidentMetadata
        ├── SystemRecommendation
        ├── GatedActions
        ├── DecisionLogViewer
        ├── EvidenceGallery
        ├── SimilarIncidents
        └── ActivityTimeline
```

### 2.2 IncidentDetailPanel (Right Sidebar)

```
IncidentDetailPanel
├── Header
│   ├── IncidentTitle
│   ├── StatusBadge
│   ├── SeverityBadge
│   └── PriorityScore
├── Tabs
│   ├── OverviewTab
│   │   ├── Description
│   │   ├── Location
│   │   ├── Metadata (created_at, updated_at)
│   │   └── KeySignals
│   ├── AnalysisTab
│   │   ├── SystemRecommendation
│   │   ├── DecisionBundle
│   │   ├── ConsensusVotes
│   │   └── ConfidenceMetrics
│   ├── ActionsTab
│   │   ├── GatedActions
│   │   ├── ActionHistory
│   │   └── BadgeRequirements
│   ├── EvidenceTab
│   │   ├── EvidenceGallery
│   │   ├── EvidenceUpload
│   │   └── MissingEvidenceList
│   ├── LogsTab
│   │   ├── DecisionLogViewer
│   │   ├── ActivityTimeline
│   │   └── AuditTrail
│   └── SimilarTab
│       ├── SimilarIncidentsList
│       └── SimilarityExplanations
└── Footer
    ├── QuickActions (Request Evidence, Dispatch, Freeze)
    └── ViewFullPageLink
```

### 2.3 IncidentFeed (Left Panel)

```
IncidentFeed
├── FilterBar
│   ├── SearchInput
│   ├── SeverityFilter (Multi-select: low, medium, high, critical)
│   ├── StatusFilter (Multi-select: new, triaging, dispatched, resolved, flagged)
│   └── SortDropdown (priority_score, confidence, created_at)
├── StatsBar
│   ├── TotalCount
│   ├── NewCount
│   ├── HighPriorityCount
│   └── RefreshButton
├── IncidentList
│   └── IncidentCard[]
│       ├── PriorityIndicator
│       ├── Title
│       ├── SeverityBadge
│       ├── StatusBadge
│       ├── ConfidenceScore
│       ├── LocationPreview
│       └── Timestamp
└── PaginationControls
    ├── PageInfo
    ├── PreviousButton
    ├── NextButton
    └── PageSizeSelector
```

### 2.4 IncidentMap (Center Panel)

```
IncidentMap
├── MapContainer
│   ├── MapCanvas (SVG or Canvas-based)
│   ├── IncidentPins[]
│   │   ├── Pin (color-coded by severity)
│   │   ├── PriorityIndicator (size)
│   │   └── HoverTooltip
│   ├── SelectedIncidentHighlight
│   └── ClusterMarkers (for many incidents)
├── MapControls
│   ├── ZoomInButton
│   ├── ZoomOutButton
│   ├── FitBoundsButton
│   └── ToggleLayerButton (Satellite/Street)
└── MapLegend
    ├── SeverityColors
    ├── PrioritySizes
    └── StatusIcons
```

### 2.5 New Components (To Be Created)

```
AnalyticsDashboard
├── MetricsOverview
│   ├── TotalIncidentsCard
│   ├── AverageResponseTimeCard
│   ├── ResolutionRateCard
│   └── HighPriorityCountCard
├── ChartsSection
│   ├── IncidentTrendChart (Time series)
│   ├── SeverityDistributionChart (Pie/Bar)
│   ├── StatusBreakdownChart (Bar)
│   └── PriorityHeatmap (Calendar view)
└── Filters
    ├── DateRangePicker
    ├── SeverityFilter
    └── StatusFilter

AuditTrailView
├── AuditTable
│   ├── Columns: Timestamp, Actor, Action, Incident ID, Details
│   ├── SortableHeaders
│   └── RowExpansion (for details)
├── Filters
│   ├── ActionTypeFilter
│   ├── WalletAddressFilter
│   ├── DateRangeFilter
│   └── IncidentIdFilter
└── ExportButton

SettingsView
├── API Configuration
│   ├── APIBaseURLInput
│   ├── WebSocketURLInput
│   └── ConnectionTestButton
├── Display Preferences
│   ├── ThemeSelector
│   ├── RefreshIntervalSlider
│   └── ItemsPerPageSelector
└── Notifications
    ├── WebSocketAlertsToggle
    ├── HighPriorityAlertsToggle
    └── SoundAlertsToggle
```

---

## 3. Data Contracts

### 3.1 Incident API Contract

#### GET `/api/v1/incidents/`

**Query Parameters:**
```typescript
{
  limit?: number          // 1-1000, default: 100
  sort_by?: string        // "priorityScore" | "confidence" | "created_at", default: "priorityScore"
  order?: string          // "asc" | "desc", default: "desc"
  severity?: string       // "low" | "medium" | "high" | "critical"
  status?: string         // "new" | "triaging" | "dispatched" | "resolved" | "flagged"
}
```

**Response:**
```typescript
{
  incidents: Incident[]
  count: number
  limit: number
  sort_by: string
  order: string
}
```

**Incident Type:**
```typescript
interface Incident {
  incident_id: string
  title: string
  description?: string
  priority_score: number          // 0-1
  priorityScore?: number           // Legacy field (0-100)
  confidence: number                // 0-1
  severity: "low" | "medium" | "high" | "critical"
  status: "new" | "triaging" | "dispatched" | "resolved" | "flagged"
  location?: {
    lat: number
    lng: number
    label?: string
  }
  created_at: string                // ISO 8601
  updated_at: string                // ISO 8601
  signals?: Signal[]
  hypotheses?: Hypothesis[]
  key_signals?: Signal[]
  missing_evidence?: string[]
  conflict_score?: number           // 0-1
  embedding?: number[]              // Excluded from API response
  embedding_text?: string
}
```

#### GET `/api/v1/incidents/{incident_id}`

**Response:**
```typescript
{
  incident: Incident
  decision_logs: DecisionLogEntry[]
}
```

#### PATCH `/api/v1/incidents/{incident_id}/status`

**Request:**
```typescript
{
  status: "new" | "triaging" | "dispatched" | "resolved" | "flagged"
}
```

**Response:**
```typescript
{
  incident: Incident
}
```

#### GET `/api/v1/incidents/{incident_id}/similar`

**Query Parameters:**
```typescript
{
  k?: number              // 1-20, default: 5
}
```

**Response:**
```typescript
{
  query_incident_id: string
  embedding_text: string
  similar_incidents: Array<{
    incident_id: string
    similarity_score: number      // 0-1
    explanation: string
    priority_score: number
    conflict_score?: number
    hypotheses: Hypothesis[]
    key_signals: Signal[]
  }>
  count: number
}
```

#### POST `/api/v1/incidents/{incident_id}/actions/dispatch`

**Response:**
```typescript
{
  status: "success"
  incident: Incident
  action: "dispatch"
  dispatch_result: {
    status: "dispatched"
    incident_id: string
    voice_message: string
    call_id?: string
    timestamp: string
    service: "elevenlabs" | "elevenlabs_stub"
  }
}
```

#### POST `/api/v1/incidents/{incident_id}/actions/freeze`

**Response:**
```typescript
{
  status: "success"
  incident: Incident
  action: "freeze"
  freeze_result: {
    status: "frozen"
    incident_id: string
    tx_id?: string
    solana_status: "mocked" | "confirmed"
    timestamp: string
    service: "solana_control" | "solana_stub"
    transaction_signature?: string
    mock?: boolean
  }
  consensus_verified: {
    models_agree: boolean
    all_confident: boolean
  }
}
```

#### POST `/api/v1/incidents/{incident_id}/actions/request-evidence`

**Response:**
```typescript
{
  status: "success"
  incident: Incident
  action: "request_evidence"
}
```

### 3.2 Decision Bundle API Contract

#### GET `/api/v1/decision-bundles/incident/{incident_id}`

**Query Parameters:**
```typescript
{
  limit?: number          // 1-100, default: 50
}
```

**Response:**
```typescript
{
  incident_id: string
  bundles: DecisionBundle[]
  count: number
}
```

**DecisionBundle Type:**
```typescript
interface DecisionBundle {
  bundle_id: string
  incident_id: string
  timestamp: string
  
  // AI-generated fields
  incidentAnalysis: {
    incident_type: string
    severity: "low" | "medium" | "high" | "critical"
    confidence: number
    explanation: string
    supporting_factors: string[]
  }
  recommendedAction: "request_more_evidence" | "dispatch_responder" | "freeze_donation_flow" | "monitor_only"
  consensus: {
    required: boolean
    modelsAgree: boolean
    votes: Array<{
      model: string
      vote: "request_more_evidence" | "dispatch_responder" | "freeze_donation_flow" | "monitor_only"
      confidence: number
      reasoning?: string
    }>
  }
  voice: {
    call_priority: "low" | "medium" | "high" | "urgent"
    recipient_role: string
    message: string
    safety_note?: string
  }
  meta: {
    prompt_version: string
    models_used: string[]
    latency_ms: number
    createdAt: string
  }
  
  // Legacy fields
  system_recommendation?: SystemRecommendation
  decision_log?: DecisionLogEntry[]
  action_gates?: ActionGates
  evidence_requests?: EvidenceRequest[]
}
```

#### GET `/api/v1/decision-bundles/{bundle_id}/log`

**Response:**
```typescript
{
  bundle_id: string
  decision_log: DecisionLogEntry[]
}
```

**DecisionLogEntry Type:**
```typescript
interface DecisionLogEntry {
  log_id: string
  timestamp: string
  decision: string
  actor: {
    actor_id: string
    actor_type: "system" | "analyst" | "ai_orchestrator"
    wallet_address?: string
  }
  reasoning: string
  confidence?: number
  metadata?: any
}
```

### 3.3 Audit API Contract

#### GET `/api/v1/audit/records`

**Query Parameters:**
```typescript
{
  limit?: number          // 1-100, default: 20
  action_type?: string
  wallet_address?: string
}
```

**Response:**
```typescript
{
  records: AuditRecord[]
  count: number
  limit: number
}
```

**AuditRecord Type:**
```typescript
interface AuditRecord {
  audit_id: string
  timestamp: string
  action_type: string
  actor: {
    actor_id: string
    actor_type: "system" | "analyst" | "external"
    wallet_address?: string
  }
  solana_transaction?: {
    tx_signature: string
    status: "mock" | "confirmed" | "failed"
    block_time?: number
  }
  badge_requirement?: {
    required: boolean
    badge_type?: string
    criteria?: any
  }
  metadata?: {
    request_id?: string
    ip_address?: string
    incident_id?: string
    [key: string]: any
  }
}
```

### 3.4 WebSocket Events Contract

#### Connection Event
```typescript
{
  event_type: "connection"
  status: "connected"
  mode: "change_streams" | "polling" | "unknown"
  message: "Subscribed to change streams"
}
```

#### Incident Created Event
```typescript
{
  event_type: "incident_created"
  incident_id: string
  timestamp: string
  data: Incident
}
```

#### Incident Updated Event
```typescript
{
  event_type: "incident_updated"
  incident_id: string
  timestamp: string
  data: Incident
}
```

#### Audit Created Event
```typescript
{
  event_type: "audit_created"
  audit_id: string
  timestamp: string
  data: AuditRecord
}
```

### 3.5 Health/Status API Contract

#### GET `/health`

**Response:**
```typescript
{
  status: "healthy"
  api: "operational"
  mongodb_mode: "mock" | "real"
  services: {
    gemini: {
      status: "enabled" | "mock"
      available: boolean
    }
    mongodb: {
      status: "mock" | "connected"
      available: boolean
    }
    solana: {
      status: "enabled" | "mock"
      available: boolean
    }
  }
}
```

---

## 4. Acceptance Criteria

### 4.1 Core Functionality

#### ✅ Incident Management
- [ ] **AC-1.1**: User can view list of incidents sorted by priority (default: priority_score desc)
- [ ] **AC-1.2**: User can filter incidents by severity (low, medium, high, critical)
- [ ] **AC-1.3**: User can filter incidents by status (new, triaging, dispatched, resolved, flagged)
- [ ] **AC-1.4**: User can sort incidents by priority_score, confidence, or created_at
- [ ] **AC-1.5**: User can click an incident to view details in right panel
- [ ] **AC-1.6**: User can update incident status via dropdown in detail panel
- [ ] **AC-1.7**: Status updates are reflected immediately in the UI
- [ ] **AC-1.8**: User can view similar incidents for a selected incident
- [ ] **AC-1.9**: Similar incidents show similarity score and explanation

#### ✅ Map Visualization
- [ ] **AC-2.1**: Incidents are displayed as pins on map
- [ ] **AC-2.2**: Pin color corresponds to severity (low=green, medium=yellow, high=orange, critical=red)
- [ ] **AC-2.3**: Pin size corresponds to priority score
- [ ] **AC-2.4**: Clicking a pin selects the incident and shows details
- [ ] **AC-2.5**: Selected incident pin is highlighted
- [ ] **AC-2.6**: Map auto-fits bounds to show all incidents
- [ ] **AC-2.7**: Map supports zoom and pan controls
- [ ] **AC-2.8**: Hovering over pin shows tooltip with incident title and priority
- [ ] **AC-2.9**: Map handles incidents without location gracefully (shows in "Unknown" area or excludes)

#### ✅ Real-time Updates
- [ ] **AC-3.1**: WebSocket connection status is displayed in top bar
- [ ] **AC-3.2**: WebSocket connection mode (change_streams/polling) is indicated
- [ ] **AC-3.3**: New incidents appear in feed automatically via WebSocket
- [ ] **AC-3.4**: Updated incidents refresh in feed automatically
- [ ] **AC-3.5**: WebSocket disconnection shows warning banner
- [ ] **AC-3.6**: System falls back to polling if change streams unavailable
- [ ] **AC-3.7**: Reconnection attempts are automatic with exponential backoff

#### ✅ Decision Bundles
- [ ] **AC-4.1**: User can view decision bundle for an incident
- [ ] **AC-4.2**: Decision bundle shows AI analysis (incident type, severity, confidence)
- [ ] **AC-4.3**: Decision bundle shows recommended action
- [ ] **AC-4.4**: Decision bundle shows consensus votes from multiple models
- [ ] **AC-4.5**: Decision bundle shows voice message details
- [ ] **AC-4.6**: User can view decision log entries for a bundle
- [ ] **AC-4.7**: Decision log shows timestamp, actor, action, and reasoning

#### ✅ Actions
- [ ] **AC-5.1**: User can request evidence for an incident
- [ ] **AC-5.2**: User can dispatch responder for an incident
- [ ] **AC-5.3**: User can freeze donation flow for an incident (requires consensus verification)
- [ ] **AC-5.4**: Actions show loading state during execution
- [ ] **AC-5.5**: Actions show success/error feedback
- [ ] **AC-5.6**: Actions update incident status automatically
- [ ] **AC-5.7**: Freeze action validates consensus before execution
- [ ] **AC-5.8**: Gated actions show badge requirements if enabled

### 4.2 Error Handling

#### ✅ API Offline Handling
- [ ] **AC-6.1**: API connection failure shows fallback banner
- [ ] **AC-6.2**: Fallback banner allows user to seed incidents
- [ ] **AC-6.3**: Fallback banner allows user to dismiss and retry
- [ ] **AC-6.4**: System uses seeded incidents when API is offline
- [ ] **AC-6.5**: API errors are logged to console with full context
- [ ] **AC-6.6**: Network timeouts are handled gracefully (10s for GET, 15s for POST)
- [ ] **AC-6.7**: 404 errors show "Incident not found" message
- [ ] **AC-6.8**: 400 errors show validation error details
- [ ] **AC-6.9**: 403 errors show authorization failure message
- [ ] **AC-6.10**: 500 errors show generic error with option to retry

#### ✅ Data Validation
- [ ] **AC-7.1**: Invalid incident data is normalized before display
- [ ] **AC-7.2**: Missing location data doesn't break map
- [ ] **AC-7.3**: Missing timestamps show "Unknown" or current time
- [ ] **AC-7.4**: Invalid status values are rejected with clear error
- [ ] **AC-7.5**: Priority scores are clamped to 0-1 range
- [ ] **AC-7.6**: Confidence scores are clamped to 0-1 range

### 4.3 Performance

#### ✅ Loading States
- [ ] **AC-8.1**: Incident list shows loading skeleton during fetch
- [ ] **AC-8.2**: Incident detail panel shows loading state
- [ ] **AC-8.3**: Map shows loading overlay during initial render
- [ ] **AC-8.4**: Actions show spinner during execution
- [ ] **AC-8.5**: Similar incidents fetch shows loading indicator
- [ ] **AC-8.6**: Decision bundle fetch shows loading indicator

#### ✅ Responsiveness
- [ ] **AC-9.1**: Dashboard layout adapts to screen size (responsive grid)
- [ ] **AC-9.2**: Mobile view stacks columns vertically
- [ ] **AC-9.3**: Tablet view shows 2-column layout
- [ ] **AC-9.4**: Desktop view shows 3-column layout
- [ ] **AC-9.5**: Map is touch-friendly on mobile devices
- [ ] **AC-9.6**: Buttons have adequate touch targets (min 44x44px)

#### ✅ Performance Metrics
- [ ] **AC-10.1**: Initial page load < 2 seconds
- [ ] **AC-10.2**: Incident list renders < 100ms for 100 items
- [ ] **AC-10.3**: Map renders < 500ms for 50 incidents
- [ ] **AC-10.4**: Status update completes < 1 second
- [ ] **AC-10.5**: WebSocket reconnection < 3 seconds
- [ ] **AC-10.6**: API calls use debouncing where appropriate

### 4.4 Accessibility

#### ✅ Keyboard Navigation
- [ ] **AC-11.1**: All interactive elements are keyboard accessible
- [ ] **AC-11.2**: Tab order follows visual flow
- [ ] **AC-11.3**: Focus indicators are visible (2px outline)
- [ ] **AC-11.4**: Modal dialogs trap focus
- [ ] **AC-11.5**: Escape key closes modals/drawers

#### ✅ Screen Readers
- [ ] **AC-12.1**: All images have alt text
- [ ] **AC-12.2**: Buttons have descriptive aria-labels
- [ ] **AC-12.3**: Status changes are announced
- [ ] **AC-12.4**: Form inputs have associated labels
- [ ] **AC-12.5**: Error messages are announced

#### ✅ Visual Accessibility
- [ ] **AC-13.1**: Color contrast meets WCAG AA (4.5:1 for text)
- [ ] **AC-13.2**: Severity colors are distinguishable for colorblind users
- [ ] **AC-13.3**: Icons have text labels or tooltips
- [ ] **AC-13.4**: Text is resizable up to 200% without breaking layout

### 4.5 User Experience

#### ✅ Visual Feedback
- [ ] **AC-14.1**: Hover states on all interactive elements
- [ ] **AC-14.2**: Active/pressed states on buttons
- [ ] **AC-14.3**: Success toasts for completed actions
- [ ] **AC-14.4**: Error toasts for failed actions
- [ ] **AC-14.5**: Smooth transitions between states (200-300ms)

#### ✅ Information Architecture
- [ ] **AC-15.1**: Most important information is visible above fold
- [ ] **AC-15.2**: Incident list shows key metrics (priority, severity, status)
- [ ] **AC-15.3**: Detail panel is organized in logical tabs
- [ ] **AC-15.4**: Related information is grouped together
- [ ] **AC-15.5**: Breadcrumbs or back navigation available

#### ✅ Consistency
- [ ] **AC-16.1**: Color scheme is consistent throughout
- [ ] **AC-16.2**: Typography follows design system
- [ ] **AC-16.3**: Spacing uses consistent scale (4px, 8px, 16px, etc.)
- [ ] **AC-16.4**: Button styles are consistent
- [ ] **AC-16.5**: Status badges use same colors everywhere

---

## 5. Current UI Issues

### 5.1 Dead Links / Broken Navigation

#### ❌ **Issue #1: Missing Route Handlers**
- **Location**: `App.tsx`
- **Problem**: Only 2 routes defined (`/` and `/internal/engine-console`)
- **Impact**: No navigation to analytics, audit, settings, or full incident detail pages
- **Severity**: Medium
- **Fix Required**: Add route definitions for:
  - `/incidents/:id` → `IncidentDetailView` (full-page)
  - `/analytics` → `AnalyticsDashboard`
  - `/audit` → `AuditTrailView`
  - `/settings` → `SettingsView`

#### ❌ **Issue #2: Blink Button Links**
- **Location**: `SOCDashboard.tsx` lines 133-136
- **Problem**: Opens popup window with API URL that may not exist
- **Impact**: User clicks button, popup opens but may show 404
- **Severity**: Low
- **Fix Required**: Verify Blink endpoints exist or show "Coming Soon" message

#### ❌ **Issue #3: Engine Console Link**
- **Location**: `SOCDashboard.tsx` line 426
- **Problem**: Link exists but component may have issues
- **Impact**: User navigates but may see broken functionality
- **Severity**: Low
- **Fix Required**: Verify `EngineConsole` component works correctly

### 5.2 Noisy Logs / Console Errors

#### ❌ **Issue #4: Excessive Console Logging**
- **Location**: Multiple files
- **Problem**: `console.log`, `console.error`, `console.warn` calls throughout codebase
- **Impact**: Developer console is cluttered, makes debugging harder
- **Severity**: Low
- **Fix Required**: 
  - Replace with proper logging service
  - Use environment-based log levels
  - Remove debug logs in production builds

#### ❌ **Issue #5: Unhandled Promise Rejections**
- **Location**: `api.ts`, `SOCDashboard.tsx`
- **Problem**: Some async operations don't catch errors
- **Impact**: Unhandled rejections show in console, may crash app
- **Severity**: Medium
- **Fix Required**: Add `.catch()` handlers to all async operations

#### ❌ **Issue #6: WebSocket Error Logging**
- **Location**: `useWebSocket.ts`
- **Problem**: WebSocket errors are logged but not displayed to user
- **Impact**: User doesn't know why WebSocket disconnected
- **Severity**: Low
- **Fix Required**: Show user-friendly error messages in UI

### 5.3 Map Issues

#### ❌ **Issue #7: Map Rendering with No Location Data**
- **Location**: `IncidentMap.tsx` lines 34-66
- **Problem**: Incidents without location data cause map bounds calculation issues
- **Impact**: Map may not render correctly or show incorrect bounds
- **Severity**: Medium
- **Fix Required**: 
  - Filter out incidents without valid lat/lng
  - Show "Unknown Location" section for incidents without coordinates
  - Handle edge case where all incidents lack location

#### ❌ **Issue #8: Map Pin Positioning**
- **Location**: `IncidentMap.tsx` lines 85-100
- **Problem**: Pin positions calculated on mount, may not update on resize
- **Impact**: Pins may be misaligned after window resize
- **Severity**: Low
- **Fix Required**: Recalculate pin positions on window resize

#### ❌ **Issue #9: Map Performance with Many Incidents**
- **Location**: `IncidentMap.tsx`
- **Problem**: No clustering or virtualization for large incident lists
- **Impact**: Map may lag with 100+ incidents
- **Severity**: Medium
- **Fix Required**: 
  - Implement clustering for nearby incidents
  - Add virtualization (only render visible pins)
  - Add performance monitoring

#### ❌ **Issue #10: Map Interaction Issues**
- **Location**: `IncidentMap.tsx`
- **Problem**: No zoom controls, pan controls, or fit bounds button
- **Impact**: User cannot navigate map effectively
- **Severity**: Medium
- **Fix Required**: Add map controls (zoom in/out, pan, fit bounds)

### 5.4 API Offline Handling

#### ❌ **Issue #11: Inconsistent Error States**
- **Location**: `SOCDashboard.tsx` lines 75-81
- **Problem**: API errors trigger fallback but error state is not always clear
- **Impact**: User may not understand why they're seeing seeded data
- **Severity**: Medium
- **Fix Required**: 
  - Show clear error message in fallback banner
  - Distinguish between "API offline" and "API returned empty"
  - Add retry button with exponential backoff

#### ❌ **Issue #12: No API Health Check**
- **Location**: `SOCDashboard.tsx`
- **Problem**: No periodic health check to detect API recovery
- **Impact**: User must manually refresh to detect API is back online
- **Severity**: Low
- **Fix Required**: 
  - Poll `/health` endpoint every 30 seconds when in fallback mode
  - Automatically switch back to live mode when API recovers
  - Show "API Reconnected" notification

#### ❌ **Issue #13: Seed Mode vs Live Mode Confusion**
- **Location**: `SOCDashboard.tsx` lines 17-18
- **Problem**: Two modes (seed/live) but behavior difference not clear
- **Impact**: User may not understand which mode they're in
- **Severity**: Low
- **Fix Required**: 
  - Add mode indicator with explanation tooltip
  - Show what data source is active
  - Disable live-only features in seed mode

### 5.5 Data Contract Issues

#### ❌ **Issue #14: Inconsistent Field Names**
- **Location**: Multiple files
- **Problem**: API returns both `priority_score` (0-1) and `priorityScore` (0-100)
- **Impact**: Frontend must handle both, normalization may fail
- **Severity**: Medium
- **Fix Required**: 
  - Standardize on one field name
  - Update API to always return `priority_score` (0-1)
  - Update frontend normalization to handle legacy fields

#### ❌ **Issue #15: Missing Type Definitions**
- **Location**: `types/soc.ts`
- **Problem**: Some API response types are incomplete
- **Impact**: TypeScript errors, runtime errors from missing fields
- **Severity**: Low
- **Fix Required**: 
  - Add complete type definitions for all API responses
  - Add JSDoc comments for complex types
  - Validate types match actual API responses

#### ❌ **Issue #16: Decision Log Structure Mismatch**
- **Location**: `IncidentDetailPanel.tsx` lines 84-96
- **Problem**: Decision logs fetched from `/incidents/{id}` but structure may differ from bundle logs
- **Impact**: Logs may not display correctly
- **Severity**: Low
- **Fix Required**: 
  - Verify decision log structure from both endpoints
  - Normalize log entries before display
  - Handle missing fields gracefully

### 5.6 Component Issues

#### ❌ **Issue #17: IncidentDetailPanel Loading States**
- **Location**: `IncidentDetailPanel.tsx`
- **Problem**: Multiple loading states but no unified loading indicator
- **Impact**: User may see partial data or flickering
- **Severity**: Low
- **Fix Required**: 
  - Add skeleton loaders for each section
  - Show loading state for entire panel during initial load
  - Show individual loading states for async sections

#### ❌ **Issue #18: IncidentFeed Filter Persistence**
- **Location**: `IncidentFeed.tsx` (if exists)
- **Problem**: Filters are not persisted across page refreshes
- **Impact**: User must reapply filters every time
- **Severity**: Low
- **Fix Required**: 
  - Store filters in URL query params
  - Restore filters from URL on mount
  - Update URL when filters change

#### ❌ **Issue #19: Missing Pagination**
- **Location**: `SOCDashboard.tsx` line 34 (limit: 100)
- **Problem**: No pagination controls, only shows first 100 incidents
- **Impact**: User cannot see incidents beyond first page
- **Severity**: Medium
- **Fix Required**: 
  - Add pagination controls to IncidentFeed
  - Implement page navigation
  - Show page info (e.g., "Page 1 of 5")

#### ❌ **Issue #20: No Search Functionality**
- **Location**: `IncidentFeed` component
- **Problem**: Cannot search incidents by title, ID, or description
- **Impact**: Hard to find specific incidents in large lists
- **Severity**: Medium
- **Fix Required**: 
  - Add search input to IncidentFeed
  - Implement client-side or server-side search
  - Highlight search matches

### 5.7 WebSocket Issues

#### ❌ **Issue #21: WebSocket Reconnection Logic**
- **Location**: `useWebSocket.ts`
- **Problem**: Reconnection may not handle all edge cases
- **Impact**: WebSocket may stay disconnected
- **Severity**: Medium
- **Fix Required**: 
  - Implement exponential backoff
  - Add max retry limit
  - Show reconnection status to user

#### ❌ **Issue #22: WebSocket Message Queue**
- **Location**: `useWebSocket.ts`
- **Problem**: Messages received while disconnected are lost
- **Impact**: User misses updates during disconnection
- **Severity**: Low
- **Fix Required**: 
  - Queue messages during disconnection
  - Replay on reconnection (if supported by backend)
  - Or fetch latest data on reconnection

### 5.8 Performance Issues

#### ❌ **Issue #23: No Virtualization in Incident List**
- **Location**: `IncidentFeed` component
- **Problem**: Renders all incidents at once, may lag with 100+ items
- **Impact**: Slow scrolling, high memory usage
- **Severity**: Medium
- **Fix Required**: 
  - Implement virtual scrolling (react-window or react-virtualized)
  - Only render visible items
  - Estimate total height for scrollbar

#### ❌ **Issue #24: Unnecessary Re-renders**
- **Location**: Multiple components
- **Problem**: Components may re-render on every WebSocket message
- **Impact**: Performance degradation, UI flickering
- **Severity**: Low
- **Fix Required**: 
  - Use React.memo for expensive components
  - Use useMemo for computed values
  - Optimize WebSocket message handling

#### ❌ **Issue #25: Large Bundle Sizes**
- **Location**: Build output
- **Problem**: No code splitting, all components loaded upfront
- **Impact**: Slow initial page load
- **Severity**: Low
- **Fix Required**: 
  - Implement route-based code splitting
  - Lazy load heavy components
  - Optimize bundle size

---

## 6. Implementation Priority

### High Priority (Must Fix Before Production)
1. Issue #1: Missing Route Handlers
2. Issue #7: Map Rendering with No Location Data
3. Issue #11: Inconsistent Error States
4. Issue #14: Inconsistent Field Names
5. Issue #19: Missing Pagination

### Medium Priority (Should Fix Soon)
6. Issue #4: Excessive Console Logging
7. Issue #9: Map Performance with Many Incidents
8. Issue #10: Map Interaction Issues
9. Issue #21: WebSocket Reconnection Logic
10. Issue #23: No Virtualization in Incident List

### Low Priority (Nice to Have)
11. Issue #2: Blink Button Links
12. Issue #5: Unhandled Promise Rejections
13. Issue #12: No API Health Check
14. Issue #18: IncidentFeed Filter Persistence
15. Issue #20: No Search Functionality

---

## 7. Design System Recommendations

### Color Palette
- **Primary**: `#667eea` (Purple gradient)
- **Success**: `#4CAF50` (Green)
- **Warning**: `#FF9800` (Orange)
- **Error**: `#f44336` (Red)
- **Info**: `#2196F3` (Blue)
- **Severity Colors**:
  - Low: `#4CAF50`
  - Medium: `#FFC107`
  - High: `#FF9800`
  - Critical: `#f44336`

### Typography
- **Font Family**: System fonts (San Francisco, Segoe UI, Roboto)
- **Headings**: 600 weight, -0.02em letter spacing
- **Body**: 400 weight, 1.5 line height
- **Font Sizes**: 12px (sm), 14px (base), 16px (lg), 20px (xl), 24px (2xl)

### Spacing Scale
- **xs**: 4px
- **sm**: 8px
- **md**: 16px
- **lg**: 24px
- **xl**: 32px
- **2xl**: 48px

### Border Radius
- **sm**: 4px
- **md**: 8px
- **lg**: 12px
- **full**: 9999px

### Shadows
- **sm**: `0 1px 2px rgba(0,0,0,0.05)`
- **md**: `0 4px 6px rgba(0,0,0,0.1)`
- **lg**: `0 10px 15px rgba(0,0,0,0.1)`

---

## 8. Testing Requirements

### Unit Tests
- [ ] Component rendering tests
- [ ] API client function tests
- [ ] Data normalization tests
- [ ] Utility function tests

### Integration Tests
- [ ] API integration tests
- [ ] WebSocket connection tests
- [ ] User flow tests

### E2E Tests
- [ ] Incident list filtering
- [ ] Incident selection and detail view
- [ ] Status update flow
- [ ] Action execution (dispatch, freeze, request evidence)
- [ ] Map interaction
- [ ] WebSocket real-time updates

### Performance Tests
- [ ] Load time benchmarks
- [ ] Render performance with 100+ incidents
- [ ] WebSocket message handling performance
- [ ] Memory leak detection

---

## 9. Documentation Requirements

### User Documentation
- [ ] User guide for SOC dashboard
- [ ] Incident management workflow
- [ ] Action execution guide
- [ ] Troubleshooting guide

### Developer Documentation
- [ ] Component API documentation
- [ ] Data flow diagrams
- [ ] API integration guide
- [ ] WebSocket event documentation

---

## 10. Future Enhancements

### Phase 2 Features
- [ ] Advanced analytics dashboard
- [ ] Custom incident views/filters
- [ ] Incident templates
- [ ] Bulk actions
- [ ] Export functionality (CSV, PDF)
- [ ] Mobile app version

### Phase 3 Features
- [ ] Real-time collaboration
- [ ] Incident assignment
- [ ] Notification system
- [ ] Custom dashboards
- [ ] Integration with external tools

---

**End of Specification**


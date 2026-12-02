import React, { useState, useEffect } from 'react'
import AuditTimeline from '../audit/AuditTimeline'
import axios from 'axios'
import { toast } from 'sonner'
const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1'

export default function AuditPage() {
  const [records, setRecords] = useState([])
  const [loading, setLoading] = useState(false)
  const [filters, setFilters] = useState<{ type?: string; search?: string }>({})

  const fetchRecords = async () => {
    setLoading(true)
    try {
      // Build query params
      const params = new URLSearchParams()
      if (filters.type) params.append('action_type', filters.type)
      if (filters.search) params.append('search', filters.search) // Backend needs simple filtering update for search if not supported, but we'll try

      const response = await axios.get(`${API_BASE}/audit/records?limit=100&${params.toString()}`)
      setRecords(response.data.records || [])
    } catch (error) {
      console.error("Failed to fetch audit logs", error)
      toast.error("Failed to load audit logs")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRecords()
    // Optional: could add WebSocket listener here for real-time updates
  }, [filters])

  const handleExport = () => {
    const jsonString = `data:text/json;chatset=utf-8,${encodeURIComponent(
      JSON.stringify(records, null, 2)
    )}`;
    const link = document.createElement("a");
    link.href = jsonString;
    link.download = `audit_export_${Date.now()}.json`;
    link.click();
    toast.success("Export downloaded")
}

  return (
    <div className="h-full p-4 bg-background overflow-hidden flex flex-col">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h1 className="text-2xl font-semibold">Audit Trail</h1>
          <p className="text-muted-foreground text-sm">comprehensive log of all system actions and decisions</p>
        </div>
      </div>
    </div>
  );
      <div className="flex-1 overflow-hidden">
<AuditTimeline
records={records}
I need to see the code around line 66 to identify the syntax error. Based on the error "Declaration or statement expected" and the closing braces shown, it appears there's a missing closing brace or parenthesis.

Here's the likely fix:

I need to see the actual error location. Based on the TS1002 error (unterminated string literal) at line 70, there's likely an unclosed string somewhere before that line. Here's the corrected structure:

loading={loading}
        onFilterChange={(newFilters) => setFilters(prev => ({ ...prev, ...newFilters }))}
        onExport={handleExport}
      />
    </div>
  );
});

export default AuditPage;
However, without seeing the full context, the issue is likely an unclosed quote in a string literal earlier in the file. Common causes:

- Missing closing quote in a string template or regular string
- Unclosed JSX attribute value
- Missing quote in an import statement

Please check lines before line 70 for unclosed strings like:
- `"` or `'` without closing pair
- Template literals `` ` `` without closing backtick
```typescript
const AuditPage = React.memo(() => {
  // component code
  return (
    <div>
      {/* JSX content */}
    </div>
  );
});

export default AuditPage;
```

Ensure the opening `React.memo(() => {` has a matching `});` at the end.
If this doesn't resolve it, please share the complete function definition starting from the `return` statement or component declaration.

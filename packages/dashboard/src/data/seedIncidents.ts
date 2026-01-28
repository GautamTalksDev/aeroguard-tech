import { Incident } from '../types/soc'

/**
 * Seed incidents for offline/demo mode
 * 5 incidents with varied severity and priority
 */
export const seedIncidents: Incident[] = [
  {
    id: 'inc_critical_001',
    title: 'Critical Security Breach Detected',
    location: {
      lat: 37.7749,
      lng: -122.4194,
      label: 'San Francisco, CA'
    },
    priorityScore: 95,
    severity: 'critical',
    confidence: 0.92,
    explanation: 'Multiple unauthorized access attempts detected from suspicious IP addresses. High confidence security breach requiring immediate response.',
    status: 'new',
    createdAt: new Date(Date.now() - 15 * 60 * 1000).toISOString(), // 15 min ago
    evidence: [
      {
        id: 'ev_001',
        imageUrl: undefined,
        sensorReadings: {
          failed_logins: 47,
          suspicious_ips: 3,
          access_attempts: 12
        },
        notes: 'Security logs show pattern of brute force attack',
        timestamp: new Date(Date.now() - 15 * 60 * 1000).toISOString(),
        source: 'security_monitor'
      }
    ],
    signals: [
      {
        signal_id: 'sig_critical_001',
        signal_type: 'security',
        value: 0.95,
        source: 'intrusion_detection'
      }
    ]
  },
  {
    id: 'inc_high_002',
    title: 'Suspicious Donation Pattern',
    location: {
      lat: 40.7128,
      lng: -74.0060,
      label: 'New York, NY'
    },
    priorityScore: 78,
    severity: 'high',
    confidence: 0.75,
    explanation: 'Unusual donation pattern detected from known scam wallet address. Multiple small transactions followed by large withdrawal attempt.',
    status: 'triaging',
    createdAt: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), // 2 hours ago
    evidence: [
      {
        id: 'ev_002',
        imageUrl: undefined,
        sensorReadings: {
          wallet_reputation: 0.15,
          transaction_count: 8,
          total_amount: 5000
        },
        notes: 'Wallet flagged in reputation database',
        timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
        source: 'fraud_detection'
      }
    ],
    signals: [
      {
        signal_id: 'sig_fraud_001',
        signal_type: 'financial',
        value: 0.78,
        source: 'transaction_monitor'
      }
    ]
  },
  {
    id: 'inc_medium_003',
    title: 'System Performance Degradation',
    location: {
      lat: 34.0522,
      lng: -118.2437,
      label: 'Los Angeles, CA'
    },
    priorityScore: 55,
    severity: 'medium',
    confidence: 0.65,
    explanation: 'Gradual performance degradation detected across multiple services. May indicate resource exhaustion or potential DDoS precursor.',
    status: 'new',
    createdAt: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(), // 4 hours ago
    evidence: [
      {
        id: 'ev_003',
        imageUrl: undefined,
        sensorReadings: {
          cpu_usage: 85,
          memory_usage: 78,
          response_time_ms: 1200
        },
        notes: 'Performance metrics trending upward',
        timestamp: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(),
        source: 'system_monitor'
      }
    ],
    signals: [
      {
        signal_id: 'sig_perf_001',
        signal_type: 'operational',
        value: 0.55,
        source: 'performance_monitor'
      }
    ]
  },
  {
    id: 'inc_low_004',
    title: 'Minor Configuration Drift',
    location: {
      lat: 29.7604,
      lng: -95.3698,
      label: 'Houston, TX'
    },
    priorityScore: 32,
    severity: 'low',
    confidence: 0.45,
    explanation: 'Configuration drift detected in staging environment. Low priority but should be reviewed to prevent production issues.',
    status: 'new',
    createdAt: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(), // 6 hours ago
    evidence: [
      {
        id: 'ev_004',
        imageUrl: undefined,
        sensorReadings: {
          config_changes: 3,
          environment: 'staging',
          drift_score: 0.32
        },
        notes: 'Non-critical configuration changes',
        timestamp: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(),
        source: 'config_monitor'
      }
    ],
    signals: [
      {
        signal_id: 'sig_config_001',
        signal_type: 'operational',
        value: 0.32,
        source: 'config_manager'
      }
    ]
  },
  {
    id: 'inc_medium_005',
    title: 'Unusual API Traffic Spike',
    location: {
      lat: 41.8781,
      lng: -87.6298,
      label: 'Chicago, IL'
    },
    priorityScore: 62,
    severity: 'medium',
    confidence: 0.58,
    explanation: 'Significant increase in API requests from new geographic region. Could be legitimate traffic or potential scraping attempt.',
    status: 'triaging',
    createdAt: new Date(Date.now() - 1 * 60 * 60 * 1000).toISOString(), // 1 hour ago
    evidence: [
      {
        id: 'ev_005',
        imageUrl: undefined,
        sensorReadings: {
          request_count: 15420,
          unique_ips: 234,
          region: 'Asia-Pacific',
          rate_increase: 340
        },
        notes: 'Traffic spike from new region',
        timestamp: new Date(Date.now() - 1 * 60 * 60 * 1000).toISOString(),
        source: 'api_gateway'
      }
    ],
    signals: [
      {
        signal_id: 'sig_traffic_001',
        signal_type: 'operational',
        value: 0.62,
        source: 'traffic_analyzer'
      }
    ]
  }
]


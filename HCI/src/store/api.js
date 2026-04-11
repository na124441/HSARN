// Mock API service - replace with actual FastAPI endpoints
class ApiService {
  // Proposals API
  static async fetchProposals() {
    // In real implementation: return axios.get('/api/proposals')
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          data: [
            {
              id: 'prop-001',
              action: 'ENTER BUILDING B12',
              risk: 0.32,
              confidence: 0.75,
              deadline: new Date(Date.now() + 300000),
              controlMode: 'Human-Control',
              status: 'Pending',
              targetNode: 'NODE-B12'
            },
            {
              id: 'prop-002',
              action: 'SCAN AREA C',
              risk: 0.45,
              confidence: 0.62,
              deadline: new Date(Date.now() + 600000),
              controlMode: 'Assisted',
              status: 'Pending',
              targetNode: 'NODE-C'
            }
          ]
        });
      }, 500);
    });
  }

  static async submitResponse(responseData) {
    // In real implementation: return axios.post('/api/response', responseData)
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({ data: { success: true, message: 'Response submitted' } });
      }, 300);
    });
  }

  static async triggerEvaluation() {
    // In real implementation: return axios.post('/api/evaluate')
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          data: {
            proposal_id: 'new-prop-' + Date.now(),
            decision: 'PROPOSE',
            result: 'Evaluation completed'
          }
        });
      }, 800);
    });
  }

  static async emergencyStop() {
    // In real implementation: return axios.post('/api/emergency')
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({ data: { success: true, message: 'Emergency stop activated' } });
      }, 200);
    });
  }

  // Resources API
  static async fetchResources() {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          data: [
            {
              id: 'UAV-01',
              type: 'UAV',
              status: 'AVAILABLE',
              battery: 0.85,
              currentNode: 'NODE-A1',
              controlMode: 'AUTONOMOUS'
            },
            {
              id: 'GROUND-02',
              type: 'GROUND',
              status: 'BUSY',
              battery: 0.45,
              currentNode: 'NODE-B3',
              controlMode: 'ASSISTED'
            }
          ]
        });
      }, 500);
    });
  }

  // Authorities API
  static async fetchAuthorities() {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          data: [
            {
              id: 'auth-001',
              name: 'Chief Commander',
              role: 'COMMANDER',
              controlMode: 'HUMAN',
              permissions: ['ALL']
            },
            {
              id: 'auth-002',
              name: 'Field Supervisor',
              role: 'SUPERVISOR',
              controlMode: 'ASSISTED',
              permissions: ['PROPOSALS', 'RESOURCES']
            }
          ]
        });
      }, 500);
    });
  }

  // Logs API
  static async fetchLogs() {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          data: [
            {
              timestamp: new Date().toISOString(),
              actionId: 'ACTION-001',
              disaster: 'EQ-2024-07-12',
              risk: 0.32,
              confidence: 0.75,
              decision: 'APPROVE',
              operator: 'cmd-01',
              notes: 'Manual approval after review'
            }
          ]
        });
      }, 500);
    });
  }

  // Metrics API
  static async fetchMetrics() {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          data: {
            riskDistribution: [
              { risk: 0.1, frequency: 12 },
              { risk: 0.2, frequency: 18 },
              { risk: 0.3, frequency: 25 },
              { risk: 0.4, frequency: 15 },
              { risk: 0.5, frequency: 8 },
              { risk: 0.6, frequency: 4 },
              { risk: 0.7, frequency: 2 }
            ],
            averageRisk: 0.35,
            averageConfidence: 0.78
          }
        });
      }, 500);
    });
  }
}

export default ApiService;

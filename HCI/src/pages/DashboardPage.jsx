// DashboardPage.jsx
import React, { useState, useEffect } from 'react';
import DashboardGrid from '../components/Dashboard/DashboardGrid';
import LiveMap from '../components/LiveMap/LiveMap';
import './DashboardPage.css';

const DashboardPage = ({ onProposalClick, onResourceSelect }) => {
  const [showMap, setShowMap] = useState(false);
  const [dashboardData, setDashboardData] = useState({
    summary: {},
    proposals: {},
    tiers: [],
    risk: []
  });

  // Mock data - in real app this would come from Redux/API
  useEffect(() => {
    // This would be replaced with actual data fetching
    setDashboardData({
      summary: {
        totalTasks: 24,
        totalResources: 12,
        totalAuthorities: 5,
        avgRisk: 0.35,
        avgConfidence: 0.78
      },
      proposals: {
        count: 8,
        pendingProposals: [
          { id: 'prop-1', action: 'ENTER BUILDING B12', deadline: new Date(Date.now() + 300000) },
          { id: 'prop-2', action: 'SCAN AREA C', deadline: new Date(Date.now() + 600000) },
          { id: 'prop-3', action: 'RESCUE VICTIM 3', deadline: new Date(Date.now() + 270000) }
        ]
      },
      tiers: [
        { name: 'Human Control', autonomy_score: 0.2 },
        { name: 'Assisted', autonomy_score: 0.6 },
        { name: 'Autonomous', autonomy_score: 0.85 }
      ],
      risk: [
        { risk: 0.1, frequency: 12 },
        { risk: 0.2, frequency: 18 },
        { risk: 0.3, frequency: 25 },
        { risk: 0.4, frequency: 15 },
        { risk: 0.5, frequency: 8 },
        { risk: 0.6, frequency: 4 },
        { risk: 0.7, frequency: 2 }
      ]
    });
  }, []);

  return (
    <div className="dashboard-page">
      <div className="page-header">
        <h1>Dashboard</h1>
        <button
          className="toggle-map-btn"
          onClick={() => setShowMap(!showMap)}
        >
          {showMap ? 'Hide Map' : 'Show Map'}
        </button>
      </div>

      <DashboardGrid
        summaryData={dashboardData.summary}
        proposalsData={dashboardData.proposals}
        tierData={dashboardData.tiers}
        riskData={dashboardData.risk}
        onProposalClick={onProposalClick}
      />

      {showMap && (
        <div className="map-container">
          <LiveMap />
        </div>
      )}
    </div>
  );
};

export default DashboardPage;

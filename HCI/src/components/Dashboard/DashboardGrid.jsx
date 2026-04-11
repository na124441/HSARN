import React from 'react';
import SummaryCard from './SummaryCard';
import ProposalsCard from './ProposalsCard';
import TierTablesCard from './TierTablesCard';
import RiskChartCard from './RiskChartCard';
import './Dashboard.css';

const DashboardGrid = ({
  summaryData,
  proposalsData,
  tierData,
  riskData,
  onProposalClick
}) => {
  return (
    <div className="dashboard-grid">
      <SummaryCard data={summaryData} />
      <ProposalsCard data={proposalsData} onItemClick={onProposalClick} />
      <TierTablesCard data={tierData} />
      <RiskChartCard data={riskData} />
    </div>
  );
};

export default DashboardGrid;

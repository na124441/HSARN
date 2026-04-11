import React from 'react';

const RiskChartCard = ({ data }) => {
  const maxFrequency = Math.max(...data.map(item => item.frequency), 1);

  const getColorForRisk = (risk) => {
    if (risk < 0.3) return '#28C76F'; // Green
    if (risk < 0.45) return '#FF9F43'; // Orange
    return '#FF3366'; // Red
  };

  return (
    <div className="dashboard-card risk-chart-card">
      <h3><i className="fas fa-chart-column"></i> Risk Distribution</h3>
      <div className="risk-chart">
        {data.map((item, index) => (
          <div key={index} className="chart-bar-container">
            <div
              className="chart-bar"
              style={{
                height: `${(item.frequency / maxFrequency) * 80}px`,
                backgroundColor: getColorForRisk(item.risk)
              }}
            ></div>
            <div className="chart-label">
              {item.risk.toFixed(1)}
            </div>
          </div>
        ))}
      </div>
      <div className="risk-legend">
        <span className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#28C76F'}}></span>
          Low Risk
        </span>
        <span className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#FF9F43'}}></span>
          Medium Risk
        </span>
        <span className="legend-item">
          <span className="legend-color" style={{backgroundColor: '#FF3366'}}></span>
          High Risk
        </span>
      </div>
    </div>
  );
};

export default RiskChartCard;

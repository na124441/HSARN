import React from 'react';

const TierTablesCard = ({ data }) => {
  const getColorForScore = (score) => {
    if (score >= 0.7) return '#28C76F'; // Green
    if (score >= 0.4) return '#FF9F43'; // Orange
    return '#FF3366'; // Red
  };

  return (
    <div className="dashboard-card tier-card">
      <h3><i className="fas fa-layer-group"></i> Autonomy Tiers</h3>
      <div className="tier-tables">
        {data.map((tier, index) => (
          <div key={index} className="tier-row">
            <div className="tier-name">{tier.name}</div>
            <div className="tier-score">
              <div
                className="score-bar"
                style={{
                  width: `${tier.autonomy_score * 100}%`,
                  backgroundColor: getColorForScore(tier.autonomy_score)
                }}
              ></div>
              <span className="score-value">
                {(tier.autonomy_score * 100).toFixed(0)}%
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TierTablesCard;

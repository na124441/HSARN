import React from 'react';

const ProgressBar = ({ value, max = 1, color = '#28C76F', height = '10px' }) => {
  const percentage = Math.min(100, Math.max(0, (value / max) * 100));

  const getColor = () => {
    if (color !== '#28C76F') return color; // Use custom color if provided

    // Default color logic based on value
    if (percentage > 70) return '#FF3366'; // Red
    if (percentage > 40) return '#FF9F43'; // Orange
    return '#28C76F'; // Green
  };

  return (
    <div className="progress-bar-container">
      <div
        className="progress-bar-fill"
        style={{
          width: `${percentage}%`,
          backgroundColor: getColor(),
          height: height,
          borderRadius: '4px',
          transition: 'width 0.3s ease'
        }}
      ></div>
    </div>
  );
};

export default ProgressBar;

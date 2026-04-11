import React from 'react';
import './Header.css';

const Header = ({ missionName, connectionStatus, utcTime, onEmergencyStop }) => {
  const getConnectionIndicator = () => {
    switch(connectionStatus) {
      case 'connected':
        return <span className="connection-indicator connected">🟢 Connected</span>;
      case 'connecting':
        return <span className="connection-indicator connecting">🟡 Reconnecting...</span>;
      case 'disconnected':
        return <span className="connection-indicator disconnected">🔴 Disconnected</span>;
      default:
        return <span className="connection-indicator">⚪ Unknown</span>;
    }
  };

  return (
    <header className="hci-header">
      <div className="header-left">
        <div className="mission-info">
          <i className="fas fa-satellite"></i>
          <span className="mission-title">Mission: {missionName}</span>
        </div>
        {getConnectionIndicator()}
      </div>

      <div className="header-center">
        <div className="clock">{utcTime} UTC</div>
      </div>

      <div className="header-right">
        <button
          className="emergency-stop-button"
          onClick={onEmergencyStop}
        >
          ⛔ Emergency Stop
        </button>
      </div>
    </header>
  );
};

export default Header;

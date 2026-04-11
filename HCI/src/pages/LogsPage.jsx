// LogsPage.jsx
import React, { useState } from 'react';
import LogsTable from '../components/Logs/LogsTable';
import './LogsPage.css';

const LogsPage = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);

  // Mock data - in real app this would come from Redux
  const mockLogs = [
    {
      timestamp: '2024-07-12T10:30:45Z',
      actionId: 'ACTION-001',
      disaster: 'EQ-2024-07-12',
      risk: 0.32,
      confidence: 0.75,
      decision: 'APPROVE',
      operator: 'cmd-01',
      notes: 'Manual approval after review'
    },
    {
      timestamp: '2024-07-12T10:25:30Z',
      actionId: 'ACTION-002',
      disaster: 'EQ-2024-07-12',
      risk: 0.45,
      confidence: 0.62,
      decision: 'PROPOSE',
      operator: null,
      notes: 'Initial proposal submission'
    },
    {
      timestamp: '2024-07-12T10:20:15Z',
      actionId: 'ACTION-003',
      disaster: 'EQ-2024-07-12',
      risk: 0.61,
      confidence: 0.48,
      decision: 'BLOCK',
      operator: 'cmd-01',
      notes: 'High risk detected, manual block'
    }
  ];

  const filteredLogs = mockLogs.filter(log =>
    log.actionId.toLowerCase().includes(searchTerm.toLowerCase()) ||
    log.disaster.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (log.operator && log.operator.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const totalPages = Math.ceil(filteredLogs.length / 10);
  const startIndex = (currentPage - 1) * 10;
  const paginatedLogs = filteredLogs.slice(startIndex, startIndex + 10);

  const handleExport = () => {
    // In real app, this would export to CSV
    alert('Export functionality would be implemented here');
  };

  return (
    <div className="logs-page">
      <div className="page-header">
        <h1>Logs & Audit</h1>
        <div className="logs-controls">
          <input
            type="text"
            placeholder="Search logs..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
          <button className="export-btn" onClick={handleExport}>
            <i className="fas fa-download"></i> Export CSV
          </button>
        </div>
      </div>

      <LogsTable logs={paginatedLogs} />

      <div className="pagination">
        <button
          onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
          disabled={currentPage === 1}
        >
          Previous
        </button>
        <span>Page {currentPage} of {totalPages}</span>
        <button
          onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
          disabled={currentPage === totalPages}
        >
          Next
        </button>
      </div>
    </div>
  );
};

export default LogsPage;

// ResourcesPage.jsx
import React, { useState } from 'react';
import ResourcesTable from '../components/Resources/ResourcesTable';
import './ResourcesPage.css';

const ResourcesPage = ({ onResourceSelect }) => {
  const [filterStatus, setFilterStatus] = useState('All');
  const [filterType, setFilterType] = useState('All');

  // Mock data - in real app this would come from Redux
  const mockResources = [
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
    },
    {
      id: 'TEAM-03',
      type: 'TEAM',
      status: 'UNREACHABLE',
      battery: 0.20,
      currentNode: 'NODE-C2',
      controlMode: 'HUMAN'
    },
    {
      id: 'UAV-04',
      type: 'UAV',
      status: 'AVAILABLE',
      battery: 0.95,
      currentNode: 'NODE-D4',
      controlMode: 'AUTONOMOUS'
    }
  ];

  const filteredResources = mockResources.filter(resource => {
    const statusMatch = filterStatus === 'All' || resource.status === filterStatus;
    const typeMatch = filterType === 'All' || resource.type === filterType;
    return statusMatch && typeMatch;
  });

  return (
    <div className="resources-page">
      <div className="page-header">
        <h1>Resources</h1>
        <div className="filters">
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="filter-select"
          >
            <option value="All">All Status</option>
            <option value="AVAILABLE">Available</option>
            <option value="BUSY">Busy</option>
            <option value="UNREACHABLE">Unreachable</option>
          </select>
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="filter-select"
          >
            <option value="All">All Types</option>
            <option value="UAV">UAV</option>
            <option value="GROUND">Ground</option>
            <option value="TEAM">Team</option>
          </select>
        </div>
      </div>

      <ResourcesTable
        resources={filteredResources}
        onResourceSelect={onResourceSelect}
      />
    </div>
  );
};

export default ResourcesPage;

// AuthoritiesPage.jsx
import React from 'react';
import AuthoritiesList from '../components/Authorities/AuthoritiesList';
import './AuthoritiesPage.css';

const AuthoritiesPage = () => {
  // Mock data - in real app this would come from Redux
  const mockAuthorities = [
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
    },
    {
      id: 'auth-003',
      name: 'Drone Operator',
      role: 'OPERATOR',
      controlMode: 'AUTONOMOUS',
      permissions: ['RESOURCES']
    }
  ];

  return (
    <div className="authorities-page">
      <div className="page-header">
        <h1>Authorities</h1>
      </div>

      <AuthoritiesList authorities={mockAuthorities} />
    </div>
  );
};

export default AuthoritiesPage;

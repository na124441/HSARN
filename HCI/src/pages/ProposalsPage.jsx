// ProposalsPage.jsx
import React, { useState } from 'react';
import FilterBar from '../components/Proposals/FilterBar';
import ProposalTable from '../components/Proposals/ProposalTable';
import './ProposalsPage.css';

const ProposalsPage = ({ onProposalOpen }) => {
  const [filter, setFilter] = useState('All');
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [selectedProposals, setSelectedProposals] = useState([]);

  // Mock data - in real app this would come from Redux
  const mockProposals = [
    {
      id: 'prop-001',
      action: 'ENTER BUILDING B12',
      risk: 0.32,
      confidence: 0.75,
      deadline: new Date(Date.now() + 300000),
      controlMode: 'Human-Control',
      status: 'Pending'
    },
    {
      id: 'prop-002',
      action: 'SCAN AREA C',
      risk: 0.45,
      confidence: 0.62,
      deadline: new Date(Date.now() + 600000),
      controlMode: 'Assisted',
      status: 'Pending'
    },
    {
      id: 'prop-003',
      action: 'RESCUE VICTIM 3',
      risk: 0.61,
      confidence: 0.48,
      deadline: new Date(Date.now() + 270000),
      controlMode: 'Autonomous',
      status: 'Pending'
    },
    {
      id: 'prop-004',
      action: 'DELIVER SUPPLIES TO ZONE D',
      risk: 0.25,
      confidence: 0.85,
      deadline: new Date(Date.now() + 900000),
      controlMode: 'Assisted',
      status: 'Approved'
    }
  ];

  const filteredProposals = mockProposals.filter(proposal => {
    const matchesFilter = filter === 'All' || proposal.controlMode === filter;
    const matchesSearch = proposal.action.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  const totalPages = Math.ceil(filteredProposals.length / 10);
  const startIndex = (currentPage - 1) * 10;
  const paginatedProposals = filteredProposals.slice(startIndex, startIndex + 10);

  const handleSelectAll = (checked) => {
    if (checked) {
      setSelectedProposals(paginatedProposals.map(p => p.id));
    } else {
      setSelectedProposals([]);
    }
  };

  const handleSelectProposal = (id, checked) => {
    if (checked) {
      setSelectedProposals([...selectedProposals, id]);
    } else {
      setSelectedProposals(selectedProposals.filter(pid => pid !== id));
    }
  };

  return (
    <div className="proposals-page">
      <div className="page-header">
        <h1>Proposals</h1>
        <div className="bulk-actions">
          <span>{selectedProposals.length} selected</span>
          <button className="btn-secondary">Approve Selected</button>
          <button className="btn-danger">Reject Selected</button>
        </div>
      </div>

      <FilterBar
        filter={filter}
        searchTerm={searchTerm}
        onFilterChange={setFilter}
        onSearchChange={setSearchTerm}
      />

      <ProposalTable
        proposals={paginatedProposals}
        selectedProposals={selectedProposals}
        onSelectAll={handleSelectAll}
        onSelectProposal={handleSelectProposal}
        onOpenProposal={onProposalOpen}
      />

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

export default ProposalsPage;

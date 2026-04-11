import React from 'react';

const ProposalsCard = ({ data, onItemClick }) => {
  const { count, pendingProposals } = data;

  return (
    <div className="dashboard-card proposals-card">
      <h3>
        <i className="fas fa-list-check"></i> Proposals
        <span className="badge">{count}</span>
      </h3>
      <div className="proposals-list">
        {pendingProposals.slice(0, 3).map((proposal, index) => (
          <div
            key={proposal.id}
            className="proposal-item"
            onClick={() => onItemClick(proposal.id)}
          >
            <div className="proposal-action">{proposal.action}</div>
            <div className="proposal-deadline">
              <i className="fas fa-clock"></i>
              <CountdownTimer deadline={proposal.deadline} />
            </div>
          </div>
        ))}
        {pendingProposals.length === 0 && (
          <div className="no-proposals">No pending proposals</div>
        )}
      </div>
    </div>
  );
};

// Simple countdown timer component
const CountdownTimer = ({ deadline }) => {
  const [timeLeft, setTimeLeft] = React.useState('');

  React.useEffect(() => {
    const calculateTimeLeft = () => {
      const difference = new Date(deadline) - new Date();
      if (difference > 0) {
        const hours = Math.floor(difference / (1000 * 60 * 60));
        const minutes = Math.floor((difference % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((difference % (1000 * 60)) / 1000);
        return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
      }
      return 'EXPIRED';
    };

    setTimeLeft(calculateTimeLeft());
    const timer = setInterval(() => {
      setTimeLeft(calculateTimeLeft());
    }, 1000);

    return () => clearInterval(timer);
  }, [deadline]);

  return <span>{timeLeft}</span>;
};

export default ProposalsCard;

import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Sidebar.css';

const Sidebar = ({ isOpen, onToggle }) => {
  const location = useLocation();

  const menuItems = [
    { path: '/dashboard', icon: 'fas fa-tachometer-alt', label: 'Dashboard' },
    { path: '/proposals', icon: 'fas fa-list-check', label: 'Proposals' },
    { path: '/resources', icon: 'fas fa-robot', label: 'Resources' },
    { path: '/authorities', icon: 'fas fa-user-shield', label: 'Authorities' },
    { path: '/logs', icon: 'fas fa-file-lines', label: 'Logs' }
  ];

  return (
    <aside className={`sidebar ${isOpen ? 'open' : 'collapsed'}`}>
      <div className="sidebar-toggle" onClick={onToggle}>
        <i className={`fas ${isOpen ? 'fa-chevron-left' : 'fa-bars'}`}></i>
      </div>

      <nav className="sidebar-nav">
        <ul>
          {menuItems.map((item) => (
            <li key={item.path}>
              <Link
                to={item.path}
                className={location.pathname === item.path ? 'active' : ''}
              >
                <i className={item.icon}></i>
                {isOpen && <span>{item.label}</span>}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  );
};

export default Sidebar;

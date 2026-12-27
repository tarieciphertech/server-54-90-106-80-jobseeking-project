import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import Admin from './Admin';
import Intel from './Intel';
import './style.css';
import './admin.css';
import './intel.css';

const isIntel = window.location.pathname.startsWith('/intel') || window.location.hash.startsWith('#/intel');
const isAdmin = window.location.pathname.startsWith('/admin') || window.location.hash.startsWith('#/admin');
const Root = isIntel ? Intel : isAdmin ? Admin : App;
ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><Root /></React.StrictMode>);

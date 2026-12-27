import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import Admin from './Admin';
import './style.css';
import './admin.css';

const isAdmin = window.location.pathname.startsWith('/admin') || window.location.hash.startsWith('#/admin');
const Root = isAdmin ? Admin : App;
ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><Root /></React.StrictMode>);

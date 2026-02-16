// Suppress non-critical warnings BEFORE any imports
const originalWarn = console.warn;

console.warn = function(...args) {
  try {
    const message = String(args[0] || '');
    
    if (message.includes('Lit is in dev mode') ||
        message.includes('Multiple versions of Lit loaded') ||
        message.includes('React Router Future Flag Warning')) {
      return;
    }
  } catch (e) {
    // Ignore any errors in the filter itself
  }
  
  originalWarn.apply(console, args);
};

import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)

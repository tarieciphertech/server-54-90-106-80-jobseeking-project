/**
 * Font Loader - Handles online/offline font switching with fallbacks
 * Ensures the application works with or without internet connectivity
 */

(function() {
  'use strict';
  
  const FONT_TIMEOUT = 3000; // 3 seconds timeout for fonts
  const OFFLINE_CLASS = 'fonts-offline-mode';
  
  /**
   * Initialize font loading with fallback support
   */
  function initFontLoading() {
    const html = document.documentElement;
    let fontTimeout;
    
    // Start timeout for fonts
    fontTimeout = setTimeout(() => {
      switchToOfflineFonts('Font loading timeout');
    }, FONT_TIMEOUT);
    
    // Use FontFaceSet API if available (modern browsers)
    if ('fonts' in document && document.fonts) {
      document.fonts.ready.then(() => {
        clearTimeout(fontTimeout);
        html.classList.remove(OFFLINE_CLASS);
        logFontStatus('Online fonts loaded successfully');
      }).catch((error) => {
        switchToOfflineFonts(`Font loading error: ${error.message}`);
      });
    } else {
      // Fallback for older browsers - just remove timeout class
      logFontStatus('FontFaceSet API not available, using fallback fonts');
      clearTimeout(fontTimeout);
    }
    
    // Monitor font loading success via CSS check
    setTimeout(() => {
      if (!fontTimeout || clearTimeout(fontTimeout)) {
        clearTimeout(fontTimeout);
      }
    }, FONT_TIMEOUT + 100);
  }
  
  /**
   * Switch to offline fonts (system fonts)
   */
  function switchToOfflineFonts(reason) {
    const html = document.documentElement;
    html.classList.add(OFFLINE_CLASS);
    logFontStatus(`Offline mode: ${reason || 'System fonts active'}`);
  }
  
  /**
   * Log font status (can be extended for analytics)
   */
  function logFontStatus(message) {
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
      console.log(`[Font Loader] ${message}`);
    }
    // Could send to analytics: navigator.sendBeacon('/api/font-status', { message });
  }
  
  /**
   * Get current font loading mode
   */
  function getFontMode() {
    const html = document.documentElement;
    return html.classList.contains(OFFLINE_CLASS) ? 'offline' : 'online';
  }
  
  /**
   * Manually switch between font modes
   */
  window.toggleFontMode = function() {
    const html = document.documentElement;
    if (html.classList.contains(OFFLINE_CLASS)) {
      html.classList.remove(OFFLINE_CLASS);
      logFontStatus('Switched to online fonts');
    } else {
      html.classList.add(OFFLINE_CLASS);
      logFontStatus('Switched to offline fonts (system fonts)');
    }
  };
  
  /**
   * Get font loading info for debugging
   */
  window.getFontInfo = function() {
    return {
      mode: getFontMode(),
      fontsAPI: 'fonts' in document,
      status: document.fonts ? document.fonts.status : 'unavailable',
      userAgent: navigator.userAgent
    };
  };
  
  // Initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initFontLoading);
  } else {
    initFontLoading();
  }
})();

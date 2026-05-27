// Theme/background switcher
(function(){
  const BG_SELECT_ID = 'bg-select';
  const THEME_SELECT_ID = 'theme-mode-select';
  const LS_BG_KEY = 'site-bg';
  const LS_THEME_KEY = 'site-theme';

  function applyBg(cls){
    document.body.classList.remove('bg-default','bg-soft','bg-gradient','bg-pattern');
    if(!cls) cls = 'bg-default';
    document.body.classList.add(cls);
  }

  function applyThemeMode(mode){
    // mode: 'auto'|'light'|'dark'
    document.documentElement.classList.remove('theme-dark');
    if(mode === 'dark'){
      document.documentElement.classList.add('theme-dark');
    } else if(mode === 'auto'){
      const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
      if(prefersDark) document.documentElement.classList.add('theme-dark');
    }
  }

  function init(){
    // Background selector
    const bgSel = document.getElementById(BG_SELECT_ID);
    const savedBg = localStorage.getItem(LS_BG_KEY) || 'bg-default';
    if(bgSel){
      bgSel.value = savedBg;
      applyBg(savedBg);
      bgSel.addEventListener('change', function(e){
        const v = e.target.value;
        applyBg(v);
        localStorage.setItem(LS_BG_KEY, v);
      });
    }

    // Theme mode selector
    const themeSel = document.getElementById(THEME_SELECT_ID);
    const savedTheme = localStorage.getItem(LS_THEME_KEY) || 'auto';
    if(themeSel){
      themeSel.value = savedTheme;
      applyThemeMode(savedTheme);
      // listen for change
      themeSel.addEventListener('change', function(e){
        const v = e.target.value;
        localStorage.setItem(LS_THEME_KEY, v);
        applyThemeMode(v);
      });
    } else {
      // still apply auto-detect if no selector
      applyThemeMode(savedTheme);
    }

    // respond to system changes when in auto
    if(window.matchMedia){
      window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', e => {
        const current = localStorage.getItem(LS_THEME_KEY) || 'auto';
        if(current === 'auto') applyThemeMode('auto');
      });
    }
  }

  document.addEventListener('DOMContentLoaded', init);
})();

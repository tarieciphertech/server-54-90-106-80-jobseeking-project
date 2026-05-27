// Simple client-side i18n loader for elements with data-i18n
(function(){
  const LANG_KEY = 'site-lang';
  const SELECT_ID = 'lang-select';

  async function loadTranslations(lang){
    try{
      const res = await fetch(`/static/js/i18n/${lang}.json`);
      if(!res.ok) return null;
      return await res.json();
    }catch(e){
      return null;
    }
  }

  async function translatePage(lang){
    const dict = await loadTranslations(lang);
    if(!dict) return;
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.getAttribute('data-i18n');
      if(!key) return;
      const text = dict[key];
      if(text !== undefined){
        if(el.placeholder !== undefined && el.tagName.toLowerCase() === 'input'){
          el.placeholder = text;
        } else {
          el.innerText = text;
        }
      }
    });
  }

  async function init(){
    const sel = document.getElementById(SELECT_ID);
    const saved = localStorage.getItem(LANG_KEY) || 'en';
    if(sel){
      sel.value = saved;
      sel.addEventListener('change', async (e)=>{
        const v = e.target.value;
        localStorage.setItem(LANG_KEY, v);
        await translatePage(v);
      });
    }
    await translatePage(saved);
  }

  document.addEventListener('DOMContentLoaded', init);
})();

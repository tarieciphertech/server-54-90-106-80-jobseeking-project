// Toggle visibility for password fields
(function(){
  function toggleTargets(targets, show){
    targets.forEach(sel=>{
      try{
        document.querySelectorAll(sel).forEach(inp=>{
          if(inp && (inp.type === 'password' || inp.type === 'text')){
            inp.type = show ? 'text' : 'password';
          }
        });
      }catch(e){/* ignore invalid selectors */}
    });
  }

  function init(){
    document.querySelectorAll('.show-password-toggle').forEach(cb=>{
      cb.addEventListener('change', function(e){
        const targetsAttr = cb.getAttribute('data-targets') || '';
        const targets = targetsAttr.split(',').map(s=>s.trim()).filter(Boolean);
        toggleTargets(targets, cb.checked);
      });
    });
  }

  document.addEventListener('DOMContentLoaded', init);
})();

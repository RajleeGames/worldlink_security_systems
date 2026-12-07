(() => {
    const selectors = [...document.querySelectorAll('[data-wl-language]')];
    if (!selectors.length) return;
    function closeAll(except = null) { selectors.forEach(el => {if (el !== except) el.open = false;}); }
    selectors.forEach(el => {
        el.addEventListener('toggle', () => {if (el.open) closeAll(el);});
        el.addEventListener('keydown', e => {if (e.key === 'Escape' && el.open) {el.open = false; el.querySelector('summary').focus(); e.stopPropagation();}});
    });
    document.addEventListener('pointerdown', e => {if (!selectors.some(el => el.contains(e.target))) closeAll();});
    document.addEventListener('focusin', e => {if (!selectors.some(el => el.contains(e.target))) closeAll();});
})();

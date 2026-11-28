"use strict";

document.addEventListener("DOMContentLoaded", () => {
    setupWorldLinkLoader();
    setupWorldLinkSearch();
});


/* =========================================================
   PAGE LOADER
   ========================================================= */

function setupWorldLinkLoader() {
    const loader = document.getElementById(
        "wl-page-loader"
    );

    if (!loader) {
        return;
    }

    const startedAt = performance.now();
    const minimumDuration = 350;
    let hasHidden = false;

    function hideLoader() {
        if (hasHidden) {
            return;
        }

        hasHidden = true;

        const elapsed =
            performance.now() - startedAt;

        const remaining = Math.max(
            0,
            minimumDuration - elapsed
        );

        window.setTimeout(() => {
            loader.classList.add("is-hidden");

            window.setTimeout(() => {
                loader.remove();
            }, 300);
        }, remaining);
    }

    if (document.readyState === "complete") {
        hideLoader();
    } else {
        window.addEventListener(
            "load",
            hideLoader,
            {
                once: true,
            }
        );
    }

    /*
     * Loader safety fallback.
     */
    window.setTimeout(hideLoader, 4000);
}


/* =========================================================
   PREMIUM WEBSITE SEARCH
   ========================================================= */

function setupWorldLinkSearch() {
    const trigger = document.getElementById('wl-site-search-button');
    const layer = document.getElementById('wl-site-search');
    const input = document.getElementById('wl-site-search-input');
    const results = document.getElementById('wl-site-search-results');
    const empty = document.getElementById('wl-site-search-empty');
    if (!trigger || !layer || !input || !results || !empty) return;
    const panel = layer.querySelector('.wl-search-panel');
    if (!panel) return;
    const groups = [...layer.querySelectorAll('[data-search-group]')];
    const items = [...layer.querySelectorAll('[data-search-item]')];
    const chips = [...layer.querySelectorAll('[data-search-chip]')];
    const recent = document.getElementById('wl-search-recent');
    const recentItems = document.getElementById('wl-search-recent-items');
    const count = document.getElementById('wl-search-count');
    const title = document.getElementById('wl-search-section-title');
    const storageKey = 'worldlink_recent_searches';
    let selected = -1, opened = false, timer;
    const normalize = value => String(value || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/wi[\s-]*fi/g,'wifi').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
    const visible = () => items.filter(item => !item.hidden);
    function readRecent() {
        try { const value = JSON.parse(localStorage.getItem(storageKey) || '[]'); return Array.isArray(value) ? value.filter(x => typeof x === 'string').slice(0,5) : []; }
        catch { return []; }
    }
    function saveRecent(value) {
        try { localStorage.setItem(storageKey, JSON.stringify(value)); } catch {}
    }
    function renderRecent() {
        if (!recent || !recentItems) return;
        const values = readRecent();
        recentItems.replaceChildren();
        recent.hidden = !values.length;
        for (const value of values) {
            const b = document.createElement('button'); b.type = 'button'; b.textContent = value;
            b.addEventListener('click', () => {input.value=value; filter(); input.focus();});
            recentItems.append(b);
        }
    }
    function remember(value) {
        value = String(value || '').trim().slice(0,100);
        if (!value) return;
        saveRecent([value,...readRecent().filter(x => normalize(x) !== normalize(value))].slice(0,5));
    }
    function filter() {
        const q = normalize(input.value), tokens = q.split(' ').filter(Boolean);
        selected = -1;
        for (const item of items) {
            item.classList.remove('is-selected');
            const haystack = normalize(`${item.textContent} ${item.dataset.searchKeywords || ''}`);
            item.hidden = !tokens.every(token => haystack.includes(token));
        }
        for (const group of groups) group.hidden = ![...group.querySelectorAll('[data-search-item]')].some(x => !x.hidden);
        const n = visible().length;
        results.hidden = !n; empty.hidden = !!n;
        if (title) title.textContent = q ? 'Search results' : 'Explore WorldLink';
        if (count) count.textContent = q ? `${n} result${n === 1 ? '' : 's'}` : 'Services, software and company pages';
        chips.forEach(chip => chip.setAttribute('aria-pressed', String(!!q && normalize(chip.dataset.searchChip) === q)));
    }
    function closeDesktop() {
        document.querySelectorAll('[data-dropdown]').forEach(drop => {
            drop.classList.remove('is-open');
            drop.querySelector('[data-dropdown-trigger]')?.setAttribute('aria-expanded','false');
            const p = drop.querySelector('[data-dropdown-panel]'); if (p) p.hidden = true;
        });
        document.body.classList.remove('has-navigation-dropdown');
        const overlay = document.getElementById('site-nav-overlay');
        if (overlay) { overlay.setAttribute('aria-hidden','true'); overlay.tabIndex=-1; }
    }
    function open() {
        if (opened) {input.focus(); return;}
        clearTimeout(timer); opened=true;
        document.dispatchEvent(new CustomEvent('wl:close-navigation'));
        closeDesktop(); layer.hidden=false; layer.inert=false;
        layer.setAttribute('aria-hidden','false'); trigger.setAttribute('aria-expanded','true');
        document.body.classList.add('search-is-open');
        input.value=''; filter(); renderRecent(); panel.scrollTop=0;
        void layer.offsetWidth; layer.classList.add('is-visible'); input.focus({preventScroll:true});
    }
    function close({returnFocus=false,immediate=false}={}) {
        if (!opened && layer.hidden) return;
        opened=false; clearTimeout(timer);
        if (returnFocus) trigger.focus({preventScroll:true});
        else if (layer.contains(document.activeElement)) document.activeElement.blur();
        layer.inert=true; layer.classList.remove('is-visible'); layer.setAttribute('aria-hidden','true');
        trigger.setAttribute('aria-expanded','false'); document.body.classList.remove('search-is-open');
        const finish = () => {if (!opened) layer.hidden=true;};
        if (immediate || matchMedia('(prefers-reduced-motion: reduce)').matches) finish(); else timer=setTimeout(finish,220);
    }
    trigger.addEventListener('click', () => opened ? close({returnFocus:true}) : open());
    document.addEventListener('wl:close-search', () => close({immediate:true}));
    layer.querySelectorAll('[data-search-close]').forEach(b => b.addEventListener('click', () => close({returnFocus:true})));
    chips.forEach(b => b.addEventListener('click', () => {input.value=b.dataset.searchChip;filter();input.focus();}));
    document.getElementById('wl-search-clear-recent')?.addEventListener('click', () => {saveRecent([]);renderRecent();input.focus();});
    input.addEventListener('input', filter);
    input.addEventListener('keydown', event => {
        const list=visible(); if (!list.length) return;
        if (event.key==='ArrowDown' || event.key==='ArrowUp') {
            event.preventDefault();
            selected = event.key==='ArrowDown' ? (selected+1)%list.length : (selected<0?list.length-1:(selected-1+list.length)%list.length);
            items.forEach(x => x.classList.remove('is-selected')); list[selected].classList.add('is-selected');
            list[selected].scrollIntoView({block:'nearest',behavior:'instant'});
        } else if (event.key==='Enter') {event.preventDefault();(list[selected]||list[0]).click();}
    });
    items.forEach(item => item.addEventListener('click', () => {remember(input.value || item.querySelector('strong')?.textContent);close({immediate:true});}));
    document.addEventListener('keydown', event => {
        const typing = event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement || event.target?.isContentEditable;
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase()==='k' || event.key==='/' && !typing && !event.altKey && !event.ctrlKey && !event.metaKey) {event.preventDefault();open();return;}
        if (!opened) return;
        if (event.key==='Escape') {event.preventDefault();close({returnFocus:true});}
        if (event.key==='Tab') {
            const list=[...panel.querySelectorAll('a[href],button,input,summary')].filter(el => !el.disabled && el.getClientRects().length);
            if (!list.length) return;
            if (event.shiftKey && (document.activeElement===list[0] || !panel.contains(document.activeElement))) {event.preventDefault();list.at(-1).focus();}
            else if (!event.shiftKey && (document.activeElement===list.at(-1) || !panel.contains(document.activeElement))) {event.preventDefault();list[0].focus();}
        }
    });
    renderRecent();
}

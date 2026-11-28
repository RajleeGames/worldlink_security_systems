'use strict';
// Shop-specific behavior; no global navigation or payment changes.
document.addEventListener('DOMContentLoaded', () => {
  const root = document.querySelector('.wls-shop');
  if (!root) return;
  const dialog = root.querySelector('#wls-dialog');
  const panel = dialog?.querySelector('[data-wls-dialog-content]');
  const title = dialog?.querySelector('#wls-dialog-title');
  const toast = root.querySelector('.wls-toast');
  const products = [...root.querySelectorAll('[data-wls-product]')];
  const keys = {saved:'wl_shop_saved_v1', compare:'wl_shop_compare_v1', recent:'wl_shop_recent_v1'};
  const limits = {saved:50, compare:4, recent:6};
  const safeURL = (value) => {
    if (!value) return '';
    try { const url = new URL(value, window.location.origin); return ['https:','http:'].includes(url.protocol) && url.origin === window.location.origin ? url.href : ''; }
    catch (_) { return ''; }
  };
  const clean = (p) => {
    if (!p || typeof p !== 'object' || !/^\d+$/.test(String(p.id))) return null;
    const url = safeURL(p.url); if (!url || !p.name) return null;
    const value = {id:String(p.id),url,image:p.image ? safeURL(p.image):''};
    for (const key of ['name','brand','model','stock','description','price']) value[key]=String(p[key]||'').slice(0,500);
    return value;
  };
  function read(key) {
    try { const a=JSON.parse(localStorage.getItem(keys[key])||'[]'); return Array.isArray(a)?a.map(clean).filter(Boolean).slice(0,limits[key]):[]; }
    catch (_) { return []; }
  }
  const state = Object.fromEntries(Object.keys(keys).map(k=>[k,read(k)]));
  function persist(key) {try{localStorage.setItem(keys[key],JSON.stringify(state[key]));}catch(_){} }
  let timer;
  function announce(text) { if(!toast) return; clearTimeout(timer);toast.textContent=text;toast.hidden=false;timer=setTimeout(()=>{toast.hidden=true;},2400); }
  function refresh(){
    for(const k of ['saved','compare']) root.querySelectorAll(`[data-wls-count="${k}"]`).forEach(n=>n.textContent=state[k].length);
    products.forEach(card=>{ for(const [k,attr] of [['saved','save'],['compare','compare']]) card.querySelector(`[data-wls-${attr}]`)?.setAttribute('aria-pressed',String(state[k].some(p=>p.id===card.dataset.id))); });
  }
  function el(tag,text,cls){const n=document.createElement(tag);if(text!=null)n.textContent=text;if(cls)n.className=cls;return n;}
  function link(p,text='View product →'){const a=el('a',text);a.href=p.url;return a;}
  function picture(p){if(!p.image)return el('div','Image unavailable','wls-placeholder');const img=el('img');img.src=p.image;img.alt=p.name;img.loading='lazy';return img;}
  function row(p,key){const wrap=el('article',null,'wls-dialog-card');wrap.append(picture(p));const info=el('div');info.append(el('h3',p.name),el('p',p.price||'See current price'),el('p',p.stock),link(p));if(key){const b=el('button','Remove');b.type='button';b.addEventListener('click',()=>{state[key]=state[key].filter(x=>x.id!==p.id);persist(key);refresh();showCollection(key);});info.append(b);}wrap.append(info);return wrap;}
  let previousFocus;
  function open(name){if(!dialog||!panel||!title||typeof dialog.showModal!=='function')return false;title.textContent=name;panel.replaceChildren();if(!dialog.open){previousFocus=document.activeElement;dialog.showModal();}return true;}
  dialog?.querySelector('[data-wls-close]')?.addEventListener('click',()=>dialog.close());
  dialog?.addEventListener('click',e=>{if(e.target===dialog){const b=dialog.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close();}});
  dialog?.addEventListener('close',()=>previousFocus?.focus());
  function showCollection(key){if(!open(key==='saved'?'Saved products':'Compare products'))return;const items=state[key];if(!items.length){panel.append(el('p',key==='saved'?'Save products using the heart button.':'Choose up to four products to compare.'));return;}
    panel.append(el('p','Saved details are a snapshot. Open each product to confirm its latest price and availability.','wls-meta'));
    if(key==='saved'){items.forEach(p=>panel.append(row(p,key)));return;}
    const scroll=el('div',null,'wls-compare-scroll'),table=el('table',null,'wls-compare-table');const body=el('tbody');
    const head=el('tr');head.append(el('th','Product'));items.forEach(p=>{const th=el('th');th.append(picture(p),link(p,p.name));head.append(th);});body.append(head);
    for(const [label,k] of [['Brand','brand'],['Model','model'],['Price','price'],['Availability','stock'],['Overview','description']]){const tr=el('tr');const th=el('th',label);th.scope='row';tr.append(th);items.forEach(p=>tr.append(el('td',p[k]||'—')));body.append(tr);}
    const tr=el('tr');tr.append(el('th','Selection'));items.forEach(p=>{const td=el('td'),b=el('button','Remove');b.type='button';b.addEventListener('click',()=>{state.compare=state.compare.filter(x=>x.id!==p.id);persist('compare');refresh();showCollection('compare');});td.append(b);tr.append(td);});body.append(tr);table.append(body);scroll.append(table);panel.append(scroll);
  }
  function toggle(key,p){const existing=state[key].findIndex(x=>x.id===p.id);if(existing>=0){state[key].splice(existing,1);announce('Product removed.');}else{if(state[key].length>=limits[key]){announce(`Maximum ${limits[key]} products. Remove one first.`);return;}state[key].unshift(p);announce(key==='saved'?'Product saved.':'Product added to comparison.');}persist(key);refresh();}
  products.forEach(card=>{
    const p=clean(card.dataset);if(!p)return;
    // Refresh snapshots only for items present on the current page.
    for(const key of Object.keys(keys)){const i=state[key].findIndex(x=>x.id===p.id);if(i>=0){state[key][i]=p;persist(key);}}
    card.querySelector('[data-wls-save]')?.addEventListener('click',()=>toggle('saved',p));
    card.querySelector('[data-wls-compare]')?.addEventListener('click',()=>toggle('compare',p));
    card.querySelector('[data-wls-preview]')?.addEventListener('click',()=>{if(!open('Quick view'))return;panel.append(row(p),el('p',p.description));const a=link(p,'Full details and quotation →');a.className='wls-text-link';panel.append(a);});
    if(card.hasAttribute('data-wls-detail')){state.recent=[p,...state.recent.filter(x=>x.id!==p.id)].slice(0,limits.recent);persist('recent');}
  });
  root.querySelectorAll('[data-wls-open]').forEach(b=>b.addEventListener('click',()=>showCollection(b.dataset.wlsOpen)));
  const recent=root.querySelector('[data-wls-recent]');const list=recent?.querySelector('[data-wls-recent-list]');
  const detailId=root.querySelector('[data-wls-detail]')?.dataset.id;
  const history=state.recent.filter(p=>p.id!==detailId);
  if(list&&history.length){history.forEach(p=>list.append(row(p)));recent.hidden=false;}
  const gallery=root.querySelector('[data-gallery-main]');const zoom=root.querySelector('[data-wls-zoom]');
  root.querySelectorAll('[data-gallery-thumb]').forEach(b=>b.addEventListener('click',()=>{const src=safeURL(b.dataset.galleryThumb);if(!src||!gallery)return;gallery.src=src;gallery.alt=b.dataset.galleryAlt||'';if(zoom)zoom.href=src;root.querySelectorAll('[data-gallery-thumb]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));}));
  zoom?.addEventListener('click',e=>{if(!gallery||!open('Product photograph'))return;e.preventDefault();const img=el('img',null,'wls-zoom-image');img.src=gallery.src;img.alt=gallery.alt;panel.append(img);});
  const filter=root.querySelector('.wls-filter-panel');if(filter&&matchMedia('(max-width: 960px)').matches)filter.open=false;
  const viewButtons=[...root.querySelectorAll('[data-wls-view]')];
  function setView(view){root.classList.toggle('wls-list-view',view==='list');viewButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wlsView===view)));try{localStorage.setItem('wl_shop_layout',view);}catch(_){}}
  if(viewButtons.length){let v='grid';try{if(localStorage.getItem('wl_shop_layout')==='list')v='list';}catch(_){}setView(v);viewButtons.forEach(b=>b.addEventListener('click',()=>setView(b.dataset.wlsView)));}
  // Live search: abort outdated requests and never inject untrusted HTML.
  const bar=root.querySelector('.wls-storebar');
  const search=root.querySelector('#wls-search');
  const suggestions=root.querySelector('#wls-suggestions');
  const results=suggestions?.querySelector('[data-wls-suggest-results]');
  const heading=suggestions?.querySelector('.wls-suggest-heading');
  let searchTimer, controller, searchVersion=0;
  function hideSuggestions(){searchVersion++;clearTimeout(searchTimer);controller?.abort();if(suggestions)suggestions.hidden=true;search?.setAttribute('aria-expanded','false');}
  function revealSuggestions(){suggestions.hidden=false;search.setAttribute('aria-expanded','true');}
  async function runSearch(version){
    const q=search.value.trim();if(q.length<2||version!==searchVersion)return;
    controller=new AbortController();
    try{
      const url=new URL(bar.dataset.suggestUrl,location.origin);url.searchParams.set('q',q);
      const response=await fetch(url,{signal:controller.signal,credentials:'same-origin',headers:{Accept:'application/json'}});
      if(!response.ok)throw Error('Search unavailable');
      const data=await response.json();if(version!==searchVersion||search.value.trim()!==q)return;
      results.replaceChildren();let count=0;
      for(const p of data.results||[]){const href=safeURL(p.url);if(!href)continue;const a=el('a',null,'wls-suggest-row');a.href=href;
        a.append(picture({image:safeURL(p.image),name:p.name}));const copy=el('span');copy.append(el('strong',p.name),el('small',p.brand||p.model||''));a.append(copy,el('span',p.price||'View details'));results.append(a);count++;}
      heading.textContent=count?`${count} matching products`:'No matching products. Try another term.';revealSuggestions();
    }catch(error){if(error.name==='AbortError'||version!==searchVersion)return;results.replaceChildren();heading.textContent='Live search unavailable. Press Search to browse results.';revealSuggestions();}
  }
  if(search&&suggestions&&results&&heading&&bar?.dataset.suggestUrl){
    const queueSearch=()=>{hideSuggestions();if(search.value.trim().length<2)return;const version=searchVersion;searchTimer=setTimeout(()=>runSearch(version),250);};
    search.addEventListener('input',queueSearch);search.addEventListener('focus',queueSearch);
    search.addEventListener('keydown',e=>{if(e.key==='Escape'){hideSuggestions();}if(e.key==='ArrowDown'&&!suggestions.hidden){const first=results.querySelector('a');if(first){e.preventDefault();first.focus();}}});
    suggestions.addEventListener('keydown',e=>{const links=[...results.querySelectorAll('a')];const index=links.indexOf(document.activeElement);if(e.key==='Escape'){search.focus();hideSuggestions();}else if(['ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();const next=index+(e.key==='ArrowDown'?1:-1);if(next<0)search.focus();else links[Math.min(next,links.length-1)]?.focus();}});
    document.addEventListener('click',e=>{if(!e.target.closest('.wls-search-wrap'))hideSuggestions();});
    root.querySelector('.wls-search')?.addEventListener('submit',hideSuggestions);
  }
  // Native dialog drawer; the standard basket page remains a no-JS fallback.
  const drawer=root.querySelector('#wls-basket-drawer');
  const body=drawer?.querySelector('[data-wls-drawer-body]');
  const csrf=root.querySelector('#wls-api-csrf input[name=csrfmiddlewaretoken]')?.value;
  let drawerFocus,busy=false,lastPayload;
  function openDrawer(){if(!drawer||!body||typeof drawer.showModal!=='function')return false;hideSuggestions();if(!drawer.open){drawerFocus=document.activeElement;drawer.showModal();}return true;}
  function showDrawerError(message){if(!body)return;body.querySelector('.wls-drawer-error')?.remove();body.prepend(el('p',message,'wls-drawer-error'));}
  function renderBasket(data){lastPayload=data;root.querySelectorAll('[data-wls-basket-count]').forEach(n=>n.textContent=data.count);if(!body)return;body.replaceChildren();drawer.querySelector('[data-wls-estimate]').textContent=data.estimate;drawer.querySelector('[data-wls-estimate-label]').textContent=data.all_fixed?'Estimated equipment total':'Known fixed-price subtotal';
    for(const p of data.rows){const article=el('article',null,'wls-drawer-row');article.append(picture({image:safeURL(p.image),name:p.name}));const copy=el('div'),h=el('h3'),a=el('a',p.name);a.href=safeURL(p.url);h.append(a);copy.append(h,el('p',p.price+' · '+p.stock),el('p',p.subtotal));const controls=el('div',null,'wls-drawer-controls');
      for(const [label,action,quantity] of [['−','update',p.quantity-1],['+','update',p.quantity+1],['Remove','remove',1]]){const b=el('button',label);b.type='button';b.setAttribute('aria-label',`${label==='−'?'Decrease quantity':label==='+'?'Increase quantity':'Remove'} ${p.name}`);b.disabled=action==='update'&&(quantity<1||quantity>999);b.addEventListener('click',()=>changeBasket(action,p.id,quantity));controls.append(b);if(label==='−')controls.append(el('span',String(p.quantity)));}copy.append(controls);article.append(copy);body.append(article);}
    for(const id of data.missing||[]){const a=el('div',null,'wls-drawer-error');a.append(el('p','An item is no longer available.'));const b=el('button','Remove');b.type='button';b.addEventListener('click',()=>changeBasket('remove',id,1));a.append(b);body.append(a);}
    if(!data.rows.length&&!data.missing?.length)body.append(el('p','Your basket is empty. Add equipment to get started.','wls-empty'));
  }
  async function changeBasket(action,id,quantity,source){if(busy)return;busy=true;if(source)source.disabled=true;drawer?.setAttribute('aria-busy','true');
    try{const options={credentials:'same-origin',headers:{Accept:'application/json'}};if(action){options.method='POST';options.headers['X-CSRFToken']=csrf;options.body=new URLSearchParams({action,product_id:String(id),quantity:String(quantity)});}
      const response=await fetch(bar.dataset.basketUrl,options);const data=await response.json();if(!response.ok)throw Error(data.error||'Could not update the basket.');renderBasket(data);if(action==='add')announce('Added to your basket.');
    }catch(error){showDrawerError(error.message||'Unable to connect. Open the basket page to verify your items before retrying.');}
    finally{busy=false;drawer?.removeAttribute('aria-busy');if(source)source.disabled=false;}
  }
  if(drawer&&body&&bar?.dataset.basketUrl&&csrf&&typeof drawer.showModal==='function'){
    drawer.querySelectorAll('[data-wls-drawer-close]').forEach(b=>b.addEventListener('click',()=>drawer.close()));drawer.addEventListener('close',()=>drawerFocus?.focus());drawer.addEventListener('click',e=>{if(e.target===drawer){const b=drawer.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)drawer.close();}});
    root.querySelectorAll('.wls-basket-link').forEach(a=>a.addEventListener('click',e=>{if(root.querySelector('.wls-basket-items'))return;if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;if(!openDrawer())return;e.preventDefault();if(lastPayload)renderBasket(lastPayload);else body.textContent='Loading basket…';changeBasket();}));
    root.querySelectorAll('.wls-card-quote,.wls-detail-add').forEach(form=>form.addEventListener('submit',e=>{if(busy){e.preventDefault();return;}if(!openDrawer())return;e.preventDefault();const data=new FormData(form);body.textContent='Updating basket…';changeBasket('add',data.get('product_id'),data.get('quantity')||1,form.querySelector('button[type=submit]'));}));
  }
  const dock=root.querySelector('.wls-mobile-dock');if(dock)dock.hidden=false;
  root.querySelector('[data-wls-focus-search]')?.addEventListener('click',()=>{search?.scrollIntoView({block:'center'});search?.focus();});
  root.querySelector('[data-wls-categories]')?.addEventListener('click',e=>{if(!filter)return;e.preventDefault();filter.open=true;filter.scrollIntoView({block:'start'});filter.querySelector('summary')?.focus({preventScroll:true});});
  if(filter&&location.hash==='#shop-filters')filter.open=true;
  root.querySelector('[data-wls-submit-request]')?.addEventListener('submit',e=>{const b=e.currentTarget.querySelector('button[type=submit]');if(b){if(b.disabled){e.preventDefault();return;}b.disabled=true;b.textContent='Sending your request…';}});
  window.addEventListener('pageshow',e=>{if(e.persisted){const b=root.querySelector('[data-wls-submit-request] button[type=submit]');if(b){b.disabled=false;b.textContent='Submit order request';}}});
  refresh();
});

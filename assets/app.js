
(function(){
var mt=document.getElementById('menuToggle'),dr=document.getElementById('drawer');
if(mt&&dr){mt.addEventListener('click',function(){var open=dr.hidden;dr.hidden=!open;mt.setAttribute('aria-expanded',open);});}
var st=document.getElementById('searchToggle'),sb=document.getElementById('searchbar'),q=document.getElementById('q'),sug=document.getElementById('suggestions'),idx=null;
function loadIdx(){if(idx)return Promise.resolve(idx);return fetch('/assets/search-index.json').then(function(r){return r.json()}).then(function(d){idx=d;return d}).catch(function(){return[]});}
if(st&&sb){st.addEventListener('click',function(){var open=sb.hidden;sb.hidden=!open;st.setAttribute('aria-expanded',open);if(open&&q)q.focus();loadIdx();});}
if(q&&sug){q.addEventListener('input',function(){var v=q.value.trim().toLowerCase();if(v.length<2){sug.innerHTML='';return;}loadIdx().then(function(d){var m=d.filter(function(x){return (x.title+' '+x.category+' '+x.desc).toLowerCase().indexOf(v)>-1}).slice(0,6);sug.innerHTML=m.length?m.map(function(x){return '<a href="'+x.url+'"><strong>'+x.title+'</strong><br><small>'+x.category+'</small></a>'}).join(''):'<p>No matches yet. Try: mold, basement, flood, insurance.</p>';});});}

// Dropdowns: click toggle, Escape, outside click
document.querySelectorAll('.has-drop .navbtn').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();var p=b.parentElement,was=p.classList.contains('open');document.querySelectorAll('.has-drop.open').forEach(function(x){x.classList.remove('open');x.querySelector('.navbtn').setAttribute('aria-expanded','false')});if(!was){p.classList.add('open');b.setAttribute('aria-expanded','true');}});});
document.addEventListener('click',function(){document.querySelectorAll('.has-drop.open').forEach(function(x){x.classList.remove('open');x.querySelector('.navbtn').setAttribute('aria-expanded','false')});});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){document.querySelectorAll('.has-drop.open').forEach(function(x){x.classList.remove('open');x.querySelector('.navbtn').setAttribute('aria-expanded','false')});}});
// Mobile accordions
document.querySelectorAll('.acc-btn').forEach(function(b){b.addEventListener('click',function(){var p=b.parentElement,o=p.classList.toggle('open');b.setAttribute('aria-expanded',o);});});
// Scroll reveal
var rvEls=document.querySelectorAll('.section h2,.card,.cat-tile,.stat,.split img,.tool');
rvEls.forEach(function(el){el.classList.add('rv')});
if('IntersectionObserver' in window){var ro=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');ro.unobserve(e.target);}});},{threshold:.12});rvEls.forEach(function(el){ro.observe(el)});}else{rvEls.forEach(function(el){el.classList.add('in')});}
// Animated counters (real counts only)
document.querySelectorAll('[data-count]').forEach(function(el){var target=+el.dataset.count;if(!('IntersectionObserver' in window)){el.textContent=target;return;}
var co=new IntersectionObserver(function(es){if(!es[0].isIntersecting)return;co.disconnect();var start=null;function step(ts){if(!start)start=ts;var p=Math.min(1,(ts-start)/1200);el.textContent=Math.round(target*p);if(p<1)requestAnimationFrame(step);}requestAnimationFrame(step);},{threshold:.4});co.observe(el);});
// Back to top
var tt=document.getElementById('toTop');
if(tt){window.addEventListener('scroll',function(){tt.classList.toggle('show',window.scrollY>600)},{passive:true});tt.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});}

document.querySelectorAll('.has-mega .navbtn').forEach(function(b){b.addEventListener('click',function(){var p=b.parentElement,o=p.classList.toggle('open');b.setAttribute('aria-expanded',o);});});
var bar=document.getElementById('progress');
window.addEventListener('scroll',function(){var h=document.documentElement;var p=h.scrollTop/(h.scrollHeight-h.clientHeight||1);if(bar)bar.style.width=(p*100)+'%';},{passive:true});
var tocLinks=document.querySelectorAll('.toc a');
if(tocLinks.length&&'IntersectionObserver' in window){var obs=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){tocLinks.forEach(function(a){a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id)});}});},{rootMargin:'-20% 0px -70% 0px'});document.querySelectorAll('.prose h2[id]').forEach(function(h){obs.observe(h)});}
// Group D share bar: Facebook, LinkedIn, WhatsApp, X, copy link (real URLs only)
(function(){var h=document.querySelector('main h1')||document.querySelector('h1');if(!h||document.querySelector('.sharebar'))return;
var seg=location.pathname.split('/').filter(Boolean);if(seg.length<2)return;
var u=encodeURIComponent(location.href),t=encodeURIComponent(document.title);
var bar=document.createElement('nav');bar.className='sharebar';bar.setAttribute('aria-label','Share this page');
bar.innerHTML='<span>Share:</span> <a target="_blank" rel="noopener noreferrer" href="https://www.facebook.com/sharer/sharer.php?u='+u+'">Facebook</a> <a target="_blank" rel="noopener noreferrer" href="https://www.linkedin.com/sharing/share-offsite/?url='+u+'">LinkedIn</a> <a target="_blank" rel="noopener noreferrer" href="https://wa.me/?text='+t+'%20'+u+'">WhatsApp</a> <a target="_blank" rel="noopener noreferrer" href="https://twitter.com/intent/tweet?text='+t+'&url='+u+'">X</a> <button type="button" class="share-copy">Copy link</button> <span class="share-msg" role="status"></span>';
h.insertAdjacentElement('afterend',bar);
bar.querySelector('.share-copy').addEventListener('click',function(){var m=bar.querySelector('.share-msg');
if(navigator.clipboard){navigator.clipboard.writeText(location.href).then(function(){m.textContent='Link copied'}).catch(function(){m.textContent=location.href})}else{m.textContent=location.href}});})();
// Recently visited (this browser only, no tracking sent anywhere)
(function(){try{var k='recently-visited',list=JSON.parse(localStorage.getItem(k)||'[]');
var seg=location.pathname.split('/').filter(Boolean);
if(seg.length>=2){list=list.filter(function(x){return x.u!==location.pathname});
list.unshift({u:location.pathname,t:document.title.split('|')[0].trim()});list=list.slice(0,6);
localStorage.setItem(k,JSON.stringify(list));}
var others=list.filter(function(x){return x.u!==location.pathname}).slice(0,4);
var anchor=document.querySelector('.sharebar');
if(others.length&&anchor){var nav=document.createElement('nav');nav.className='sharebar';nav.setAttribute('aria-label','Recently visited');
nav.innerHTML='<span>Recently visited:</span> '+others.map(function(x){var a=document.createElement('a');a.href=x.u;a.textContent=x.t;return a.outerHTML}).join(' ');
anchor.insertAdjacentElement('afterend',nav);}}catch(e){}})();
// Ctrl/Cmd+K command search + save for later (local only)
(function(){document.addEventListener('keydown',function(e){
if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();
var b=document.querySelector('[data-search-open],#searchToggle,.icon-btn[href="/search/"]');
if(b){b.click();return;} location.href='/search/';}});
var bar=document.querySelector('.sharebar');if(!bar)return;
var btn=document.createElement('button');btn.type='button';
function saved(){try{return JSON.parse(localStorage.getItem('saved-pages')||'[]')}catch(e){return[]}}
function label(){btn.textContent=saved().some(function(x){return x.u===location.pathname})?'Saved':'Save for later'}
label();btn.addEventListener('click',function(){var l=saved();
if(l.some(function(x){return x.u===location.pathname})){l=l.filter(function(x){return x.u!==location.pathname})}
else{l.unshift({u:location.pathname,t:document.title.split('|')[0].trim()});l=l.slice(0,30)}
try{localStorage.setItem('saved-pages',JSON.stringify(l))}catch(e){} label();});
bar.appendChild(btn);})();
})();

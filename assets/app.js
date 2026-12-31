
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
})();

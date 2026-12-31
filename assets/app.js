
(function(){
var mt=document.getElementById('menuToggle'),dr=document.getElementById('drawer');
if(mt&&dr){mt.addEventListener('click',function(){var open=dr.hidden;dr.hidden=!open;mt.setAttribute('aria-expanded',open);});}
var st=document.getElementById('searchToggle'),sb=document.getElementById('searchbar'),q=document.getElementById('q'),sug=document.getElementById('suggestions'),idx=null;
function loadIdx(){if(idx)return Promise.resolve(idx);return fetch('/assets/search-index.json').then(function(r){return r.json()}).then(function(d){idx=d;return d}).catch(function(){return[]});}
if(st&&sb){st.addEventListener('click',function(){var open=sb.hidden;sb.hidden=!open;st.setAttribute('aria-expanded',open);if(open&&q)q.focus();loadIdx();});}
if(q&&sug){q.addEventListener('input',function(){var v=q.value.trim().toLowerCase();if(v.length<2){sug.innerHTML='';return;}loadIdx().then(function(d){var m=d.filter(function(x){return (x.title+' '+x.category+' '+x.desc).toLowerCase().indexOf(v)>-1}).slice(0,6);sug.innerHTML=m.length?m.map(function(x){return '<a href="'+x.url+'"><strong>'+x.title+'</strong><br><small>'+x.category+'</small></a>'}).join(''):'<p>No matches yet. Try: mold, basement, flood, insurance.</p>';});});}
document.querySelectorAll('.has-mega .navbtn').forEach(function(b){b.addEventListener('click',function(){var p=b.parentElement,o=p.classList.toggle('open');b.setAttribute('aria-expanded',o);});});
var bar=document.getElementById('progress');
window.addEventListener('scroll',function(){var h=document.documentElement;var p=h.scrollTop/(h.scrollHeight-h.clientHeight||1);if(bar)bar.style.width=(p*100)+'%';},{passive:true});
var tocLinks=document.querySelectorAll('.toc a');
if(tocLinks.length&&'IntersectionObserver' in window){var obs=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){tocLinks.forEach(function(a){a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id)});}});},{rootMargin:'-20% 0px -70% 0px'});document.querySelectorAll('.prose h2[id]').forEach(function(h){obs.observe(h)});}
})();

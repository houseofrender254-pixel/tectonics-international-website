(()=>{'use strict';
const root=document.querySelector('[data-geographical-index]');if(!root)return;
const panels=[...root.querySelectorAll('[data-country-panel]')],choices=[...root.querySelectorAll('[data-country-select]')],regions=[...root.querySelectorAll('[data-region-filter]')],city=root.querySelector('[data-atlas-locality]'),query=root.querySelector('input[data-atlas-search]'),precision=root.querySelector('[data-atlas-precision]'),unlocated=root.querySelector('[data-atlas-unlocated-panel]'),status=root.querySelector('[data-regional-status]');
const params=new URLSearchParams(location.search),codes=new Set(panels.map(p=>p.dataset.countryPanel)),cities=new Set([...city.options].map(o=>o.value));
let selected=codes.has(params.get('country'))?params.get('country'):'',region='',locality=cities.has(params.get('city'))?params.get('city'):'';
if(locality)selected=city.querySelector('option[value="'+CSS.escape(locality)+'"]').dataset.country;
if(['locality','country','unlocated'].includes(params.get('precision')))precision.value=params.get('precision');
const norm=t=>(t||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
function render(){let groups=0,records=0,countries=0,extra=0;const words=norm(query.value).split(/\s+/).filter(Boolean),kind=precision.value,match=e=>words.every(w=>norm(e.dataset.atlasSearch).includes(w));
for(const p of panels){let count=0;const eligible=(!selected||p.dataset.countryPanel===selected)&&(!region||p.dataset.region===region)&&kind!=='unlocated';
for(const card of p.querySelectorAll('[data-atlas-group]')){const keys=card.dataset.atlasLocalities.split(' ').filter(Boolean);const ok=eligible&&(!locality||keys.includes(locality))&&(kind!=='locality'||keys.length>0)&&(kind!=='country'||!keys.length)&&match(card);card.hidden=!ok;if(ok){count++;groups++;records+=Number(card.dataset.atlasRecordCount)}}p.hidden=!count;if(count)countries++}
for(const card of unlocated.querySelectorAll('[data-atlas-unlocated]')){const ok=!selected&&!region&&!locality&&(!kind||kind==='unlocated')&&match(card);card.hidden=!ok;if(ok)extra++}unlocated.hidden=!extra;
choices.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.countrySelect===selected)));regions.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.regionFilter===region)));city.value=locality;
status.textContent=countries+' countries · '+groups+' portfolio references ('+records+' entries) · '+extra+' additional works'+(!groups&&!extra?' · No matching projects.':'');
}
choices.forEach(b=>b.addEventListener('click',()=>{selected=b.dataset.countrySelect;region='';locality='';precision.value='';render()}));
regions.forEach(b=>b.addEventListener('click',()=>{region=b.dataset.regionFilter;selected='';locality='';precision.value='';render()}));
city.addEventListener('change',()=>{locality=city.value;selected=locality?city.selectedOptions[0].dataset.country:'';region='';precision.value='';render()});
query.addEventListener('input',render);precision.addEventListener('change',()=>{if(precision.value==='unlocated'){selected='';region='';locality=''}render()});
root.querySelector('[data-atlas-clear]').addEventListener('click',()=>{selected=region=locality='';query.value=precision.value='';render();history.replaceState(null,'',location.pathname)});
render();
})();
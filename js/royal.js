'use strict';
const $ = s => document.querySelector(s);
const all = s => [...document.querySelectorAll(s)];
const page = document.body.dataset.page;
const params = new URLSearchParams(location.search);
const data = window.tripData;
const today = new Intl.DateTimeFormat('sv-SE', {timeZone:'Europe/Podgorica'}).format(new Date());
const isDate = d => /^\d{4}-\d{2}-\d{2}$/.test(d) && d >= today;
const chosenDate = isDate(params.get('date')) ? params.get('date') : '';
const initialTown = ({'tours-kotor':'Kotor','tours-budva':'Budva','tours-bar':'Bar','tours-perast':'Perast','tours-tivat':'Tivat','tours-ulcinj':'Ulcinj'})[page] || params.get('from') || '';
const group = /^([1-9]\d{0,2})$/.test(params.get('guests')) ? params.get('guests') : '2';
all('input[type=date]').forEach(input=>{input.min=today;input.value=chosenDate});
const nav = $('#nav'), menu = $('.menu');
function toggle(open){
  nav.classList.toggle('open',open);
  menu.setAttribute('aria-expanded',String(open));
  if(open) nav.querySelector('a').focus();
}
menu.onclick=()=>toggle(!nav.classList.contains('open'));
document.addEventListener('click',e=>{if(!e.target.closest('.nav') || e.target.closest('.nav a'))toggle(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){toggle(false);menu.focus()}});
nav.addEventListener('focusout',e=>{if(e.relatedTarget && !nav.contains(e.relatedTarget)&&!menu.contains(e.relatedTarget))toggle(false)});
const current=nav.querySelector('a[href="'+page+'.html"]');
if(current)current.setAttribute('aria-current','page');
const storage={
  read(){try{return localStorage.getItem('royal.analytics')}catch{return null}},
  write(v){try{localStorage.setItem('royal.analytics',v)}catch{}}
};
const ga='G-C7H2B0T355';
function allowAnalytics(){
  if(window.gtag || storage.read()!=='on'||!['royalservices.me','www.royalservices.me'].includes(location.hostname))return;
  window.dataLayer=[];
  window.gtag=function(){window.dataLayer.push(arguments)};
  const script=document.createElement('script');
  script.async=true;script.src='https://www.googletagmanager.com/gtag/js?id='+ga;
  window.gtag('js',new Date());
  window.gtag('config',ga,{page_location:location.origin+location.pathname,allow_google_signals:false,allow_ad_personalization_signals:false});
  document.head.append(script);
}
function track(name,info={}){if(storage.read()==='on')window.gtag?.('event',name,{page_type:page,...info})}
allowAnalytics();
if(data[page])track('tour_view');
const preferences=$('#preferences');
all('[data-consent]').forEach(b=>b.onclick=()=>preferences.showModal());
all('[data-choice]').forEach(b=>b.onclick=()=>{
  const v=b.dataset.choice;
  storage.write(v);preferences.close();
  if(v==='on')allowAnalytics();
  else{
    window['ga-disable-'+ga]=true;
    document.cookie.split(';').map(x=>x.trim().split('=')[0]).filter(k=>/^_ga($|_)/.test(k)).forEach(k=>{
      for(const suffix of ['','; domain=royalservices.me','; domain='+location.hostname]) document.cookie=k+'=; max-age=0; path=/'+suffix;
    });
    if(window.gtag)location.reload();
  }
});
all('dialog').forEach(d=>d.addEventListener('click',e=>{
  const r=d.getBoundingClientRect();
  if(e.target===d && (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))d.close()
}));
const finder=$('.finder');
if(finder){
  const slides=[['kotor-bay','Bay of Kotor','Red rooftops on the Bay of Kotor'],['durmitor','Durmitor','Black Lake beneath Durmitor'],['tours-budva','Sveti Stefan','The islet of Sveti Stefan']];
  let i=0;
  all('[data-slide]').forEach(b=>b.onclick=()=>{
    i=(i+Number(b.dataset.slide)+slides.length)%slides.length;
    const [k,t,a]=slides[i],img=$('.hero>img');
    img.srcset='assets/'+k+'-640.webp 640w, assets/'+k+'-1600.webp 1600w';
    img.src='assets/'+k+'-1600.webp';img.alt=a;$('.slide span').textContent=t;
  });
  finder.onsubmit=e=>{
    e.preventDefault();
    track('tour_search');
    location.href='tours.html?'+new URLSearchParams(new FormData(finder));
  };
}
const filter=$('.filters');
const selectTown=$('#departure');
const tripdate=$('#tripdate');
const choice=(name)=>filter?.querySelector('[name="'+name+'"]')?.value || '';
function applyFilters(){
  const town=filter?choice('from'):initialTown;
  const kind=choice('kind'), hrs=choice('hours');
  const priceSelect=filter?.querySelector('[name=price]');
  if(priceSelect){
    priceSelect.disabled=kind==='Private';
    if(priceSelect.disabled)priceSelect.value='quote';
    else if(priceSelect.dataset.auto==='yes')priceSelect.value='';
    priceSelect.dataset.auto=priceSelect.disabled?'yes':'no';
  }
  const price=choice('price');
  let count=0;
  all('.card[data-key]').forEach(card=>{
    const key=card.dataset.key, r=data[key];
    const matches=r.departures.filter(row=>{
      const bounds=row.hours.split('–').map(Number);
      return (!town || town===row.town) && (kind==='Private' || !price || (price==='quote'?!row.eur:row.eur && Number(row.eur)<=Number(price))) &&
        (!hrs || (row.hours && (hrs==='short'?bounds[0]<=6:bounds.at(-1)>6)));
    });
    const visible=matches.length && (!kind || r.kind===kind || kind==='Private' || (kind==='Group' && r.kind!=='Private'));
    card.hidden=!!filter&&!visible;
    if(card.hidden)return;
    count++;
    const rows=matches.length?matches:r.departures;
    const hours=rows.flatMap(x=>x.hours?x.hours.split('–').map(Number):[]);
    const lo=Math.min(...hours),hi=Math.max(...hours);
    const rates=rows.filter(x=>x.eur).map(x=>Number(x.eur));
    const quote=kind==='Private'||page==='private-tours';
    card.querySelector('[data-hours]').textContent=hours.length?(lo===hi?lo:lo+'–'+hi)+' hours':'Flexible';
    card.querySelector('[data-price]').innerHTML=(!quote&&rates.length)?(town?'':'From ')+'<strong>€'+Math.min(...rates)+'</strong> / person':'Request a quote';
    card.querySelector('[data-towns]').textContent=rows.map(r=>r.town).join(', ');
    const args=new URLSearchParams();
    if(town && matches.length)args.set('from',town);
    const selectedDate = filter?choice('date'):tripdate?.value??chosenDate;
    if(selectedDate)args.set('date',selectedDate);
    if(params.has('guests'))args.set('guests',group);
    if(kind==='Group'||kind==='Private')args.set('format',kind);
    if(page==='shared-tours')args.set('format','Group');
    card.href=key+'.html'+(args.size?'?'+args:'');
  });
  if(filter){
    $('#count').textContent=count+' tour'+(count===1?'':'s')+(town?' from '+town:'');
    $('#empty').hidden=count>0;
    const q=new URLSearchParams();
    for(const input of filter.querySelectorAll('input,select'))if(input.value)q.set(input.name,input.value);
    if(params.has('guests'))q.set('guests',group);
    history.replaceState(null,'',location.pathname+(q.size?'?'+q:''));
  }
}
if(filter){
  for(const s of filter.querySelectorAll('select')){
    const val=params.get(s.name);
    if([...s.options].some(o=>o.value===val))s.value=val;
  }
  filter.onchange=applyFilters;
  $('#reset').onclick=()=>{filter.querySelectorAll('select,input').forEach(s=>s.value='');applyFilters()};
}
applyFilters();
if(selectTown){
  const r=data[page];
  if(r.departures.some(d=>d.town===initialTown))selectTown.value=initialTown;
  const updateTrip=()=>{
    const d=r.departures.find(row=>row.town===selectTown.value);
    $('[data-cost]').textContent=d.eur && params.get('format')!=='Private'?'€'+d.eur+' per person':'Request a quote';
    const instant=$('#instant');
    instant.hidden=!d.checkout || params.get('format')==='Private';
    if(!instant.hidden){
      instant.href=d.checkout;
      instant.onclick=()=>track('checkout_start',{tour_id:page});
    }else instant.removeAttribute('href');
    const msg='Hello Royal Services! I’m interested in '+r.name+' from '+d.town+(tripdate.value?' on '+tripdate.value:'')+' for '+group+' guests. Can we check availability?';
    $('aside .wa').href='https://wa.me/38267573413?text='+encodeURIComponent(msg);
    applyFilters();
  };
  selectTown.onchange=tripdate.onchange=updateTrip;updateTrip();
}
const request=$('#request'),book=$('#book'),fields=request.elements;
function locationKey(value){
  return value.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
}
function refreshFare(){
  const pickup=locationKey(fields.town.value);
  const destination=locationKey(fields.destination.value);
  const airport=Object.keys(window.transferData).find(a=>locationKey(a)===pickup);
  const fares=window.transferData[airport];
  const route=fares && Object.keys(fares).find(place=>{
    const key=locationKey(place);
    return key===destination || key.split(' / ').includes(destination);
  });
  const price=route && fields.trip.value==='Airport transfer' && fares[route][fields.vehicle.value];
  fields.fare.value=price||'';
  fields.fare.parentElement.hidden=!price;
}
function service(){
  const trip=fields.trip.value;
  const transfer=trip.toLowerCase().includes('transfer');
  $('#flight').hidden=!transfer;
  fields.destination.required=transfer;
  fields.format.parentElement.hidden=transfer;
  const route=Object.values(data).find(r=>r.name===trip);
  if(route?.kind==='Private')fields.format.value='Private';
  else if(['Shared tour','Private or multi-day trip'].includes(trip))fields.format.value=trip==='Shared tour'?'Group':'Private';
  $('#ship').open=trip.includes('shore excursion');
  if(trip.includes('shore excursion'))fields.town.value=trip.split(' ')[0];
}
function refreshTotal(){
  refreshFare();
  const trip=Object.values(data).find(r=>r.name===fields.trip.value);
  const selected=trip?.departures.find(d=>d.town===fields.town.value.trim());
  const test=$('#testcheckout');
  test.hidden=!selected?.eur || fields.format.value!=='Group' || !fields.guests.validity.valid;
  if(!test.hidden)$('#testprice').textContent=fields.guests.value+' × €'+selected.eur+' = €'+(Number(fields.guests.value)*Number(selected.eur))+' · sample group total before extras';
}
fields.trip.onchange=()=>{service();refreshTotal()};
request.addEventListener('input',refreshTotal);
function townIsShared(name){
  return Object.values(data).some(trip=>trip.name===name&&trip.departures.some(row=>row.town===fields.town.value));
}
if(book)$('.close').onclick=()=>book.close();
all('[data-book]').forEach(b=>b.onclick=e=>{
  e.preventDefault();
  const key=b.dataset.book || (data[page]?page:'');
  const name=data[key]?.name||key;
  if(name && fields.trip.value!==name && !townIsShared(name))fields.town.value='';
  if(name)fields.trip.value=name;
  if(!name&&!fields.trip.value){
    if(page==='shared-tours')fields.trip.value='Shared tour';
    if(page.includes('transfers'))fields.trip.value=page==='airport-transfers'?'Airport transfer':'Private transfer';
    if(page==='private-tours')fields.trip.value='Private or multi-day trip';
  }
  const town=selectTown?.value||(filter?choice('from'):finder?.elements.from.value||initialTown);
  if(town)fields.town.value=town;
  if(b.dataset.airport){
    fields.town.value=b.dataset.airport;
    fields.destination.value=b.dataset.destination;
    fields.vehicle.value=b.dataset.vehicle;
  }else if(b.dataset.book.includes('transfer')){
    fields.town.value=fields.destination.value=fields.vehicle.value='';
  }
  const date=tripdate?.value || (filter?choice('date'):finder?.elements.date.value||chosenDate);
  if(date)fields.date.value=date;
  if(!request.dataset.opened||finder)fields.guests.value=finder?.elements.guests.value||group;
  request.dataset.opened='yes';
  const format=params.get('format');
  if(data[key])fields.format.value=['Private','Group'].includes(format)?format:(data[key].kind==='Private'?'Private':'Group');
  if(page==='shared-tours')fields.format.value='Group';
  if(page==='private-tours')fields.format.value='Private';
  $('#status').textContent='';
  service();refreshTotal();track('booking_start',{tour_id:data[key]?key:page});
  if(book){book.showModal();book.scrollTop=0}else fields.trip.focus();
});
all('a[href^="https://wa.me/"]').forEach(a=>a.addEventListener('click',()=>track('whatsapp_click')));
if(['127.0.0.1','localhost'].includes(location.hostname)&&location.port==='8088')$('#sandbox').hidden=false;
request.onsubmit=async e=>{
  e.preventDefault();
  if(fields.website.value)return;
  refreshFare();
  const labels={trip:'Trip',format:'Tour format',town:'Departure',date:'Date',guests:'Travellers',pickup:'Pickup',language:'Language',destination:'Destination',vehicle:'Vehicle',fare:'Listed price incl. VAT',time:'Pickup time',flight:'Flight and bags',ship:'Ship',dock:'Docking',back:'All aboard',guest:'Name',contact:'Reply to',notes:'Notes'};
  const lines=['Hello Royal Services, please check availability and send me a total price.'];
  for(const [key,label] of Object.entries(labels)){
    if(fields[key].closest('[hidden]')||fields[key].closest('details:not([open])'))continue;
    const value=fields[key].value.trim();
    if(value)lines.push(label+': '+value);
  }
  const text=lines.join('\n');
  const method=e.submitter?.value||'copy';
  const status=$('#status');status.textContent='';
  if(method==='test-failure'){
    status.textContent='Test payment declined. No booking was created and no money was taken.';
    return;
  }
  if(method==='test'||method==='test-success'){
    e.submitter.disabled=true;
    try {
      if(fields.website.value)return;
      const details=Object.fromEntries([...new FormData(request)].filter(([key])=>!fields[key].closest('[hidden],details:not([open])')));
      const response=await fetch('/local/enquiry',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({details,payment:method})});
      if(!response.ok)throw Error();
      const saved=await response.json();
      status.textContent=method==='test-success'?'Test booking '+saved.reference+' · '+saved.total+' simulated. No charge or external delivery. ':'Test enquiry '+saved.reference+' saved locally. No messages sent. ';
      const a=document.createElement('a');a.href='/office';a.textContent='Open local office';status.append(a);
    }catch{status.textContent='Could not save the local preview. Check the form and your preview server.'}
    finally{e.submitter.disabled=false}
    return;
  }
  if(method==='copy'){
    try{await navigator.clipboard.writeText(text);status.textContent='Details copied. Paste them into your message.'}
    catch{const copy=document.createElement('textarea');copy.rows=7;copy.readOnly=true;copy.value=text;copy.setAttribute('aria-label','Copy your enquiry');status.append(copy);copy.select()}
    return;
  }
  track('enquiry_handoff',{channel:method});
  if(method==='wa')track('whatsapp_click');
  status.textContent='Send the message in your app to complete your enquiry. If it did not open, copy the details and email royalservicesme@gmail.com.';
  if(method==='wa')window.open('https://wa.me/38267573413?text='+encodeURIComponent(text),'_blank','noopener,noreferrer');
  else location.href='mailto:royalservicesme@gmail.com?subject='+encodeURIComponent('Trip enquiry – '+fields.trip.value)+'&body='+encodeURIComponent(text);
};

all('[data-area]').forEach(button=>button.onclick=()=>{
  const frame=document.createElement('iframe');
  frame.title='Map of the tour area';
  frame.referrerPolicy='no-referrer';
  frame.src='https://www.openstreetmap.org/export/embed.html?bbox='+encodeURIComponent(button.dataset.area)+'&layer=mapnik';
  button.replaceWith(frame);
});
// Retain bookmarks pointing to sections of the previous homepage.
if(page==='index'){
  const anchors=new Map([['#about','figure'],['#tours','.cards'],['#services','.paths'],['#tours-kotor','.cards'],['#tours-budva','.cards']]);
  const target=anchors.get(location.hash);
  if(target)$(target)?.scrollIntoView();
}

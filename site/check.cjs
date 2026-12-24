const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const root='http://127.0.0.1:8088/';
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
try{
const errors=[];
const context=await browser.newContext();
await context.route('**/*', r=>r.request().url().startsWith(root)?r.continue():r.abort());
const page=await context.newPage();
page.on('pageerror',e=>errors.push(e.message));
page.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
const go=async path=>{await page.goto(root+path);await page.evaluate(()=>document.fonts.ready)};
const save=async file=>{
 await page.evaluate(()=>Promise.all([...document.images].filter(i=>i.loading!=='lazy').map(i=>i.decode())));
 await page.screenshot({path:'output/launch/'+file+'.png'});
};
for(const width of [1440,390,320,768,1024]){
 await page.setViewportSize({width,height:width===1440?980:844});
 await go('');
 if([1440,390,320].includes(width))await save('home-'+width);
 if(width===390){
   await page.click('.menu');
   assert(await page.locator('#nav').isVisible());
   await page.keyboard.press('Escape');
   assert(!await page.locator('#nav').isVisible());
 }
 await page.click('[data-slide="1"]');
 await page.selectOption('.finder select[name=from]','Kotor');
 await page.fill('.finder input','2030-08-24');
 await page.selectOption('[name=guests]','4');
 await page.click('.finder button');
 await page.waitForURL('**/tours.html?*');
 await page.waitForSelector('.card:visible');
 console.log(width,page.url(),await page.innerText('#count'));
 await page.selectOption('[name=kind]','Cruise');
 assert.equal(await page.locator('.card:visible').count(),1);
 await page.click('.card:visible');await page.waitForSelector('.trip');
 if([1440,390].includes(width))await save('tour-'+width);
 await page.locator(width<=860?'.sticky a':'aside [data-book]').click();
 await page.waitForSelector('dialog[open]');
 assert.equal(await page.inputValue('#request [name=town]'),'Kotor');
 assert.equal(await page.inputValue('#request [name=date]'),'2030-08-24');
 assert.equal(await page.inputValue('#request [name=guests]'),'4');
 assert.equal(await page.inputValue('#request [name=trip]'),'Kotor shore excursion');
 await page.fill('[name=guest]','Test');await page.fill('[name=contact]','guest@example.com');
 await page.fill('[name=ship]','Demo');
 await page.evaluate(()=>{window.open=url=>{window.sent=url}});
 await page.click('[value=wa]');assert.match(await page.evaluate(()=>decodeURIComponent(window.sent)),/Ship: Demo/);
 await page.keyboard.press('Escape');
 await go('contact.html');await page.selectOption('[name=trip]','Airport transfer');assert(await page.isVisible('#flight'));
 await go('transfers.html');
 if([1440,390,320].includes(width))await save('transfers-'+width);
 assert.equal(await page.locator('.fares tbody tr').count(),28);
 assert.equal(await page.locator('.fare').count(),56);
 await page.click('#tivat-airport [data-destination="Bečići / Rafailovići"][data-vehicle="Car"]');
 assert.equal(await page.inputValue('[name=town]'),'Tivat Airport');
 assert.equal(await page.inputValue('[name=fare]'),'€67.50');
 await page.fill('[name=destination]','Rafailovici');
 assert.equal(await page.inputValue('[name=fare]'),'€67.50');
 await page.selectOption('[name=vehicle]','Minivan');
 assert.equal(await page.inputValue('[name=fare]'),'€90');
 await page.fill('[name=town]','Podgorica Airport');
 assert.equal(await page.inputValue('[name=fare]'),'');
 assert(!await page.isVisible('[name=fare]'));
 await page.keyboard.press('Escape');
 await page.click('#podgorica-airport [data-destination="Sutomore"][data-vehicle="Car"]');
 await page.fill('[name=date]','2030-08-24');
 await page.fill('[name=guest]','Test');await page.fill('[name=contact]','guest@example.com');
 await page.evaluate(()=>{window.open=url=>{window.sent=url}});
 await page.click('[value=wa]');
 const message=await page.evaluate(()=>new URL(window.sent).searchParams.get('text'));
 for(const line of ['Departure: Podgorica Airport','Destination: Sutomore','Vehicle: Car','Listed price incl. VAT: €82.50'])assert(message.includes(line));
 await page.keyboard.press('Escape');
 if(width===320 || width===1440 || width===768) {
  for(const file of fs.readdirSync('.').filter(s=>s.endsWith('.html')&&s!=='thank-you.html')){
   await go(file);const problem=await page.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,...Array.from(document.images).filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src)]);
   if(problem[0]>1||problem.length>1)errors.push([width,file,problem]);
  }
 }
}
const expectedFares=fs.readFileSync('site/transfers.csv','utf8').trim().split(/\r?\n/).slice(1).flatMap(line=>{
 const [airport,destination,minivan,car]=line.split(',');
 return ['Minivan','Car'].map((vehicle,i)=>[airport+' Airport',destination,vehicle,'€'+[minivan,car][i]]);
});
for(const path of ['transfers.html','airport-transfers.html']){
 await go(path);
 const selections=await page.locator('.fare').evaluateAll(links=>links.map(link=>{
  link.click();
  const {town,destination,vehicle,fare}=document.querySelector('#request').elements;
  document.querySelector('#book').close();
  return [town.value,destination.value,vehicle.value,fare.value,link.textContent];
 }));
 assert.deepEqual(selections,expectedFares.map(row=>[...row,row[3]]));
}
console.log('All airport prices, vehicle changes and transfer messages OK');
await page.goto(root+'blue-cave.html');
await page.selectOption('#departure','Budva');
assert.equal(await page.innerText('[data-cost]'),'€'+await page.evaluate(()=>tripData['blue-cave'].departures.find(i=>i.town==='Budva').eur)+' per person');
await page.click('aside [data-book]');
await page.fill('[name=guest]','Preview 8088 test');
await page.fill('[name=contact]','test@example.invalid');
await page.fill('[name=date]','2030-10-12');
await page.click('[value=test]');await page.waitForSelector('#status a',{timeout:3000});
const ref=(await page.innerText('#status')).match(/RS-[0-9A-F]+/)[0];
await page.click('#status a');
const entry=page.locator('article').filter({hasText:ref});
assert.match(await entry.innerText(),/Budva/);
await entry.locator('[value=confirm]').click();
await entry.filter({hasText:'Your booking is confirmed'}).waitFor();
assert.match(await entry.innerText(),/Your booking is confirmed/);
page.on('dialog',dialog=>dialog.accept());
await entry.locator('[value=delete]').click();
await entry.waitFor({state:'detached'});
assert.equal(await entry.count(),0);
await page.goto(root+'blue-cave.html');
await page.selectOption('#departure','Budva');
assert.equal(await page.innerText('[data-cost]'),'€'+await page.evaluate(()=>tripData['blue-cave'].departures.find(i=>i.town==='Budva').eur)+' per person');
await page.click('aside [data-book]');
await page.fill('[name=guest]','Preview 8088 test');
await page.fill('[name=contact]','test@example.invalid');
await page.fill('[name=date]','2030-10-12');
await page.click('#testcheckout summary');
assert((await page.innerText('#testprice')).includes('€'+await page.evaluate(()=>2*tripData['blue-cave'].departures.find(i=>i.town==='Budva').eur)));
await page.click('[value=test-failure]');
assert.match(await page.innerText('#status'),/declined/);
await page.click('[value=test-success]');await page.waitForSelector('#status a',{timeout:3000});
const paymentRef=(await page.innerText('#status')).match(/RS-[0-9A-F]+/)[0];
await page.click('#status a');
const booking=page.locator('article').filter({hasText:paymentRef});
assert.match(await booking.innerText(),/Budva/);
assert.match(await booking.innerText(),/Your booking is confirmed/);
await booking.locator('[value=delete]').click();
await booking.waitFor({state:'detached'});
assert.equal(await booking.count(),0);
console.log('Local test data created, confirmed and cleared');
await page.goto(root+'tours.html');
await page.selectOption('[name=kind]','Private');
assert.equal(await page.locator('.card:visible').count(),10);
await page.selectOption('[name=kind]','Group');
assert.equal(await page.locator('.card:visible').count(),7);
await page.selectOption('[name=price]','65');
assert.equal(await page.locator('.card:visible').count(),5);
await page.selectOption('[name=hours]','short');
assert.equal(await page.locator('.card:visible').count(),3);
await page.click('#reset');
await page.click('[data-consent]');
await page.click('[data-choice=on]');
assert.equal(await page.evaluate(()=>localStorage.getItem('royal.analytics')),'on');
await page.click('[data-consent]');
await page.click('[data-choice=off]');
assert.equal(await page.evaluate(()=>localStorage.getItem('royal.analytics')),'off');
assert.deepEqual(errors,[]);
console.log('Price filters, group types, durations and cookie choices OK');

console.log('errors',errors.slice(0,18));assert.equal(errors.length,0);
}finally{await browser.close()}
})()

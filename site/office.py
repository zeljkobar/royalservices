"""Loopback-only tools for exploring enquiries. No external delivery."""
import csv, datetime, html, io, json, secrets, sqlite3, subprocess, sys, threading, time
from pathlib import Path
from urllib.parse import urlsplit
from catalog import routes

lock=threading.Lock()
recent=[]
catalog=Path('site/departures.csv')
local=Path('.local-royal')
def init():
    local.mkdir(mode=0o700,exist_ok=True)
    with database() as db:
        db.execute('CREATE TABLE IF NOT EXISTS enquiries(ref TEXT PRIMARY KEY, received TEXT, details TEXT, state TEXT, message TEXT)')
def database():return sqlite3.connect(str(local/'preview.sqlite'))
def rows():
    with catalog.open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
def message(ref,trip,state):
    return f'Royal Services Montenegro • {ref}\n{trip}\n'+('We received your enquiry. Please wait for written confirmation before travelling.' if state=='Enquiry' else 'Your booking is confirmed. Check the meeting point, time and agreed terms in your itinerary.')+'\nQuestions? +382 67 573 413'
def enquiry(payload):
    now=time.monotonic()
    with lock:
        recent[:]=[s for s in recent if now-s<60]
        if len(recent)>=10:raise ValueError('Please wait one minute before trying again.')
        recent.append(now)
    fields=payload['details']
    if not isinstance(fields,dict) or fields.get('website') or len(fields)>20:raise ValueError()
    if not all(isinstance(v,str) and len(v)<=600 for v in fields.values()):raise ValueError()
    if not all(fields.get(k,'').strip() for k in ['guest','trip','contact','date','guests','language','town']):raise ValueError('Please complete all required fields.')
    if datetime.date.fromisoformat(fields['date'])<datetime.date.today() or not 1<=int(fields['guests'])<=999:raise ValueError()
    ref='RS-'+secrets.token_hex(4).upper()
    state='Enquiry'
    if payload.get('payment')=='test-success':
        offer=next((row for row in rows() if routes[row['tour']]['name']==fields['trip'] and row['town']==fields['town']),None)
        if not offer or not offer['eur'] or fields.get('format')=='Private':raise ValueError()
        fields['testTotal']='€'+str(int(offer['eur'])*int(fields['guests']))
        state='Test payment'
    body=message(ref,fields['trip'],state)+'\n'+fields['date']+' · '+fields['town']+' · '+fields['guests']+' travellers'
    if state=='Test payment':body='TEST ONLY · No charge\n'+body+'\nTotal '+fields['testTotal']
    with database() as db:
        db.execute('INSERT INTO enquiries VALUES (?,?,?,?,?)',(ref,datetime.datetime.now().isoformat(timespec='minutes'),json.dumps(fields,ensure_ascii=False),state,body))
    return {'reference':ref,'draft':body,'total':fields.get('testTotal')}
def update(payload):
    ref=payload['ref']
    with database() as db:
        row=db.execute('SELECT details FROM enquiries WHERE ref=?',(ref,)).fetchone()
        if not row:raise ValueError()
        if payload['action']=='confirm':
            f=json.loads(row[0]);db.execute('UPDATE enquiries SET state=?,message=? WHERE ref=?',('Confirmed',message(ref,f['trip'],'Confirmed'),ref))
        elif payload['action']=='delete':
            db.execute('DELETE FROM enquiries WHERE ref=?',(ref,))
        else:raise ValueError()
    return {'ok':True}
def edit(payload):
    with lock:
        records=rows()
        i=int(payload['index'])
        if not 0<=i<len(records):raise ValueError()
        row=records[i];price=payload['eur'];url=payload['checkout'].strip()
        if price and not 0<int(price)<100000:raise ValueError('Unesi cijeli broj u eurima.')
        if url and (len(url)>500 or urlsplit(url).scheme!='https' or not urlsplit(url).hostname or urlsplit(url).username or any(c in url for c in '<>"\n\r')):raise ValueError('Potreban je ispravan HTTPS link.')
        row['eur']=str(int(price)) if price else ''
        row['checkout']=url
        buf=io.StringIO();writer=csv.DictWriter(buf,fieldnames=['tour','town','hours','eur','notes','checkout'],lineterminator='\n')
        writer.writeheader();writer.writerows(records)
        previous=catalog.read_bytes()
        try:
            catalog.write_text(buf.getvalue())
            subprocess.run([sys.executable,'site/build.py'],check=True)
        except Exception:
            catalog.write_bytes(previous)
            subprocess.run([sys.executable,'site/build.py'],check=True)
            raise
    return {'ok':True}
def dashboard():
    esc=html.escape
    with database() as db:
        messages=db.execute('SELECT ref,received,details,state,message FROM enquiries ORDER BY rowid DESC').fetchall()
    items=''
    for ref,at,body,state,msg in messages:
        f=json.loads(body)
        detail='<br>'.join(esc(k)+' · '+esc(v) for k,v in f.items() if v and k!='website')
        btn='<button name="action" value="confirm" class="btn">Potvrdi lokalno</button>' if state=='Enquiry' else ''
        items+=f'<article><h3>{esc(f["trip"])} · {esc(ref)}</h3><p>{esc(at)} · {esc(state)}</p><p>{detail}</p><strong>Nacrt e-maila</strong><p style="white-space:pre-wrap">{esc(msg)}</p><strong>Nacrt WhatsApp poruke</strong><p>{esc(msg.replace(chr(10)," · "))}</p><form data-api="update"><input type="hidden" name="ref" value="{esc(ref)}">{btn} <button class="link" name="action" value="delete">Obriši probni upit</button></form></article>'
    forms=''
    for i,row in enumerate(rows()):
        name=esc(routes[row['tour']]['name'])
        forms+=f"""<details><summary>{name} · {esc(row['town'])} · {('€'+esc(row['eur'])) if row['eur'] else 'Na upit'}</summary>
        <form data-api="edit"><input type="hidden" name="index" value="{i}">
        <label>Cijena po osobi u eurima. Ostavi prazno za ponudu na upit.<input type="number" min="1" max="99999" name="eur" value="{esc(row['eur'])}"></label>
        <label>Opcioni HTTPS link za direktnu rezervaciju i plaćanje kod odabranog provajdera<input type="url" name="checkout" value="{esc(row.get('checkout',''))}"></label>
        <button class="btn">Sačuvaj izmjenu</button></form></details>"""
    return """<!doctype html><html lang="sr-Latn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Royal Services · Lokalni pregled</title>
    <link rel="stylesheet" href="/css/royal.css"><style>main{max-width:860px;padding:36px 0 100px}label{margin:14px 0}article{padding:22px;background:var(--stone);border-radius:12px;overflow-wrap:anywhere}form{margin-bottom:22px}</style>
    <main class="container"><a class="link" href="/">← Royal Services Montenegro</a><h1>Lokalni pregled</h1>
    <p>Ovo je probno okruženje na ovom računaru. Koristi izmišljene podatke. Potvrde se pripremaju za pregled, bez slanja i naplate.</p>
    <h2>Probni upiti</h2>"""+(items or '<p>Nema upita. Na sajtu otvori “Book a tour” i izaberi “Save test enquiry”.</p>')+"""
    <h2>Cijene po polazištu</h2><p>Izmjene se čuvaju u lokalnom katalogu i automatski ažuriraju stranice. Poveži samo provjereni link za tačno polazište, turu i uslove. Za lokalne testove koristi testni link.</p>"""+forms+"""</main>
    <script>document.querySelectorAll('form').forEach(f=>f.onsubmit=async e=>{
      e.preventDefault();const p=Object.fromEntries(new FormData(f));if(e.submitter.name)p.action=e.submitter.value;
      if(p.action==='delete'&&!confirm('Obrisati ovaj lokalni upit?'))return;
      const result=await fetch('/local/'+f.dataset.api,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)});
      const content=await result.json();if(result.ok)location.reload();else alert(content.error);
    })</script></html>"""

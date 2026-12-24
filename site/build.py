from catalog import routes, Path
from html import escape as esc
from urllib.parse import quote
import json, csv
base='https://royalservices.me/'
phone='+382 67 573 413'
email='royalservicesme@gmail.com'
wa='https://wa.me/38267573413'
ta='https://www.tripadvisor.com/Attraction_Review-g2558196-d19832809-Reviews-Royal_Services_Montenegro-Budva_Municipality.html'
towns=['Kotor','Budva','Bar','Tivat','Perast','Ulcinj','Dubrovnik']
vehicles=['Minivan','Car']
transfers={}
with Path('site/transfers.csv').open(encoding='utf-8',newline='') as source:
    for row in csv.DictReader(source):
        airport=row['airport']+' Airport'
        fares=transfers.setdefault(airport,{})
        if row['destination'] in fares:
            raise ValueError('Duplicate transfer: '+str(row))
        fares[row['destination']]={v:'€'+row[v] for v in vehicles}
pics={'blue-cave':'Mountain slopes and blue water along the bay','lady-of-rocks':'Boat beside Our Lady of the Rocks at Perast','tours-kotor':'Ship approaching Kotor through the bay','kotor-bay':'Red rooftops along the Bay of Kotor beneath the mountains','durmitor':'Wooden boats at Black Lake in Durmitor','lake-skadar':'River bend between green hills near Lake Skadar','skadar-boat':'Open water at Lake Skadar','budva-riviera':'Budva Old Town seen from the sea','tours-budva':'Sveti Stefan and its narrow causeway','sunset-cruise':'Cable car overlooking Kotor Bay','ostrog':'Ostrog Monastery built into the rock'}
icons={
'arrow':'M4 12h16m-6-6 6 6-6 6',
'prev':'M20 12H4m6-6-6 6 6 6','down':'m6 9 6 6 6-6',
'menu':'M3 6h18M3 12h18M3 18h18','close':'m5 5 14 14M19 5 5 19',
'pin':'M20 10C20 15 12 22 12 22S4 15 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
'date':'M6 5h12q3 0 3 3v10q0 3-3 3H6q-3 0-3-3V8q0-3 3-3M3 10H21M8 3v4M16 3v4M8 15h2',
'time':'M22 12a10 10 0 1 1-20 0a10 10 0 1 1 20 0M12 6v6l4 2',
'search':'M18 10A8 8 0 1 1 2 10a8 8 0 1 1 16 0Zm-2 6 6 6',
'people':'M12 8a4 4 0 1 1-8 0a4 4 0 1 1 8 0M2 21v-2a6 5 0 0 1 12 0v2M16 5a3.5 3.5 0 0 1 0 7M17 15q5 0 5 6',
'boat':'M4 17l-2-6 10-4 10 4-2 6M6 9V4H18V9M12 8v9M10 2h4M2 20q2.5 2 5 0t5 0t5 0t5 0',
'car':'M3 17h18v-6L18 5H6L3 11zm0-6h18m-15 3h1m10 0h1M5 17v3M19 17v3',
'chat':'M21 11a9 9 0 0 1-13 8l-6 2 2-6a9 9 0 1 1 17-4ZM8 7q-2 2 2 6t6 2l-2-2-2 1-3-3 1-2Z',
'check':'m4 12 5 5 11-11','heart':'M12 21 3 12C-1 5 7 1 12 7 17 1 25 5 21 12Z',
'map':'M2 6l7-3 6 3 7-3v15l-7 3-6-3-7 3ZM9 3v15M15 6v15'}
def ic(k):
    return f'<svg class="ic" aria-hidden="true" viewBox="0 0 24 24"><path d="{icons[k]}"/></svg>'
def image(k,lead=False,wide=False):
    sizes='100vw' if wide else '(max-width:700px) 96vw, (max-width:1000px) 46vw, 410px'
    attr='fetchpriority="high"' if lead else 'loading="lazy"'
    return f'<img {attr} src="assets/{k}-640.webp" srcset="assets/{k}-640.webp 640w, assets/{k}-1600.webp 1600w" sizes="{sizes}" width="640" height="420" alt="{pics[k]}">'
def options(values,initial=''):
    return ''.join(f'<option {"selected" if v==initial else ""}>{esc(v)}</option>' for v in values)
def tag(s):return f'<span class="eyebrow">{s}</span>'
def action(s='Book a tour',key='',cls='btn'):
    return f'<a class="{cls}" data-book="{key}" href="contact.html#enquire">{s} {ic("arrow")}</a>'
def whatsapp(s='WhatsApp us',msg="Hello Royal Services! I’d like to plan a trip in Montenegro."):
    return f'<a class="btn wa" href="{wa}?text={quote(msg)}">{ic("chat")} {s}</a>'
faq={}
for line in Path('site/faq.txt').read_text().splitlines():
    if line.startswith('# '):section=line[2:];faq[section]=[]
    elif line:faq[section].append(line.split('|'))
def questions(lst):return ''.join(f'<details><summary>{q}{ic("down")}</summary><p>{a}</p></details>' for q,a in lst)
def sectionhead(s,t):return tag(s)+f'<h2>{t}</h2>'
def wrap(body,cls=''):return f'<section class="section {cls}"><div class="container">{body}</div></section>'
def cols(items):return '<div class="columns">'+''.join(f'<article>{ic(i) if i in icons else f"<b>{i}</b>"}<h3>{a}</h3><p>{b}</p></article>' for i,a,b in items)+'</div>'
def rates(r):return [int(i['eur']) for i in r['departures'] if i['eur']]
def price(r):return f'From <strong>€{min(rates(r))}</strong> / person' if rates(r) else 'Request a quote'
def hours(r):
    hh=[i['hours'] for i in r['departures'] if i['hours']]
    if not hh:return 'Flexible'
    return (hh[0] if len(set(hh))==1 else '–'.join(sorted(set(hh))))+' hours'
def card(k):
    r=routes[k];ds=r['departures'];ts=', '.join(i['town'] for i in ds)
    return f"""<a class="card" data-key="{k}" href="{k}.html"><div class="cover">{image(r['images'][0])}<span>{r['kind']}</span></div>
    <div class="pad"><div class="meta">{ic('time')}<span data-hours>{hours(r)}</span><span>·</span>{'Private' if r['kind']=='Private' else 'Group or private'}</div>
    <h3>{r['name']}</h3><div class="meta">{ic('pin')}<span data-towns>{ts}</span></div>
    <div class="cardfoot"><span data-price>{price(r)}</span>{ic('arrow')}</div></div></a>"""
def cards(keys):return '<div class="cards">'+''.join(map(card,keys))+'</div>'
def rating():return f'<a class="score" href="{ta}"><span aria-hidden="true">★</span> 4.8/5 <span>·</span> 141 Tripadvisor reviews <small>Snapshot checked 24 Dec 2026</small></a>'
def reviews():
    return sectionhead('Guest stories','In their own words')+f"""<div class="columns quotes">
    <blockquote>“{s1}”<cite>Emma B · April 2026</cite></blockquote>
    <blockquote>“Amazingly good service. Excellent local knowledge.”<cite>Wildlifewatcher · September 2025</cite></blockquote>
    <blockquote>“We had the best day…”<cite>Lesley M · October 2026</cite></blockquote></div><a class="link" href="{ta}">Read the full reviews on Tripadvisor {ic('arrow')}</a>"""
s1='Very knowledgeable and ensured we got to see everything we wanted to without feeling rushed.'
def maplink(place):
    return 'https://www.google.com/maps/search/?api=1&amp;query='+quote(place+('' if 'Albania' in place else ', Montenegro'))
def final():
    return wrap('<div class="final"><div>'+tag('Talk to a local')+'<h2>Where would you like to go?</h2></div><div class="row">'+action()+whatsapp()+'</div></div>','dark')
def intro(k,t,d,pic):
    return f'<section class="intro"><div class="container split"><div>{tag(k)}<h1>{t}</h1><p>{d}</p></div>{image(pic,True,True)}</div></section>'
def steps():
    return sectionhead('How to book','Three steps to your trip')+cols([('01','Choose a route','Start with your town, date and how much time you have.'),('02','Send your details','Add your group size and pickup point. Include your ship’s times if you’re coming ashore.'),('03','Check your confirmation','Review the total, meeting point and cancellation terms. Wait for written confirmation before you travel.')])
def guides():
    return f'<div class="split"><figure>{image("tours-budva")}<figcaption>On our coastal route · Sveti Stefan</figcaption></figure><div>{sectionhead("Meet your guides","A local at your side")}<p>Our English-speaking guides can help you decide where to pause on a private tour, which old town to explore on foot and how to fit a boat ride into your day.</p><p>Tell us what you love and ask who will be guiding your trip.</p>{whatsapp("Ask about your guide")}</div></div>'
def form():
    choices=options([r['name'] for r in routes.values()]+['Airport transfer','Private transfer','Private or multi-day trip','Shared tour','Wine & food','Group enquiry','Other'])
    return f"""<form id="request"><label>Tour or service<select name="trip" required><option value="">Choose a trip</option>{choices}</select></label>
    <div class="fieldgrid"><label>Preferred date<input type="date" name="date" required></label><label>Travellers<input name="guests" type="number" min="1" max="999" value="2" required></label>
    <label>Pickup location<input name="town" required maxlength="80" list="ports" placeholder="Town or airport"><datalist id="ports">{options(towns+list(transfers))}</datalist></label><label>Language<input name="language" value="English" maxlength="40" required></label></div>
    <label>Tour format<select name="format"><option>Ask for options</option><option>Group</option><option>Private</option></select></label><label>Pickup details<input name="pickup" maxlength="130" placeholder="Hotel, address or meeting point"></label>
    <div id="flight" hidden><div class="fieldgrid"><label>Destination<input name="destination" maxlength="90"></label><label>Pickup time<input type="time" name="time"></label>
    <label>Vehicle<select name="vehicle"><option value="">Ask for options</option>{options(vehicles)}</select></label><label hidden>Listed price incl. VAT<input name="fare" readonly></label></div><label>Flight number and luggage<input name="flight" maxlength="90"></label></div>
    <details id="ship"><summary>Arriving by cruise ship? {ic('down')}</summary><label>Ship name<input name="ship" maxlength="70"></label><div class="fieldgrid"><label>Docking time<input type="time" name="dock"></label><label>All aboard<input type="time" name="back"></label></div></details>
    <div class="fieldgrid"><label>Your name<input name="guest" autocomplete="name" maxlength="80" required></label><label>Email or phone<input name="contact" required maxlength="110" autocomplete="email"></label></div>
    <label>Anything else? <textarea name="notes" maxlength="560" rows="2" placeholder="Private or shared, children, access needs or a special stop"></textarea></label>
    <label hidden>Leave empty<input name="website" tabindex="-1" autocomplete="off"></label>
    <small>Choose a channel and send the prepared message in your app. This is an enquiry. No payment is taken. <a href="privacy.html">Privacy</a></small>
    <div class="row"><button class="btn" value="wa">{ic('chat')} Send via WhatsApp</button><button class="btn outline" value="mail">Email enquiry</button><button class="link" value="copy">Copy details</button></div><div id="sandbox" hidden><small>Local preview · use sample details only.</small> <button class="link" value="test">Save test enquiry</button><details id="testcheckout" hidden><summary>Instant booking · test only {ic('down')}</summary><p id="testprice"></p><p>No real seats or card details. Choose a test outcome.</p><div class="row"><button class="btn teal" value="test-success">Simulate payment</button><button class="link" value="test-failure">Simulate decline</button></div></details></div><div id="status" role="status"></div></form>"""
nav=[('tours','Tours'),('cruise-excursions','Cruise excursions'),('private-tours','Private tours'),('transfers','Transfers'),('about','About'),('contact','Contact')]
def links(ls):return ''.join(f'<a href="{href}.html">{text}</a>' for href,text in ls)
def top():
    return f"""<a class="skip" href="#main">Skip to content</a><header><div class="container nav"><a href="./"><img class="brand" src="assets/horizontal-colour.svg" width="222" height="40" alt="Royal Services Montenegro"></a>
    <nav id="nav">{links(nav)}<div class="mobilelinks">{links([('shared-tours','Shared tours'),('travel-guide','Travel guide'),('faq','FAQ')])}</div></nav>{action()}<button class="menu" aria-controls="nav" aria-label="Menu" aria-expanded="false">{ic('menu')}</button></div></header>"""
def footer(key):
    enq='' if key=='contact' else f'<dialog id="book" aria-labelledby="dialog-title"><button class="close" aria-label="Close enquiry">{ic("close")}</button><h2 id="dialog-title">Plan your trip</h2>{form()}</dialog>'
    return f"""<footer id="contact"><div class="container"><div class="foot"><div><img src="assets/horizontal-reverse.svg" class="brand" width="222" height="40" alt="Royal Services Montenegro"><p>Your friends in Montenegro.</p><a href="tel:+38267573413">{phone}</a><a href="mailto:{email}">{email}</a><a href="{wa}">WhatsApp</a><a href="viber://chat?number=%2B38267573413">Viber</a></div>
    <div><b>Explore</b>{links(nav[:4]+[('boat-tours','Boat tours'),('shared-tours','Shared tours')])}</div>
    <div><b>Plan a visit</b>{links([('tours-kotor','Tours from Kotor'),('tours-budva','Tours from Budva'),('tours-bar','Tours from Bar'),('airport-transfers','Airport transfers'),('travel-guide','Travel guide'),('faq','FAQ')])}</div>
    <div><b>Royal Services</b>{links(nav[4:]+[('reviews','Reviews'),('booking-terms','Booking terms'),('cancellation','Cancellation'),('privacy','Privacy'),('cookies','Cookies')])}</div></div>
    <div class="fine"><span>© 2026 Royal Services d.o.o. · Montenegro</span><button data-consent>Cookie preferences</button></div></div></footer>{enq}
    <dialog id="preferences" aria-labelledby="pref-title"><h2 id="pref-title">Cookie preferences</h2><p>Optional Google Analytics helps us understand which tours people view and how they start enquiries. It stays off unless you accept. Change your choice here anytime.</p><a href="cookies.html">Cookie details</a><div class="row"><button class="btn outline" data-choice="off">Reject analytics</button><button class="btn" data-choice="on">Accept analytics</button></div></dialog>"""
index=[]
def page(key,title,description,body,keyword,extra=None,faqitems=None):
    url=base+('' if key=='index' else key+'.html')
    schema=[{'@type':'LocalBusiness','@id':base+'#company','name':'Royal Services Montenegro','legalName':'Royal Services d.o.o.','url':base,'logo':base+'assets/horizontal-colour.svg','telephone':phone,'email':email,'areaServed':'Montenegro','sameAs':[ta]}]
    if extra:schema.append(extra)
    if faqitems:schema.append({'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faqitems]})
    title=title+' | Royal Services'
    index.append([url,keyword,title,description])
    cover=routes[key]['images'][0] if key in routes else 'kotor-bay'
    html=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{url}">
<meta name="google-site-verification" content="e2enhRjPS3oA81-rr8OLXzudOYKkm9wMTLPp21FG4u8">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{base}assets/{cover}-1600.webp">
<link rel="icon" href="assets/icon-colour.svg"><link rel="preload" href="assets/Newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/royal.css"><script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':schema},ensure_ascii=False)}</script><script src="js/trips.js" defer></script><script src="js/royal.js" defer></script></head>
<body data-page="{key}">{top()}<main id="main">{body}</main>{footer(key)}</body></html>"""
    Path(key+'.html').write_text(html)

def search():
    return f"""<form class="finder" action="tours.html"><label>{ic('pin')}<span>Departure<select name="from" aria-label="Departure town"><option value="">All towns</option>{options(towns)}</select></span>{ic('down')}</label>
    <label>{ic('date')}<span>Travel date<input type="date" name="date" aria-label="Preferred travel date"></span></label>
    <label>{ic('people')}<span>Travellers<select name="guests" aria-label="Travellers">{''.join(f'<option value="{x}" {"selected" if x==2 else ""}>{x} {"guest" if x==1 else "guests"}</option>' for x in range(1,13))}<option value="13">13+ guests</option></select></span>{ic('down')}</label><button class="btn teal">{ic('search')} Find tours</button></form>"""
def destinations():
    pts=[('Kotor',31,53,'kotor-shore-excursion'),('Perast',24,44,'kotor-bay'),('Budva',36,67,'tours-budva'),('Bar',54,84,'bar-shore-excursion'),('Durmitor',48,11,'durmitor-tara'),('Lake Skadar',63,71,'montenegro-highlights'),('Ostrog',48,35,'ostrog-monastery'),('Cetinje',51,57,'lovcen-cetinje')]
    marks=''.join(f'<a href="{k}.html" style="left:{x}%;top:{y}%">{place}</a>' for place,x,y,k in pts)
    return f"""<div class="split"><div>{sectionhead("Explore Montenegro","From coast to canyon")}<p>Start on the water in Perast, head inland to Lake Skadar or follow the road north to Durmitor. Choose a stop on this illustrated map to see a trip.</p><a class="link" href="tours.html">See all tours {ic('arrow')}</a></div>
    <div class="atlas"><svg viewBox="0 0 500 400" preserveAspectRatio="none" aria-hidden="true"><path fill="#ebe6d5" d="M0 0H500V400H330L301 376L293 353L259 335L246 303L166 264L148 248L113 229L127 224L164 237L145 204L145 178L100 166L99 190L116 190L112 214L81 190L55 193L0 153Z"/><path fill="#a3d6d5" d="M281 265Q350 257 399 321L365 334Z"/><path fill="none" stroke="#8ba59e" stroke-width="2" stroke-dasharray="5 5" d="M160 215Q253 196 241 39M160 215L180 269L271 337L300 284L257 230Z"/></svg>{marks}<em>Adriatic Sea</em></div></div>"""
short=[faq[a][0] for a in list(faq)[:4]]
home=f"""<section class="hero" id="home">{image('kotor-bay',True,True)}
<div class="container"><div class="promise">{tag("Local tours & private transfers")}<h1>Your friends in<br><em>Montenegro.</em></h1><p>Explore the coast, the mountains and everything in between with an English-speaking local guide.</p><div class="row">{action()}{whatsapp()}</div></div>
<div class="slide">{ic('pin')}<span aria-live="polite">Bay of Kotor</span><button aria-label="Previous destination" data-slide="-1">{ic('prev')}</button><button aria-label="Next destination" data-slide="1">{ic('arrow')}</button></div></div></section>
<div class="container" id="search">{search()}<div class="trust">{rating()}<span>{ic('people')} Local guides</span><span>{ic('chat')} Direct contact</span><span>{ic('pin')} Coastal pickups</span></div></div>"""
home+=wrap('<div class="between"><div>'+sectionhead('Explore Montenegro','Favourite day trips')+'</div><a class="link" href="tours.html">View all tours '+ic('arrow')+'</a></div>'+cards(list(routes)[:6]),'stone')
home+=wrap(sectionhead('Start here','What brings you to Montenegro?')+'<div class="paths">'+''.join(f'<a href="{url}.html">{ic(i)}<h3>{s}</h3><p>{d}</p>{ic("arrow")}</a>' for i,url,s,d in [('boat','cruise-excursions','A day ashore','Find a route from Kotor or Bar.'),('map','tours','A coastal holiday','Take a day trip from your town.'),('car','transfers','A private transfer','Plan a pickup for your party.')])+'</div>')
home+=wrap(sectionhead('Why Royal Services','Plan with the people who know the way')+cols([('chat','Talk to us directly','Ask where to meet in Kotor or how much time to leave for a boat ride.'),('time','Set your own pace','On a private trip, tell us where you want to linger and which stops to skip.'),('people','Know what you’re paying for','Compare per-person prices and ask for a total for your vehicle and optional stops.')]),'dark')
home+=wrap(guides())+wrap(steps(),'stone')+wrap(reviews())+wrap(destinations(),'stone')+wrap(sectionhead('Before you go','Good to know')+questions(short)+'<a class="link" href="faq.html">All questions '+ic('arrow')+'</a>')+final()
page('index','Montenegro Tours, Shore Excursions & Transfers','Explore Montenegro with local guides. Find day trips, private tours, shore excursions from Kotor and Bar, and airport transfers. Ask Royal Services directly.',home,'Montenegro tours and transfers',faqitems=short)
def listing(key,heading,desc,keys,pic,kw):
    page(key,heading,desc,intro('Explore with us',heading,desc,pic)+wrap(cards(keys))+final(),kw)
filters=f"""<div class="filters"><label>From<select name="from"><option value="">All towns</option>{options(towns)}</select></label>
<label>Tour type<select name="kind"><option value="">All types</option>{options(['Cruise','Day trip','Private','Group','Boat tour'])}</select></label>
<label>Duration<select name="hours"><option value="">Any length</option><option value="short">Up to 6 hours</option><option value="long">Over 6 hours</option></select></label>
<label>Per person<select name="price"><option value="">All prices</option><option value="65">Up to €65</option><option value="80">Up to €80</option><option value="100">Up to €100</option><option value="quote">On request</option></select></label><label>Preferred date<input name="date" type="date"></label></div>
<div class="between"><p id="count" aria-live="polite"></p><button class="link" id="reset">Clear filters</button></div><small>Dates carry into your enquiry. Our team checks availability before you book.</small>"""
page('tours','Find your Montenegro tour','Compare tours by departure, duration, type and price. Choose a date for your enquiry and arrange the details with our local team.',wrap(tag('Plan your day')+'<h1>Find your tour</h1>'+filters+cards(routes)+'<div id="empty" hidden><h2>Try another town or date</h2><p>We can also help with a custom itinerary.</p>'+action('Ask about a trip','Private or multi-day trip')+'</div>','stone')+final(),'Montenegro day trips')
for town in ['Budva','Kotor','Bar','Ulcinj','Tivat','Perast']:
    listing('tours-'+town.lower(),f'Tours from {town}',f'Explore Montenegro from {town}. Pick a route and check the pickup options, times and price for your departure.',[k for k,r in routes.items() if any(i['town']==town for i in r['departures'])],'budva-riviera' if town in ['Budva','Bar','Ulcinj'] else 'kotor-bay',town+' day trips')
listing('boat-tours','Montenegro boat tours','Take a speedboat across Kotor Bay or cruise Lake Skadar from Virpazar. For a private boat, tell us your preferred port, date and group size.',['blue-cave','kotor-bay','montenegro-highlights'],'kotor-bay','Blue Cave boat tours Montenegro')
listing('shared-tours','Shared & small-group tours','Choose a route and ask about seats on your date. Check the minimum and maximum group size, pickup point and final price before committing.',list(routes)[:7],'lake-skadar','Montenegro small group tours')
listing('cruise-excursions','Kotor & Bar shore excursions','Start with the port where your ship docks. Send your docking time, tender details and all-aboard deadline so we can agree on a realistic return plan.',list(routes)[:1]+['bar-shore-excursion'],'kotor-bay','Kotor and Bar shore excursions')
def detail(k,r):
    n=r['name'];ds=r['departures'];imgs=r['images'];ts=', '.join(i['town'] for i in ds)
    gallery=''.join(f'<a href="assets/{s}-1600.webp" aria-label="View larger image of {pics[s]}">{image(s,i==0,True)}</a>' for i,s in enumerate(imgs))
    rows=''.join(f"""<tr><td>{d['town']}</td><td>{d['hours']+' h' if d['hours'] else 'Flexible'}</td><td>{'€'+d['eur'] if d['eur'] else 'Ask us'}</td></tr>""" for d in ds)
    points=''.join(f'<li><b>{d["town"]}</b> · {d["notes"]}</li>' for d in ds)
    timing=' '.join(f'<li>{x}</li>' for x in r['stops'])
    inquiry=action('Send enquiry',k)
    msg=f'Hello Royal Services! I’m interested in {n}. Can we check availability?'
    coords={'kotor-shore-excursion':(42.487,18.699),'bar-shore-excursion':(42.093,19.134),'montenegro-highlights':(42.246,19.091),'durmitor-tara':(43.145,19.09),'blue-cave':(42.376,18.597),'kotor-bay':(42.398,18.74),'lovcen-cetinje':(42.368,18.95),'ostrog-monastery':(42.675,19.03),'shkoder-albania':(42.068,19.513),'dubrovnik-montenegro':(42.487,18.699)}
    lat,lon=coords[k]
    bbox=','.join(f'{v:.4f}' for v in (lon-.12,lat-.08,lon+.12,lat+.08))
    location=f'<div class="location"><h3>Explore the area</h3><p>Open a map of the area around {r["place"]}. Your exact meeting point is agreed separately.</p><button class="link" data-area="{bbox}">Load OpenStreetMap {ic("map")}</button></div>'
    mapurl=maplink(r['place'])
    more=[a for a in routes if a!=k]
    more.sort(key=lambda x:not any(y['town'] in ts for y in routes[x]['departures']))
    note='Tell us your ship name and all-aboard time. Agree on a return margin before booking, including any tender ride.' if r['kind']=='Cruise' else 'Tell us your pickup location and preferred date. Ask about a private route for your group.'
    html=f"""<div class="container trip"><a href="tours.html" class="link">{ic('prev')} All tours</a><h1>{n}</h1>
    <div class="row meta">{ic('pin')}{ts} {ic('time')}{hours(r)} {ic('people')}{'Private' if r['kind']=='Private' else 'Group or private'}</div>
    <div class="gallery g{len(imgs)}">{gallery}</div>
    <div class="tripgrid"><article><p class="lead">{r['intro']}</p><h2>On the way</h2><p>Stop times are approximate. We’ll check the order and timing with you before booking.</p><ol>{timing}</ol>
    <h2>Departure & price</h2><table><thead><tr><th>From</th><th>Duration</th><th>Per person</th></tr></thead><tbody>{rows}</tbody></table>
    <h3>Private options</h3><table><thead><tr><th>Car</th><th>Minivan</th><th>Minibus</th></tr></thead><tbody><tr><td>By quote</td><td>By quote</td><td>By quote</td></tr></tbody></table><p>Ask for a total in euros for your party. Check what is included before you pay.</p>
    <h2>Pickup details</h2><ul>{points}</ul><h3>What’s covered</h3><p>{r['included']}</p><h3>Extras to check</h3><p>{r['extras']}</p>
    <h2>Before you go</h2><h3>Walking & access</h3><p>{r['access']}</p><h3>What to bring</h3><p>{r['pack']}</p>
    <h3>Changes & cancellation</h3><p>Ask for the deadline and refund conditions for your date before confirming. <a href="cancellation.html">Read about cancellations</a>.</p>
    {location}<a class="link" href="{mapurl}" target="_blank" rel="noopener">{ic('map')} See {r['place']} on Google Maps {ic('arrow')}</a></article>
    <aside>{tag(r['kind'])}<h3 data-cost>{price(r)}</h3><label>Departure<select id="departure">{options([i['town'] for i in ds])}</select></label><label>Travel date<input id="tripdate" type="date"></label><p>{note}</p><a hidden class="btn teal" id="instant" rel="noopener noreferrer">Book instantly by card</a>{inquiry}{whatsapp('WhatsApp us',msg)}<small>Enquiries are free. Keep payment details out of messages.</small></aside></div></div>
    <div class="sticky">{inquiry}</div>"""
    schema={'@type':'TouristTrip','name':n,'description':r['intro'],'url':base+k+'.html','provider':{'@id':base+'#company'},'image':[base+'assets/'+i+'-1600.webp' for i in imgs],'itinerary':{'@type':'Place','name':r['place']}}
    page(k,('Durmitor tour from Kotor, Bar & Budva' if k=='durmitor-tara' else n+' in Montenegro'),r['intro'][:160].rsplit(' ',1)[0]+'…' if len(r['intro'])>160 else r['intro'],html+wrap(reviews(),'stone')+wrap(sectionhead('More to explore','Other trips to consider')+cards(more[:3])),('Durmitor tour from Kotor' if k=='durmitor-tara' else n+' from '+ds[0]['town']),schema)
for k,r in routes.items():detail(k,r)
trip_data={k:{j:r[j] for j in ['name','departures','kind']} for k,r in routes.items()}
Path('js/trips.js').write_text('window.tripData='+json.dumps(trip_data,ensure_ascii=False)+';\nwindow.transferData='+json.dumps(transfers,ensure_ascii=False)+';')

def info(key,title,desc,kw,body,pic='kotor-bay',eyebrow='Royal Services Montenegro'):
    page(key,title,desc,intro(eyebrow,title,desc,pic)+body+final(),kw)
info('private-tours','Private & multi-day tours','Set the pace for a single day or build a trip around several overnight stops. Tell us who is travelling and where you want to spend more time.','private Montenegro tours',wrap(sectionhead('An example itinerary','Three days from the coast')+cols([('01','Perast & Kotor','Start in Perast, take a boat to Our Lady of the Rocks and spend the afternoon walking Kotor’s old lanes.'),('02','Lake Skadar & local food','Cruise from Virpazar, then ask about a wine and food tasting or a longer lunch beside the lake.'),('03','Cetinje & Lovćen','Visit the old royal capital and take in the mountain views before returning to your hotel.')])+'<p>This is a suggested route. Ask for a quote specifying overnight stays, meals, tickets and transport.</p>'+action('Plan my itinerary','Private or multi-day trip'))+wrap(sectionhead('A day of your own','Private day trips')+cards(list(routes)[7:]),'stone')+wrap('<h2>Planning for a group?</h2><p>Travel agents and organisers can send dates, group size, luggage, languages and hotel locations for an itemised proposal.</p>'+action('Request a group quote','Group enquiry')),'durmitor')
def airport_id(airport):
    return airport.lower().replace(' ','-')

def transfer_table(airport,fares):
    rows=[]
    for place,prices in fares.items():
        destination=esc(place)
        cells=''
        for vehicle in vehicles:
            price=esc(prices[vehicle])
            cells+=f"""<td><a class="fare" href="contact.html#enquire" data-book="Airport transfer"
                data-airport="{esc(airport)}" data-destination="{destination}" data-vehicle="{vehicle}"
                aria-label="{price} · {vehicle} from {esc(airport)} to {destination}">{price}</a></td>"""
        rows.append(f'<tr><th scope="row">{destination}</th>{cells}</tr>')
    headings=''.join(f'<th scope="col">{v}</th>' for v in vehicles)
    return f"""<table id="{airport_id(airport)}" class="fares">
        <caption>{ic('pin')} From {esc(airport)}</caption>
        <thead><tr><th scope="col">Destination</th>{headings}</tr></thead>
        <tbody>{''.join(rows)}</tbody></table>"""

def transfer_prices(title,service):
    jumps=''.join(f'<a href="#{airport_id(a)}">{esc(a)} {ic("down")}</a>' for a in transfers)
    tables=''.join(transfer_table(a,fares) for a,fares in transfers.items())
    return f"""<section class="rates" id="rates"><div class="container">
    {tag("Airport pickups")}<h1>{title}</h1>
    <div class="between"><p>Select a price to request a ride. Prices are per vehicle and include VAT.</p>
    {action("Request another route",service,"link")}</div>
    <div class="airport-links">{jumps}</div>
    <div class="rate-grid">{tables}</div>
    <div class="rate-notes"><p><strong>Included</strong> Driver, fuel, parking, Wi-Fi and water.</p>
    <p><strong>Not included</strong> National park entrance fees and the Kotor time slot.</p></div>
    </div></section>"""

for key,title,desc,kw,service in [
('transfers','Private transfers in Montenegro','Compare minivan and car prices from Podgorica and Tivat airports. Request a private ride to your hotel, port or town.','Montenegro private transfers','Private transfer'),
('airport-transfers','Airport transfers','See minivan and car prices from Tivat and Podgorica airports. Ask for a quote from Dubrovnik or Tirana.','Tivat airport transfer','Airport transfer')]:
    other=wrap(f"""<div class="split"><div>{sectionhead("Other pickups","Travelling from somewhere else?")}
        <p>For Dubrovnik or Tirana airport, a hotel or a port, send us your pickup point, destination, date and local time. Include the number of passengers and bags so we can recommend a vehicle.</p>
        <div class="row">{action("Request a transfer",service)}<a class="link" href="other-transfers.html">Hotel and port rides →</a></div></div>
        {image("tours-budva",wide=True)}</div>""")
    page(key,title,desc,transfer_prices(title,service)+other+wrap('<h2>Before you travel</h2>'+questions(faq['Transfers']),'stone')+final(),kw)
info('other-transfers','Hotel & port transfers','Meet your driver at a hotel, port or an agreed address. Ask about a sightseeing stop between your arrival point and your next stay.','Kotor port private transfers',wrap(action('Request a transfer','Private transfer')+'<h2>Choose your pickup</h2>'+cols([('car','Airport arrivals','Send your arrival time and flight number. Confirm where your driver will wait and any delay charges.'),('boat','Kotor & Bar ports','Include the ship and the time you expect to leave the terminal. Ask for the exact meeting point.'),('pin','Hotels and towns','Share both addresses, bags and any child seat requirements. Confirm the vehicle and group total.')])+'<div class="row"><a class="link" href="airport-transfers.html">Airport transfer prices →</a></div>')+wrap('<h2>Before you travel</h2>'+questions(faq['Transfers']),'stone'),'tours-budva')
info('about','Your friends in Montenegro','Royal Services d.o.o. is a local team arranging day trips, private journeys, cruise excursions and transfers in Montenegro.','Royal Services Montenegro local guides',wrap(guides())+wrap(steps(),'stone'),'kotor-bay')
info('reviews','Reviews from our guests','Read what travellers say about local knowledge, boat rides and days on the road. These comments refer to Royal Services across different trips.','Royal Services Montenegro reviews',wrap(rating()+reviews())+wrap('<h2>Travelled with us?</h2><p>Tell future guests what worked well and what we could improve.</p><a class="link" href="'+ta+'">Share your experience on Tripadvisor →</a>','stone'),'durmitor')
page('faq','Montenegro tour FAQ','Answers about bookings, payments, cruise timing, private tours, shared outings, family travel, cancellations, pickups and airport transfers.',wrap(tag('Travel planning')+'<h1>Frequently asked questions</h1><div class="reading">'+''.join('<h2>'+a+'</h2>'+questions(b) for a,b in faq.items())+'</div>')+final(),'Montenegro tours questions',faqitems=sum(faq.values(),[]))
page('contact','Contact Royal Services Montenegro','Contact our local team to check tour availability, pickup points, cruise timings and private transfer prices.',wrap(f'<div class="split contact"><div>{tag("Contact us")}<h1>Plan your trip</h1><p>Tell us what you have in mind. You can also reach us directly.</p><p><a href="tel:+38267573413">{phone}</a><br><a href="mailto:{email}">{email}</a></p>{whatsapp()}</div><div id="enquire">{form()}</div></div>','stone'),'book a Montenegro tour direct')
articles=[
('kotor-cruise-planning','How much time do you have in Kotor?','Work backwards from all aboard.','Write down the time you must be on board, the last tender if there is one, and when you expect to step ashore. The difference between those times is your starting point. Leave room for the return journey and any wait at the pier.','If Perast is your priority, mention it when you enquire. A shorter list of stops makes it easier to spend time on the island and still enjoy Kotor on foot.','kotor-shore-excursion','Kotor cruise planning'),
('bar-or-budva','Bar or Budva for Lake Skadar?','Your town changes the journey.','From Bar, the route takes in Virpazar before the viewpoint above Sveti Stefan on the way home. From Budva, you see the coast first and return by the serpentine road.','Choose the departure closest to your accommodation. If you are arriving on a ship, compare the shorter Bar shore route first.','montenegro-highlights','Lake Skadar from Budva'),
('packing-durmitor','What to pack for Durmitor','Plan for a long day and a change of temperature.','Pack a layer you can reach without unpacking your bag, shoes with grip for the lakeside and water for the drive. Save room for a rain shell even if the morning looks bright on the coast.','Ask about the length of the Black Lake walk and when you will stop for lunch. If a long mountain road is a concern, discuss the drive before choosing a date.','durmitor-tara','what to pack Durmitor')]
for k,t,d,a,b,ref,kw in articles:
    info(k,t,d+' '+a.split('.')[0]+'.',kw,wrap('<div class="reading"><h2>Plan the day</h2><p>'+a+'</p><p>'+b+'</p><a class="link" href="'+ref+'.html">Explore '+routes[ref]['name']+' →</a></div>'),routes[ref]['images'][0],'Travel guide')
page('travel-guide','Montenegro travel guide','Local advice for planning a cruise stop, choosing a Lake Skadar departure and packing for Durmitor.',wrap(tag('Notes from Montenegro')+'<h1>Travel guide</h1><div class="cards">'+''.join(f'<a class="card" href="{k}.html"><div class="cover">{image(routes[ref]["images"][0])}</div><div class="pad"><h3>{t}</h3><p>{d}</p>Read guide →</div></a>' for k,t,d,a,b,ref,kw in articles)+'</div>')+final(),'Montenegro travel guide')
for k,t,d,secs in [
('booking-terms','Booking terms','How to request a trip, check your quote and confirm arrangements with Royal Services Montenegro.',[
('Sending a request','Choose a tour or transfer and send your preferred date, party size and pickup location. An enquiry does not reserve seats or charge your card.'),
('Before you agree','Check the service, price in euros, pricing unit, extras, payment method, deposit, cancellation deadline and any minimum group size in the written offer. Ask for anything missing before accepting.'),
('Your trip','Keep your written confirmation with the local meeting time, place and contact details. Tell us promptly about schedule changes. For a cruise, agree on the planned return time before you book.')]),
('cancellation','Cancellations & changes','How to request a change, check deadlines and ask about refunds for a tour or transfer.',[
('Before you book','Ask for the cancellation deadline, applicable charges, minimum group size and refund conditions for your specific tour. Terms can differ between providers and booking channels.'),
('If your plans change','Send your reference, date and requested change using the contact on your confirmation. Ask for written acknowledgement and details of any refund. If you booked on a marketplace, use its booking page to manage your reservation.'),
('Weather or port changes','Contact us if your ship changes its call or conditions affect a boat ride. Check the available alternatives and the terms that apply to your booking before deciding.')]),
('privacy','Privacy notice','How Royal Services d.o.o. in Montenegro handles website enquiries and optional analytics.',[
('Your enquiry','In local preview, saving a test enquiry stores its contents on this computer until deleted. The tour form prepares your message in your browser. You choose whether to send it using WhatsApp or your email app. The contact details, trip dates and notes you send help Royal Services d.o.o. answer your request and arrange services. Please omit card information and sensitive personal details.'),
('Services you use','Your email provider or WhatsApp processes messages you send through it. Map and review services receive your browser request only if you load a map or follow an external link. Hosting requests may include your IP address, page and device data. Optional Google Analytics is off by default.'),
('Your choices','You can withdraw analytics permission in Cookie preferences. To ask about access, correction, deletion, retention or how information is shared for a trip, email royalservicesme@gmail.com. Include enough detail to identify your request.')]),
('cookies','Cookie preferences','How to choose whether to share optional usage statistics while browsing Royal Services Montenegro.',[
('Default settings','Tour search and enquiries work with analytics off. This site stores your analytics choice in browser storage on this device. Clearing site data removes that choice.'),
('Optional analytics','If you accept, Google Analytics may set _ga cookies to measure visits, tour views and clicks on booking and WhatsApp links. The site does not send the content of your enquiry to Google Analytics. Change your choice at any time using the button below.')])]:
    body=''.join(f'<h2>{s}</h2><p>{p}</p>' for s,p in secs)
    page(k,t,d,wrap(tag('Royal Services Montenegro')+f'<h1>{t}</h1><div class="reading">{body}</div>'+( '<button class="btn" data-consent>Cookie preferences</button>' if k in ['cookies','privacy'] else '')+'<p><a href="contact.html">Contact our team →</a></p>'),t+' Royal Services')
Path('output/launch').mkdir(parents=True,exist_ok=True)
with open('output/launch/SEO.csv','w',encoding='utf-8-sig') as fp:
    writer=csv.writer(fp);writer.writerow(['URL','Primary keyword','Title','Meta description']);writer.writerows(index)
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc></url>\n' for u,*_ in index)+'</urlset>\n')
Path('robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n')
print('Built',len(index),'pages')

with open('output/launch/photos.csv','w',encoding='utf-8-sig') as fp:
    writer=csv.writer(fp)
    writer.writerow(['Asset','Alternative text'])
    writer.writerows(pics.items())

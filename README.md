# Royal Services Montenegro

Engleski sajt za ture i transfere. Grana `main` sadrži izvorni kod i generisane statičke stranice.

## Pregled na Mac-u

Dvoklik na **Pokreni sajt.command** ili iz korijena projekta pokreni `python3 preview.py`. Potreban je Python 3.9+ bez dodatnih biblioteka. Pregled sluša samo na 127.0.0.1. Otvori [sajt](http://127.0.0.1:8088/) ili [lokalni panel](http://127.0.0.1:8088/office). Terminal sa procesom ostavi otvoren dok koristiš pregled. Za zaustavljanje pritisni Ctrl+C.

## Cijene, upiti i testiranje

- U panelu otvori turu i polazište, upiši cijenu po osobi u eurima i izaberi “Sačuvaj izmjenu”. Osvježi otvorenu stranicu ture. Prazna cijena znači ponudu na upit. Prije izmjene postojeće ponude provjeri da li link za plaćanje odgovara novoj cijeni.
- Test upita možeš probati na stranici ture. Izaberi “Send enquiry”, popuni obrazac probnim podacima i klikni “Save test enquiry”. U panelu pogledaj upit i nacrte, promijeni stanje ili obriši probni upit. Lokalna SQLite baza .local-royal/preview.sqlite nije javni dio sajta. Lokalni panel nema prijavu, zato koristi samo probne podatke na svom računaru.
- Za turu sa cijenom izaberi “Group” i odgovarajući grad. Otvori “Instant booking · test only” i probaj uspjeh ili odbijanje. Simulacija koristi cijenu iz kataloga i ne rezerviše stvarna mjesta. Nema stvarnih kartica, naplate ni slanja potvrda.
- WhatsApp i e-mail dugmad otvaraju aplikaciju sa pripremljenom porukom. Korisnik je šalje iz svoje aplikacije. Ne koristi stvarne kontakt kanale za probu. Opšti upiti ostaju na zahtjev do potvrde tima.
- Polje za HTTPS adresu u panelu podržava provjereni link spoljnog servisa za rezervaciju i kartice. Prikazuje dugme samo za podešenu turu i grad. Pri testiranju unesi samo adresu probnog okruženja. Raspoloživost, plaćanje i automatska dostava potvrda zavise od povezanog servisa [CONFIRM]. Nema ključeva u HTML-u. Stari Node backend nije pokrenut niti je dio lokalnog toka.
- Postojeći GA4 se ne učitava na localhostu. Na glavnom domenu potreban je pristanak u Cookie preferences. Izbor se može opozvati na svakoj stranici.

## Sadržaj i održavanje

- `site/departures.csv` sadrži grad, trajanje, iznos, bilješke i opcioni link po polazištu za ture. Polazni podaci su iz zadaci/.
- `site/transfers.csv` sadrži aerodrom, odredište i cijene u eurima sa PDV-om. Prva cijena je za kombi (Minivan), a druga za auto (Car). Iste podatke koriste obje stranice sa cjenovnikom i obrazac za upit.
- `site/catalog.py` sadrži rute i tekstove itinerera. Opise, pravne stranice i zajedničke komponente uređuj u `site/build.py`. Pitanja i odgovori su u `site/faq.txt`.
- Pokreni `python3 site/build.py` poslije uređivanja. Generator ponovo pravi HTML, js/trips.js, sitemap.xml, robots.txt i SEO tabele. Direktno uređivanje generisanih stranica bilo bi izgubljeno pri ponovnom pokretanju.
- Za izgled i ponašanje koriste se css/royal.css i js/royal.js. SVG logotipi, optimizovane fotografije i lokalni WOFF2 fontovi nalaze se u assets/.
- Pokreni `python3 site/validate.py` za lokalne linkove, naslove i strukturirane podatke. Sa pokrenutim pregledom i instaliranim Playwright-om, `node site/check.cjs` provjerava prikaz, formu, pretragu i testno plaćanje. CHROMIUM_PATH je opcioni put do preglednika. Test koristi početne cijene iz kataloga, blokira spoljne zahtjeve i briše samo upite koje je sam napravio.
- Generator lokalno pravi SEO tabelu i popis fotografija u `output/launch/`.

## Objava preko GitHuba

Prije slanja izmjena pokreni generator i provjeru. Na serveru povuci provjereni commit iz grane `main` u radni direktorijum izvan javnog direktorijuma. Za objavu izdvoji samo HTML stranice, `robots.txt`, `sitemap.xml`, `assets/`, `css/royal.css`, `js/royal.js`, `js/trips.js` i fotografije sa prethodnih javnih adresa. Sačuvaj prethodnu verziju prije aktiviranja nove.

Lokalni panel, baza, izvorni kod, Git istorija, `zadaci/` i `output/` ne pripadaju javnom direktorijumu. Nginx direktno služi statičke fajlove. Na serveru se za ovaj sajt ne pokreću lokalni pregled i Node backend.

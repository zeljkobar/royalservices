"""English tour records. Times in stop labels are time at the stop."""
from pathlib import Path
import csv

routes = {}
def route(key, name, kind, images, intro, stops, included, extras, access, pack, place):
    routes[key] = dict(key=key,name=name,kind=kind,images=images.split(),intro=intro,stops=stops.split('|'),included=included,extras=extras,access=access,pack=pack,place=place,departures=[])

route('kotor-shore-excursion','Kotor shore excursion','Cruise','kotor-bay lady-of-rocks tours-kotor',
'Take a boat from Perast to Our Lady of the Rocks, follow the shore through Risan and see Kotor Bay from above before returning to the old town.',
'Perast & Our Lady of the Rocks · 75 min|Risan and the bay road · 30 min|Ferry crossing · 15 min|Porto Montenegro in Tivat · 45 min|Trojica viewpoint · 10 min|Kotor Old Town · drop-off and free time',
'Return boat ride from Perast to the island.','Ask about museum entry and any time for refreshments.','Boat boarding, cobbles and a ferry crossing. Tell us about any help you need on steps.','Walking shoes, water and your ship’s all-aboard time.','Perast')
route('montenegro-highlights','Lake Skadar & Cetinje','Day trip','lake-skadar skadar-boat tours-budva',
'Watch the reeds open onto Lake Skadar on a boat from Virpazar. Follow the bends of the river to the old royal capital, with time for lunch along the way.',
'Lake Skadar at Virpazar · 75 min, including a 1-hour cruise|Pavlova Strana viewpoint · 10 min|Rijeka Crnojevića · 20 min|Optional lunch at Belveder · 60 min|Cetinje · 75 min',
'Hotel pickup and return, the lake cruise and national park entry.','Lunch is optional. Ask about meal costs before booking.','A boat step and town walks. The road back towards the bay has tight bends on some departures.','Sun protection, a light layer for the lake and flat shoes.','Virpazar')
route('durmitor-tara','Durmitor & Tara Canyon','Day trip','durmitor',
'Trade the coast for pine forests and two hours beside Black Lake. At Đurđevića Tara Bridge, look down into the canyon or ask about the optional zip line.',
'Optional break near Nikšić · 20 min|Black Lake, Durmitor · 2 hours|Đurđevića Tara Bridge · 45 min|Optional lunch at Izvor · 60 min|Nevidio Canyon viewpoint on the return',
'Durmitor National Park entrance.','Ask for separate costs for the zip line and lunch.','A long drive on winding roads with uneven lakeside paths. Ask us about shorter walking options.','A warm layer, shoes with grip and water.','Crno Jezero, Žabljak')
route('bar-shore-excursion','Bar shore excursion','Cruise','budva-riviera lake-skadar tours-budva',
'Walk the lanes of Budva and Stari Bar with a stop at Lake Skadar in between. Tell us whether you prefer a lake cruise or a taste of local wine and food.',
'Budva Old Town · 60 min|Sveti Stefan viewpoint · 10 min|Lake Skadar · 75 min, optional cruise or tasting|Stari Bar · 60 min|Return to Bar',
'The planned route starts and ends in Bar. Ask for an itemised quote.','Check the cost of your lake activity and any entrance tickets.','Stone streets, slopes and steps in the old towns. Ask about the route if you use a mobility aid.','Comfortable shoes, a hat and your ship’s schedule.','Stari Bar')
route('blue-cave','Blue Cave & Kotor Bay','Boat tour','blue-cave lady-of-rocks kotor-bay',
'Spend three hours on the water between Perast, Our Lady of the Rocks, the submarine tunnels and the Blue Cave. From Budva, the day also takes in Kotor by road.',
'Meet at your agreed pickup point|Speedboat circuit · 3 hours|Perast and Our Lady of the Rocks|Submarine tunnels and Blue Cave|Return to your starting area',
'Three-hour speedboat trip.','Ask about any island admission fees. Sea conditions can affect access to the cave.','Boarding a speedboat involves steps and the ride can be bumpy. Discuss mobility needs before booking.','Sun protection, a light jacket and a dry bag.','Blue Cave, Luštica')
route('kotor-bay','Kotor Bay in a day','Day trip','sunset-cruise kotor-bay budva-riviera',
'See the bay from the water, the streets of Kotor and the cable car. Start with a wide view from Trojica before heading down to Perast.',
'Trojica viewpoint · 10 min|Perast and the island boat ride · 75 min|Kotor Old Town · 75 min|Kotor Cable Car · 90 min|Budva Old Town viewpoint · 10 min',
'Return boat trip from Perast to Our Lady of the Rocks.','Check the cable car fare and any island entry tickets with us.','Cobbled lanes, boat boarding and heights. Ask about alternatives if the cable car is unavailable.','Flat shoes, water and a light layer for the upper station.','Kotor Cable Car')
route('lovcen-cetinje','Lovćen, Cetinje & Lipa Cave','Day trip','blue-cave sunset-cruise',
'Go from the old royal capital to a viewpoint in Lovćen National Park and the underground chambers of Lipa Cave. The order of stops depends on your departure town.',
'Cetinje · 45 min|Lovćen and the Njegoš Mausoleum viewpoint · 75 min|Optional lunch at Belveder · 60 min|Lipa Cave · 90 min',
'Ask which tickets are covered for your departure.','Confirm park, cave and mausoleum fees and the cost of lunch.','Expect mountain bends, stairs and uneven cave surfaces. Ask about a route with fewer steps.','Closed shoes and a warm layer for the cave.','Lipa Cave')
route('ostrog-monastery','Ostrog Monastery','Private','ostrog',
'Look up at the white monastery set into the cliff. Ask for a private visit with time to pause at the viewpoints and explore at your own pace.',
'Pickup at your agreed meeting point|Drive towards the monastery|Time at Ostrog and a viewpoint|Return to the coast',
'Request a quote covering transport and the guiding you need.','Check lunch, local transport and any additional stops.','Steep approaches and steps. Tell us how far you can walk before choosing a route.','Clothing that covers shoulders and knees, comfortable shoes and water.','Ostrog Monastery')
route('shkoder-albania','Shkodër & Bar Old Town','Private','tours-budva budva-riviera',
'Combine the stone lanes of Stari Bar with a private visit across the border to Shkodër. Choose how you split the day between the two towns.',
'Coastal pickup|Stari Bar walk|Border crossing and Shkodër visit|Return to Montenegro',
'Ask for a private transport and guide quote.','Check meals and admission fees. Confirm entry requirements with the relevant authorities before travel.','Uneven paving and a border crossing with variable waiting times.','Required travel documents and walking shoes.','Shkodër, Albania')
route('dubrovnik-montenegro','Montenegro from Dubrovnik','Private','kotor-bay budva-riviera',
'Tell us where you are staying in Dubrovnik and choose a private day across the border. Start with Perast and Kotor, then ask which extra stop fits the day.',
'Agreed pickup in Dubrovnik|Border crossing|Suggested stops in Perast and Kotor|Return to Dubrovnik',
'Ask for an itemised quote for your party.','Confirm boat tickets, meals and other optional stops separately.','Time at the border varies. Ask for a shorter route if you have a fixed return deadline.','Required travel documents, a day bag and walking shoes.','Perast')
with Path('site/departures.csv').open(encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        assert row['town'] and (not row['eur'] or int(row['eur'])>0)
        routes[row['tour']]['departures'].append(row)

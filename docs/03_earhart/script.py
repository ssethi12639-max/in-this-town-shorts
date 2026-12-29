"""Documentary #3: Amelia Earhart, the last flight (a history mystery). Kept under 14:30 while the channel is unverified.

Facts checked against Wikipedia's 'Amelia Earhart', 'Fred Noonan', 'Howland Island', 'Nikumaroro' and 'USCGC Itasca (1929)'
articles (fetched 29 Dec 2026). Quotations are verbatim from those articles. Photos: public domain, via Wikimedia Commons
(see credits.json). Maps: Natural Earth coastlines (public domain). Animations: our own (engine/docu_air.py).
Render:  python3 docs/03_earhart/script.py [--stills 12,80,...] [--plan] [--meta]
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "engine"))
from docu import Beat, Film, photo, chapter_card, title_card, quote_card, stat_card, list_card, anim, split  # noqa: E402
from docu_air import world_route, pacific_map, electra, radio_log, rdf_loop, howland_scale, two_clocks  # noqa: E402

A = os.path.join(HERE, "assets")
CRED = json.load(open(os.path.join(HERE, "credits.json")))
WORDS = "Her own words, as reported · re-created reading"

def P(key, z=(1.0, 1.12), p0=(0.5, 0.5), p1=None, fit=None):
    c = CRED[key]; a = c["author"]
    return photo(key, z=z, p0=p0, p1=p1, fit=fit, credit=f"{a} · public domain")

def MAP(mode, title="", marks=()):
    return anim(pacific_map(mode, title, marks))

beats = [
    # ------------------------------------------------------------ cold open
    Beat("Before dawn on the second of July, 1937, a Coast Guard cutter sat off a tiny island in the middle of the Pacific Ocean, listening.",
         [P("itasca", z=(1.0, 1.15)), anim(electra("night"))], lead=1.2, mood="dread", tag="2 JULY 1937 · HOWLAND ISLAND"),
    Beat("Somewhere out in the dark, a silver twin-engined plane was flying towards it. At the controls was the most famous woman pilot in the world.",
         [anim(electra("dawn")), P("nasa_portrait", z=(1.0, 1.12), p0=(0.45, 0.5))]),
    Beat("As the sun came up, her voice on the radio grew louder and louder. She was close. She asked the ship for a bearing. She said she couldn't see it.",
         [anim(radio_log(6, 2))]),
    Beat("Then the voice stopped. And Amelia Earhart and her navigator, Fred Noonan, were never heard from again.",
         [anim(electra("gone", "2 July 1937")), P("electra_nose", z=(1.05, 1.2))], pause=1.4),
    Beat("This is the story of her last flight, and of the mystery it left behind.", [P("dressed", z=(1.0, 1.08), fit=True)], pause=1.0),
    Beat("", [title_card("AMELIA EARHART", "THE LAST FLIGHT")], hold=6.0, mood="tense"),

    # ------------------------------------------------------------ 1
    Beat("", [chapter_card(1, "From America")], hold=4.2, mood="calm"),
    Beat("Amelia Earhart was born in Atchison, Kansas, in 1897. From her twenties, she began to fly, and to save for her own aeroplanes.",
         [P("first_plane", z=(1.0, 1.12), p0=(0.5, 0.25)), P("portrait_pd", z=(1.0, 1.08), fit=True)],
         lower=("Amelia Earhart", "Born 24 July 1897 · Atchison, Kansas")),
    Beat("In 1928, she became the first woman to cross the Atlantic by aeroplane. But only as a passenger. The men did the flying. Afterwards, she told reporters exactly how she felt about that.",
         [P("y1928", z=(1.0, 1.15), p0=(0.5, 0.35), fit=False)]),
    Beat("I was just baggage, like a sack of potatoes. Maybe someday I'll try it alone.", [quote_card("1928", "EARHART", "I was just baggage, like a sack of potatoes ... maybe someday I'll try it alone.", WORDS)], pause=1.0),
    Beat("Four years later, she did. In May 1932, she flew alone and non-stop from Newfoundland, and landed in a pasture in Northern Ireland. A farm hand asked her if she had flown far. From America, she said.",
         [P("loc_portrait", z=(1.0, 1.12), p0=(0.45, 0.4)), P("dressed", z=(1.1, 1.25), p0=(0.5, 0.35), fit=False)],
         tag="20 MAY 1932"),
    Beat("She was the first woman to do it. Congress awarded her the Distinguished Flying Cross, and France made her a knight of the Legion of Honour. By then she had married the publisher George Putnam. She wrote best-selling books, helped found the Ninety-Nines, a club for women pilots, and became a counsellor for women students at Purdue University.",
         [P("putnam", z=(1.1, 1.25), p0=(0.45, 0.4)), P("hoover", z=(1.0, 1.05), fit=True)]),

    # ------------------------------------------------------------ 2
    Beat("", [chapter_card(2, "The Flying Laboratory")], hold=4.2, mood="calm"),
    Beat("In 1936, she started planning the biggest flight of her life. Others had flown around the world. But Earhart would follow a route close to the equator. At about twenty-nine thousand miles, it would be the longest of them all.",
         [anim(world_route(0.0, 1.0, True, "The planned route", (0, 29000)))]),
    Beat("Purdue set up a fund that paid for a brand-new Lockheed Electra ten E. It was fitted with extra fuel tanks and many other changes. Earhart called it her flying laboratory.",
         [P("electra_usaf", z=(1.0, 1.1), fit=True), split(P("nasa_portrait", z=(1.1, 1.25), p0=(0.6, 0.45)), anim(electra("cruise")))],
         lower=("Lockheed Electra 10E", "Twin engines · extra fuel tanks")),
    Beat("Finding small islands in a huge ocean needed a navigator. She chose Fred Noonan. He had spent twenty-two years at sea, sailing around Cape Horn seven times, and had then helped chart Pan American's clipper routes across the Pacific.",
         [stat_card("22 years", "at sea", "Around Cape Horn seven times"), MAP("leg", "Pan American charted routes across the Pacific")], lower=("Fred Noonan", "Navigator · born 1893")),

    # ------------------------------------------------------------ 3
    Beat("", [chapter_card(3, "A False Start")], hold=4.2, mood="tense"),
    Beat("The first attempt, in March 1937, went west, from Oakland to Honolulu. On the next take-off, from a Navy airfield at Pearl Harbor, the plane ground-looped. The landing gear collapsed and the Electra skidded on its belly. Nobody was hurt, but the plane had to be shipped back to California for repairs.",
         [anim(electra("lae")), P("electra_usaf", z=(1.15, 1.3), p0=(0.4, 0.5), fit=False)], tag="20 MARCH 1937"),
    Beat("Nobody knows exactly why it happened. Some witnesses said they saw a tyre blow. Others, including her technical adviser, blamed a mistake by Earhart.",
         [P("electra_usaf", z=(1.0, 1.1), fit=True)]),
    Beat("Noonan had already spotted another problem. There was nothing on board to take star sightings with, except an ordinary ship's sextant. So he borrowed a modern bubble octant, made for navigating in the air.",
         [anim(electra("night")), stat_card("1", "bubble octant", "Borrowed by Noonan for the flight")]),
    Beat("When they tried again, they went the other way, east. Putnam pushed to take out some of the navigation, radio and safety equipment, to save weight. The crew's only skilled radio operator, Harry Manning, had left. Now it was just two of them.",
         [anim(world_route(0.0, 0.18, False, "Second attempt: eastward")), P("putnam", z=(1.15, 1.3), p0=(0.6, 0.35))]),
    Beat("Earhart explained why Noonan was coming all the way.",
         [quote_card("30 MAY 1937", "EARHART", "Now I am taking Captain Noonan the whole distance to save time on occasion.", WORDS)], pause=1.2),

    # ------------------------------------------------------------ 4
    Beat("", [chapter_card(4, "Around the World")], hold=4.2, mood="hope"),
    Beat("On the first of June, they left Miami. They crossed the Caribbean to South America, then the South Atlantic to Africa. From the Red Sea, they made the first ever non-stop flight to India.",
         [anim(world_route(0.15, 0.62, False, "June 1937", (3500, 15000)))], tag="1 JUNE 1937"),
    Beat("The engines were so loud that the two of them mostly talked in writing. Earhart kept notes along the way. One, from early in the trip, shows how she was starting to trust her navigator.",
         [P("darwin", z=(1.0, 1.1), fit=True)]),
    Beat("Six thirty-five. We sight a reef. Freddie said we'd pass one at six forty. Pretty good.",
         [quote_card("JUNE 1937", "EARHART", "6:35. We sight a reef. Freddie said we'd pass one at 6:40. Pretty good.", "From her flight notes · re-created reading")], pause=1.0),
    Beat("Then on, across Burma, Siam and the Dutch East Indies. Earhart fell ill with dysentery. In Darwin, their direction finder was repaired, and their parachutes were sent home.",
         [anim(world_route(0.62, 0.95, False, "Through Asia", (15000, 21000))), P("darwin", z=(1.1, 1.25), p0=(0.5, 0.4))]),
    Beat("On the twenty-ninth of June, they landed at Lae, in New Guinea. They had come about twenty-two thousand miles. Seven thousand were left, and every one of them was over the Pacific.",
         [stat_card("22,000", "miles flown", "7,000 to go, all of it over the Pacific"), anim(world_route(0.95, 1.0, True, "Lae, New Guinea", (21000, 22000)))]),

    # ------------------------------------------------------------ 5
    Beat("", [chapter_card(5, "The Hardest Leg")], hold=4.2, mood="tense"),
    Beat("The next stop was Howland Island. It is a flat sliver of land, about two kilometres long, five hundred metres wide, and three metres high. It was two thousand five hundred and fifty-six miles away.",
         [anim(howland_scale())]),
    Beat("A few young men from Hawaii lived there, as colonists, and a rough landing field had been cleared for the Electra.",
         [P("howland_house", z=(1.0, 1.12)), MAP("leg", "Lae to Howland Island")], lower=("Howland Island", "Government House, 1937")),
    Beat("They were students and former students of the Kamehameha School for Boys in Honolulu. The landing field was named Kamakaiwi Field, after James Kamakaiwi, the leader of the first group, who spent more than three years on the island.",
         [P("howland_house", z=(1.15, 1.3), p0=(0.4, 0.55))]),
    Beat("To help them find it, the Coast Guard sent the cutter Itasca. The ship would talk to the plane by radio, send a homing signal, take radio bearings on the plane, and make a column of black smoke that could be seen over the horizon.",
         [P("itasca", z=(1.1, 1.25), p0=(0.5, 0.45)), split(P("itasca", z=(1.0, 1.1)), anim(rdf_loop("works")))], lower=("USCGC Itasca", "Picket ship at Howland Island")),
    Beat("At ten in the morning on the second of July, the heavily loaded Electra took off from Lae with about eleven hundred gallons of fuel. The flight was expected to take about twenty hours.",
         [anim(electra("lae", "Lae, 10:00 a.m.", "About 1,100 gallons of fuel on board")), MAP("leg", "2 July 1937")], tag="2 JULY 1937 · 10:00 A.M."),
    Beat("In the afternoon, Earhart reported they were at ten thousand feet, but coming down because of thick cloud. At five o'clock, seven thousand feet, and a hundred and fifty knots. Then night fell over the Pacific.",
         [anim(electra("night", "7,000 feet · 150 knots")), stat_card("20 hours", "expected flying time", "Lae to Howland Island")]),

    # ------------------------------------------------------------ 6
    Beat("", [chapter_card(6, "The Loudest Signal")], hold=4.2, mood="dread"),
    Beat("On the Itasca, the first calls came in at two forty-five in the morning. Cloudy and overcast, broken up by static. The plane was still far away.",
         [anim(radio_log(2, 0)), P("itasca", z=(1.2, 1.35), p0=(0.45, 0.4))], tag="ITASCA · 2:45 A.M."),
    Beat("At six fourteen, Earhart said they were within two hundred miles, and asked the ship to take a bearing on her. She whistled into the microphone, to give them a signal to follow. But the ship's direction finder could not tune in to her frequency.",
         [anim(radio_log(3, 2)), anim(electra("dawn", "6:14 a.m.", "About 200 miles out"))], tag="6:14 A.M."),
    Beat("Leo Bellarts, the radioman, said later: I was sitting there sweating blood, because I couldn't do a darn thing about it.", [quote_card("2 JULY 1937", "LEO BELLARTS, ITASCA RADIOMAN", "I was sitting there sweating blood because I couldn't do a darn thing about it.", "His words, as reported later · re-created reading")], pause=1.0),
    Beat("At six forty-five, she asked again. A hundred miles out. Then, just after seven thirty, the log records that the plane had only half an hour of fuel left. They thought they were near the ship, but they couldn't see it. They were flying at a thousand feet.",
         [anim(radio_log(5, 3)), anim(electra("low", "1,000 feet", "Looking for Howland"))], tag="7:30–7:40 A.M."),
    Beat("At seven fifty-eight, she said she could not hear the Itasca. On the ship, her signal was as loud as it could possibly be. She was right there, somewhere close by.",
         [anim(radio_log(6, 5)), anim(electra("low"))], tag="7:58 A.M."),
    Beat("Her last message said they were flying north and south along a line of position, one fifty-seven, three three seven. A line that Noonan would have drawn on his chart through Howland.",
         [MAP("lop", "The line of position"), anim(radio_log(7, 6))]),
    Beat("After that, the radio was silent.", [anim(electra("gone"))], pause=2.0, mood="dread"),

    # ------------------------------------------------------------ 7
    Beat("", [chapter_card(7, "What Went Wrong")], hold=4.2, mood="tense"),
    Beat("A series of mistakes and failures probably came together on that final approach. The Electra's direction finder had been fitted just before the flight. Earhart's only training on it was a brief introduction at the Lockheed factory.",
         [split(P("electra_nose", z=(1.2, 1.35), p0=(0.5, 0.4)), anim(rdf_loop("works"))), P("nasa_portrait", z=(1.0, 1.15), p0=(0.4, 0.45))]),
    Beat("A loop aerial finds a radio beacon by turning until the signal drops to a sharp minimum. Near Howland, Earhart could hear the Itasca's signal. But she could not find a minimum, so she could not tell which way the ship was. It had failed in a test at Lae, too.",
         [anim(rdf_loop("fails"))]),
    Beat("The plane and the ship had also planned their radio schedules using times half an hour apart. Later research found Howland was misplaced on their chart by about five nautical miles. And some film suggests an aerial under the plane may have snapped off on take-off.",
         [anim(two_clocks()), MAP("lop", "About 5 nautical miles")]),
    Beat("Decades later, a retired Navy captain who studied the radio records concluded the flight had suffered from poor planning and worse execution.",
         [P("electra_usaf", z=(1.0, 1.12), fit=True)]),

    # ------------------------------------------------------------ 8
    Beat("", [chapter_card(8, "The Search")], hold=4.2, mood="tense"),
    Beat("About an hour after the last message, the Itasca began to search, north and west of the island. The Navy joined in. For more than two weeks, ships and planes combed the ocean.",
         [MAP("search", "The search"), P("itasca", z=(1.0, 1.12), p0=(0.6, 0.5))], tag="2–19 JULY 1937"),
    Beat("It cost four million dollars, the most expensive air and sea search in American history up to that time. It found nothing. Not a piece of the plane, and no sign of Earhart or Noonan.",
         [stat_card("$4 million", "the costliest search to date", "No trace of the Electra")]),
    Beat("The government's investigation concluded that Earhart's plane had run out of fuel and crashed into the ocean.",
         [anim(electra("gone")), MAP("search", "The official conclusion")]),
    Beat("In the days afterwards, people reported hearing radio calls that seemed to come from Earhart. Many turned out to be hoaxes. Putnam paid for his own search of nearby islands. In January 1939, Amelia Earhart was declared legally dead.",
         [anim(radio_log(7, 7)), P("putnam", z=(1.0, 1.1), fit=True)], tag="5 JANUARY 1939"),

    # ------------------------------------------------------------ 9
    Beat("", [chapter_card(9, "The Island")], hold=4.2, mood="dread"),
    Beat("Follow that line of position to the south-east, and about four hundred miles from Howland, you reach a coral atoll. Then it was called Gardner Island. Today, it's Nikumaroro.",
         [MAP("niku", "Gardner Island"), P("niku_sat", z=(1.0, 1.25), p0=(0.5, 0.5))], lower=("Nikumaroro", "Then: Gardner Island")),
    Beat("During the search, Navy planes flew over it, and noted signs of recent habitation, but they believed the island was empty. In 1940, thirteen bones were found there. The island's British administrator, Gerald Gallagher, believed they could just possibly be hers. They were sent to Fiji, where a doctor decided they came from a man.",
         [P("niku_lagoon", z=(1.0, 1.15)), P("niku_pandanus", z=(1.0, 1.08), fit=True)], tag="SEPTEMBER 1940"),
    Beat("But in 2018, the anthropologist Richard Jantz took a fresh look, using modern forensic software. His report said.",
         [P("niku_lagoon", z=(1.15, 1.3), p0=(0.3, 0.5))]),
    Beat("The bones are consistent with Earhart in all respects we know or can reasonably infer.", [quote_card("2018", "RICHARD JANTZ", "The bones are consistent with Earhart in all respects we know or can reasonably infer.", "His words, as reported · re-created reading")], pause=1.0),
    Beat("A research group called TIGHAR searched the island for decades. They found pieces of a woman's makeup compact, American bottles from before the war, and a piece of aircraft aluminium that resembles a patch seen in photos of her plane. But nothing conclusive. In 2019, Robert Ballard searched the reef slopes for the plane, and found no trace of it.",
         [P("niku_sat", z=(1.25, 1.5), p0=(0.8, 0.45)), P("niku_pandanus", z=(1.1, 1.2), fit=True)]),
    Beat("His chief operating officer said: we felt like if her plane was there, we would have found it pretty early in the expedition.",
         [P("niku_lagoon", z=(1.0, 1.1), p0=(0.7, 0.5))]),

    # ------------------------------------------------------------ 10
    Beat("", [chapter_card(10, "Still Missing")], hold=4.2, mood="calm"),
    Beat("Other theories have come and gone. Some believe they were captured by Japanese forces, in the islands Japan then controlled. Others, that they turned back towards New Britain.",
         [MAP("theories", "The theories")]),
    Beat("In 1990, an Australian veteran said that in 1945 he had seen a wrecked plane in the jungle there. Searches found nothing. And a book in 1970 claimed Earhart had survived, and was living in America under another name. The woman it named sued, and the publisher withdrew the book.",
         [MAP("theories", "The theories"), P("y1928", z=(1.1, 1.2), p0=(0.5, 0.3), fit=False)]),
    Beat("But most historians believe the simplest answer. The Electra ran out of fuel, came down in the ocean near Howland, and sank. Richard Black, a Navy officer who was in the Itasca's radio room that morning, said this in 1982.",
         [anim(electra("gone")), P("itasca", z=(1.0, 1.1))]),
    Beat("The Electra went into the sea about ten a.m., July second, 1937, not far from Howland.", [quote_card("1982", "RICHARD BLACK", "The Electra went into the sea about 10 am, July 2, 1937, not far from Howland.", "His words, as reported · re-created reading")], pause=1.0),
    Beat("If so, it lies about five kilometres down. Deep-sea sonar searches in 2003 and 2006, and another expedition in 2024, found nothing.",
         [anim(howland_scale()), stat_card("5 km", "of water near Howland", "Searches: 2003, 2006, 2024")]),
    Beat("Amelia Earhart spent her life showing what a woman pilot could do. On that last morning, she was so close that her voice filled the Itasca's radio room. Somewhere out there, in the deep water near a tiny island, the answer is still waiting.",
         [P("y1928", z=(1.0, 1.12), p0=(0.5, 0.3), fit=False), P("dressed", z=(1.0, 1.1), fit=True)], mood="hope"),
    Beat("", [title_card("AMELIA EARHART", "1897 – 1937")], hold=6.0),
]

if __name__ == "__main__" and "--meta" not in sys.argv:
    out = os.path.join(REPO, "videos", "doc03_earhart.mp4")
    film = Film(beats, A, out)
    print(f"duration {film.total/60:.2f} min, {len(film.shots)} shots, {sum(len(b.text.split()) for b in beats)} words")
    assert film.total <= 870, film.total
    work = "/tmp/claude-0/s/751400955196/scratchpad/doc03/build"
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        film.render(work, stills=ts); print("stills in", work)
    elif "--plan" in sys.argv:
        for s0, s1, sh, b in film.shots:
            print(f"{s0:7.1f} {s1 - s0:5.1f} {sh.kind:5s} {sh.kw.get('key') or ''} | {b.text[:50]}")
    else:
        print(film.render(work, target_mb=80))

# ---------------------------------------------------------------- upload text (python3 script.py --meta)
TITLE = "Amelia Earhart's Last Flight: The Signal That Went Silent"
HOOK = ("2 July 1937. Amelia Earhart and her navigator Fred Noonan are somewhere near Howland Island, a speck of land in the middle of the Pacific. "
        "Her voice on the Coast Guard's radio is as loud as it can be. Then it stops. This is the true story of her last flight: the route around "
        "the world, the radio failures on the final morning, the biggest search of its time, and the theories, from Nikumaroro to the deep ocean.")
TAGS = ["amelia earhart", "history mystery", "documentary", "fred noonan", "howland island", "nikumaroro", "aviation history",
        "unsolved mystery", "history documentary", "true story"]
CHAPTERS = {1: "From America", 2: "The Flying Laboratory", 3: "A False Start", 4: "Around the World", 5: "The Hardest Leg",
            6: "The Loudest Signal", 7: "What Went Wrong", 8: "The Search", 9: "The Island", 10: "Still Missing"}
_i = 0
for _b in beats:
    if not _b.text and _b.hold == 4.2 and _i < len(CHAPTERS):
        _i += 1; _b.chapter = CHAPTERS[_i]

def meta(film):
    def ts(s): s = int(s); return f"{s//60}:{s % 60:02d}"
    chapters = [("0:00", "Cold open")]
    for b in film.beats:
        if getattr(b, "chapter", None): chapters.append((ts(b.start), b.chapter))
    used = sorted({sh.kw["key"] for b in film.beats for s in b.shots for sh in ([s.kw["a"], s.kw["b"]] if s.kind == "split" else [s]) if sh.kind == "photo"})
    files = [f'{CRED[k]["title"].replace("File:", "")} ({CRED[k]["author"]})' for k in used]
    lines = [HOOK, "", "Chapters:"] + [f"{t} {name}" for t, name in chapters] + [
        "",
        "Photographs: public domain (US government, Library of Congress, and pre-1978 or unrenewed press photographs), via Wikimedia Commons. "
        "The 2014 satellite image of Nikumaroro is from NASA Earth Observatory (public domain); this channel is not affiliated with or endorsed by NASA.",
        "The animated scenes and maps (labelled \"Animated reconstruction\" on screen) are our own illustrations based on the written record; "
        "routes and positions are approximate, and they are not footage. Map coastlines: Natural Earth (public domain).",
        "The radio log on screen paraphrases the Itasca's log as summarised in the sources. Narration and the re-created readings use a synthetic voice; "
        "quotations are as given in the sources below.",
        "Sources: Wikipedia, 'Amelia Earhart', 'Fred Noonan', 'Howland Island', 'Nikumaroro', 'USCGC Itasca (1929)'.",
        "",
        "Files used: " + "; ".join(files) + ".",
        "",
        "#ameliaearhart #history #mystery",
    ]
    d = "\n".join(lines)
    assert len(d) < 5000, len(d)
    return {"title": TITLE, "description": d, "tags": TAGS, "duration_s": round(film.total, 1), "chapters": chapters}

if __name__ == "__main__" and "--meta" in sys.argv:
    m = meta(Film(beats, A, "/dev/null"))
    json.dump(m, open(os.path.join(HERE, "meta.json"), "w"), indent=1, ensure_ascii=False)
    print(m["title"]); print(m["description"]); print(m["duration_s"])

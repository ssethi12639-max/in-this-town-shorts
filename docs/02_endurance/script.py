"""Documentary #2: Endurance — Shackleton's escape from the Antarctic ice (1914-1917).

Facts checked against Wikipedia's 'Imperial Trans-Antarctic Expedition', 'Endurance (1912 ship)', 'Ernest Shackleton',
'Frank Worsley' and 'Elephant Island' articles (saved in the session scratchpad). Quotes are Shackleton's, Worsley's and
Hurley's own written words as given there.
Photos: Frank Hurley and the expedition (public domain, via Wikimedia Commons; only files tagged Public domain are used)
and NASA (public domain). Modern aerial film of Antarctic sea ice: NASA Operation IceBridge. See credits.json.
Animated scenes are our own reconstructions (engine/docu_polar.py), labelled on screen.
Render:  python3 docs/02_endurance/script.py [--stills 12,80,...] [--plan] [--preview SECONDS] [--meta]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "engine"))
from docu import (Beat, Film, photo, clip, chapter_card, title_card, quote_card, stat_card, list_card,  # noqa: E402
                  anim, split)
from docu_polar import ship_in_ice, drift_map, caird_voyage, hut_cutaway, floe_split, crossing_profile  # noqa: E402

A = os.path.join(HERE, "assets")
NADIR = os.path.join(A, "GSFC_20161208_Larsen_m12449_Scenic_nadirs.mp4")
ROSS = os.path.join(A, "GSFC_20140731_OIB_m11621_Across_the_Ross.mp4")
ICE_CREDIT = "Modern aerial footage of Antarctic sea ice · NASA Operation IceBridge"
WORDS = "Written account · re-created reading"

STAMPED = {"wreckage", "marooned", "boatsbeach"}    # library stamp in a top corner: always crop it out

def _unstamp(k, kw):
    if k in STAMPED:
        z = kw.get("z", (1.0, 1.12)); kw["z"] = (max(z[0], 1.2), max(z[1], 1.2))
        for f in ("p0", "p1"):
            x, y = kw.get(f) or kw.get("p0") or (0.5, 0.5); kw[f] = (x, max(y, 0.6))
    return photo(k, **kw)

def P(*keys, **kw):
    """Photo by key, falling back to the next key if a file is missing. Credit from credits.json source."""
    for k in keys:
        if os.path.exists(os.path.join(A, k + ".jpg")):
            kw.setdefault("credit", credit_for(k))
            return _unstamp(k, kw)
    sub = SUB.get(keys[0])                    # hand-picked stand-in from the photos we have, with its own framing
    if sub:
        k, p0, p1, z = sub
        kw.update(p0=p0, p1=p1, z=z); kw.setdefault("credit", credit_for(k))
        return _unstamp(k, kw)
    raise FileNotFoundError(keys)

#   missing key: (photo, focus start, focus end, zoom)
SUB = {
    "pressureship": ("pressure", (0.35, 0.6), (0.6, 0.4), (1.15, 1.35)),
    "heeledover": ("finalsink", (0.5, 0.3), (0.5, 0.55), (1.0, 1.25)),
    "shackleton": ("hurleyshack", (0.72, 0.6), (0.72, 0.5), (1.3, 1.5)),
    "deckwork": ("bows", (0.4, 0.35), (0.55, 0.45), (1.0, 1.2)),
    "lab": ("hurleyshack", (0.5, 0.5), (0.45, 0.55), (1.0, 1.15)),
    "hurley": ("bows", (0.66, 0.62), (0.66, 0.6), (1.4, 1.6)),
    "worsley": ("worsleysun", (0.5, 0.3), (0.5, 0.25), (1.2, 1.4)),
    "crean": ("eiparty", (0.3, 0.45), (0.35, 0.4), (1.3, 1.5)),
    "stancomb": ("boatsbeach", (0.55, 0.7), (0.45, 0.65), (1.2, 1.35)),
    "launchcaird": ("boatsbeach", (0.35, 0.55), (0.6, 0.55), (1.1, 1.3)),
    "firstlanding": ("boatsbeach", (0.5, 0.35), (0.5, 0.5), (1.0, 1.15)),
    "firstdrink": ("boatsbeach", (0.6, 0.45), (0.5, 0.45), (1.3, 1.45)),
    "eisland": ("glimpse", (0.3, 0.4), (0.4, 0.4), (1.3, 1.45)),
    "exdogs": ("glimpse", (0.4, 0.6), (0.6, 0.55), (1.0, 1.15)),
    "pups": ("inantarctica", (0.4, 0.6), (0.5, 0.5), (1.15, 1.0)),
    "icefield2": ("lead", (0.3, 0.5), (0.6, 0.5), (1.1, 1.25)),
    "kitchen": ("hurleyshack", (0.4, 0.55), (0.5, 0.45), (1.15, 1.0)),
    "stove": ("hurleyshack", (0.35, 0.4), (0.4, 0.45), (1.4, 1.6)),
    "s_oceancamp": ("hurleyshack", (0.5, 0.3), (0.5, 0.45), (1.2, 1.05)),
    "relaying": ("lead", (0.6, 0.5), (0.4, 0.55), (1.0, 1.15)),
    "sgpano": ("iss071e581850", (0.45, 0.5), (0.55, 0.5), (1.0, 1.15)),
    "cliffs": ("iss071e581850", (0.65, 0.45), (0.6, 0.5), (1.5, 1.8)),
    "returnsun": ("glimpse", (0.6, 0.35), (0.6, 0.45), (1.3, 1.15)),
    "hut": ("marooned", (0.5, 0.5), (0.5, 0.4), (1.0, 1.15)),
    "rescuesighted": ("yelcho_relief", (0.6, 0.45), (0.6, 0.4), (1.25, 1.45)),
    "yelcho": ("yelcho_relief", (0.6, 0.45), (0.6, 0.45), (1.3, 1.6)),
}

def credit_for(k):
    import json
    c = json.load(open(os.path.join(HERE, "credits.json"))).get(k, {})
    if c.get("source") == "NASA": return "NASA (modern photograph)"
    a = c.get("author", "")
    if "Hurley" in a: return "Frank Hurley, 1914–16 · public domain"
    if "Shackleton" in a: return "From Shackleton's 'South' (1919) · public domain"
    return "Imperial Trans-Antarctic Expedition, 1914–16 · public domain"


def ice(t0, **kw):
    return clip(NADIR, t0, credit=ICE_CREDIT, **kw)

def ross(t0, **kw):
    return clip(ROSS, t0, credit=ICE_CREDIT, **kw)

def M(show, animate, marks=(), title=""):
    return anim(drift_map(show, animate, marks, title))

beats = [
    # ------------------------------------------------------------ cold open
    Beat("On the twenty-seventh of October, 1915, a wooden ship lay trapped in the frozen Weddell Sea, off the coast of Antarctica.",
         [P("trapped", z=(1.25, 1.05))], lead=1.2, mood="dread", tag="27 OCTOBER 1915"),
    Beat("For days, the ice had been squeezing her. Her hull had bent and splintered, and seawater was pouring in. The men aboard said the breaking timbers sounded like heavy fireworks and the blasting of guns.",
         [split(P("pressureship", "pressure", z=(1.0, 1.2)), anim(ship_in_ice("crush"))), P("heeledover", "finalsink", z=(1.0, 1.15))], sfx=[(5.5, "rumble", 0.6)]),
    Beat("In temperatures below minus twenty-six degrees, the expedition's leader gave the order to abandon ship.",
         [P("wreckage", "finalsink", z=(1.0, 1.15), p0=(0.5, 0.5), p1=(0.6, 0.45))], pause=1.0),
    Beat("Twenty-eight men now stood on floating ice, more than five hundred kilometres from the nearest stored food. Their radio could neither send nor receive. They had had no contact with the outside world since 1914.",
         [ice(226, z=(1.0, 1.08)), stat_card("28", "men on the ice", "No radio contact · no ship · winter coming")]),
    Beat("This is the true story of how every one of them came home.", [P("eiparty", "boatsbeach", "marooned", z=(1.0, 1.1))], pause=1.0),
    Beat("", [title_card("ENDURANCE", "SHACKLETON'S ESCAPE FROM THE ICE")], hold=6.0, mood="tense"),

    # ------------------------------------------------------------ 1
    Beat("", [chapter_card(1, "The Last Great Journey")], hold=4.2, mood="calm"),
    Beat("By 1912, the South Pole had been reached. But one prize was left. In the words of the explorer Ernest Shackleton, crossing Antarctica on foot was now the one great main object of Antarctic journeyings.",
         [P("shackleton", "hurleyshack", z=(1.0, 1.1)), P("bows", z=(1.0, 1.1))]),
    Beat("Shackleton had been to the Antarctic twice before. His plan this time was bold. One ship, the Endurance, would carry him deep into the Weddell Sea. Six men, sixty-nine dogs and two motor sledges would land there and march right across the continent, by way of the Pole, to the Ross Sea on the other side.",
         [M((), "voyage", ("South Georgia", "Vahsel Bay"), "The plan"), P("exdogs", "pups", z=(1.0, 1.12))]),
    Beat("A second team, on a second ship, the Aurora, would land on that far side and lay food depots for the last part of the march. The crossing alone would be almost three thousand kilometres.",
         [stat_card("", "kilometres across Antarctica", "The planned crossing, sea to sea", count=(0, 2900, "{:,.0f}"))]),
    Beat("The Endurance had been built in Norway in 1912, as the Polaris. Shackleton bought her and renamed her after his family motto. By endurance we conquer.",
         [P("sail", z=(1.0, 1.1), p0=(0.5, 0.4)), P("glimpse", "inantarctica", z=(1.0, 1.12))], lower=("Endurance", "Built 1912, Sandefjord, Norway")),
    Beat("There is a famous story that he recruited his crew with a newspaper advertisement. Men wanted for hazardous journey. Safe return doubtful. Nobody has ever found that advertisement, and historians generally believe it never existed. But more than five thousand people did apply.",
         [P("deckwork", "bows", z=(1.1, 1.0)), P("lab", "hurley", "glimpse", z=(1.0, 1.1))]),
    Beat("Twenty-eight men sailed south. Frank Wild was second in command. A New Zealander, Frank Worsley, was the captain. Tom Crean, who already held a medal for saving a life in the Antarctic, was second officer. And the photographer was Frank Hurley. Most of the old photographs in this film are his.",
         [P("worsley", "worsleysun", z=(1.0, 1.1)), P("hurley", "bows", z=(1.0, 1.12))], lower=("Frank Hurley", "Expedition photographer")),
    Beat("There was also one man who wasn't supposed to be there at all. Perce Blackborow had been turned down, so he stowed away.",
         [P("stancomb", "boatsbeach", z=(1.0, 1.1))]),
    Beat("On the fifth of December, 1914, after a month at the whaling station of Grytviken on South Georgia, the Endurance sailed for the Antarctic. For most of them, it would be almost two years before they saw the outside world again.",
         [P("sl4-142-4577", z=(1.0, 1.15)), M((), "voyage", ("South Georgia",), "5 December 1914")], lower=("Grytviken, South Georgia", "5 December 1914")),

    # ------------------------------------------------------------ 2
    Beat("", [chapter_card(2, "Into the Pack")], hold=4.2, mood="tense"),
    Beat("Just two days out, they met pack ice, far further north than expected. Shackleton wrote that he had hoped the pack would be loose. Instead it was, in his words, fairly dense pack of a very obstinate character.",
         [ross(70, z=(1.0, 1.06)), split(P("icefield2", "lead", z=(1.0, 1.15)), anim(ship_in_ice("sail")))]),
    Beat("For six weeks, the ship pushed south, finding leads of open water and forcing her way through. By mid-January 1915, she was close to the coast.",
         [anim(ship_in_ice("sail", "Pushing south through the pack", "January 1915")), P("inantarctica", "glimpse", z=(1.0, 1.15))]),
    Beat("On the fifteenth, they passed a bay that looked like a good place to land. Shackleton thought it was too far north. He would later regret that decision.",
         [P("GSFC_20171208_Archive_e000751", z=(1.0, 1.12))]),
    Beat("A few days later, the ice closed around the ship. Vahsel Bay, where Shackleton had planned to land, was in sight. He never got there.",
         [M(("voyage",), None, ("Vahsel Bay",), "Stopped: 76°34′ S"), P("ED04-0056-110", z=(1.0, 1.1))]),
    Beat("On the fourteenth of February, the crew climbed down onto the ice with chisels, saws and picks, and tried to cut a channel for the ship. It was hopeless.",
         [P("cutway", z=(1.0, 1.15)), split(P("cutway", z=(1.2, 1.3), p0=(0.4, 0.6)), anim(ship_in_ice("beset", "Frozen in", "February 1915")))]),
    Beat("A week later, Endurance reached her farthest point south. Then, slowly, still locked inside the ice, she began to drift north. Shackleton ordered the ship's normal routine abandoned. They would spend the winter in the ice.",
         [M(("voyage",), "drift", (), "The drift begins"), P("trapped", z=(1.0, 1.12))], tag="22 FEBRUARY 1915"),

    # ------------------------------------------------------------ 3
    Beat("", [chapter_card(3, "The Long Night")], hold=4.2, mood="dread"),
    Beat("The dogs were moved onto the ice, into kennels the men called dogloos. Inside the ship, the cabins were rebuilt as winter quarters. They rigged up a wireless, but they were simply too far away to hear anything, or to be heard.",
         [P("exdogs", "pups", z=(1.0, 1.12)), P("lab", "kitchen", z=(1.0, 1.1))]),
    Beat("In May, the sun set, and it would not rise again for months.",
         [anim(ship_in_ice("beset_winter")), P("longnight", z=(1.0, 1.1))], pause=0.9),
    Beat("Shackleton knew that boredom could break a crew as surely as the cold. So the dogs were exercised and even raced. The men went for walks by moonlight, and put on plays aboard the ship.",
         [P("exdogs", z=(1.15, 1.0)), P("pups", "kitchen", z=(1.0, 1.12))]),
    Beat("But all through the winter, the ice was moving. In April, Shackleton watched the pack piling and rafting around them. If the ship was caught in it, he wrote, she would be crushed like an eggshell.",
         [quote_card("14 APRIL 1915", "SHACKLETON", "She would be crushed like an eggshell.", WORDS), P("pressure", z=(1.0, 1.15))]),
    Beat("On the first of August, in a gale, it happened. The floe around the ship broke apart. Ice was forced underneath her keel, and she lurched over to one side.",
         [split(P("heeledover", "pressureship", z=(1.0, 1.15)), anim(ship_in_ice("crush"))), P("pressureship", "pressure", z=(1.1, 1.0))], tag="1 AUGUST 1915", sfx=[(2.0, "rumble", 0.5)]),
    Beat("", [quote_card("AUGUST 1915", "SHACKLETON", "Mighty blocks of ice … rose slowly till they jumped like cherry-stones gripped between thumb and finger.", WORDS)],
         hold=7.5, lead=0.4),
    Beat("That time, the danger passed. Spring came, and the sun returned. But on the thirtieth of September, the ship suffered what Shackleton called the worst squeeze we had experienced. Worsley said it was like being thrown to and fro like a shuttlecock a dozen times.",
         [P("returnsun", z=(1.0, 1.1)), P("pressure", z=(1.15, 1.3), p0=(0.5, 0.4))], mood="tense"),

    # ------------------------------------------------------------ 4
    Beat("", [chapter_card(4, "Abandon Ship")], hold=4.2, mood="dread"),
    Beat("On the twenty-fourth of October, the ice drove a huge floe against the ship's side. The pressure built until her hull began to bend. Water from under the ice poured in.",
         [anim(ship_in_ice("crush"), w=1.3), P("heeledover", "pressureship", z=(1.0, 1.15))], tag="24 OCTOBER 1915", sfx=[(3.0, "boom", 0.5)]),
    Beat("For three days the men pumped and tried to shore up the hull, while supplies and three lifeboats were carried out onto the ice.",
         [P("wreckage", "s_oceancamp", z=(1.0, 1.12)), P("stancomb", "relaying", z=(1.0, 1.1))]),
    Beat("Then, on the twenty-seventh, Shackleton gave the order. They were at sixty-nine degrees south, with no ship, on the frozen surface of the sea.",
         [P("finalsink", z=(1.0, 1.2), p0=(0.5, 0.45)), M(("voyage",), "drift", (), "Abandoned: 69°05′ S, 51°30′ W")], pause=0.8),
    Beat("The wreck stayed afloat for a few more weeks, and the men went back to salvage what they could. Hurley even recovered his photographic plates. He had about five hundred and fifty of them. He could only carry a hundred and twenty. He chose the best, and smashed the rest.",
         [P("wreckage", z=(1.1, 1.25), p0=(0.45, 0.5)), stat_card("120", "plates kept", "of about 550 · the rest were smashed")]),
    Beat("On the twenty-first of November, 1915, the Endurance finally slipped beneath the ice.",
         [P("sink", z=(1.2, 1.35), p0=(0.5, 0.42))], pause=1.2, tag="21 NOVEMBER 1915"),
    Beat("", [ice(232, z=(1.0, 1.1), gain=0.0)], hold=4.0),
    Beat("Where she came to rest stayed a mystery for almost a hundred and seven years. In March 2022, searchers finally found her, three thousand and eight metres down, remarkably well preserved.",
         [stat_card("3,008 m", "below the Weddell Sea", "Wreck found 5 March 2022")]),

    # ------------------------------------------------------------ 5
    Beat("", [chapter_card(5, "Patience Camp")], hold=4.2, mood="tense"),
    Beat("Shackleton's first plan was to walk. Over five hundred kilometres to the west lay Paulet Island, where he knew a hut was stocked with food. He knew, because he had ordered it put there himself, twelve years before, for another stranded expedition.",
         [M(("voyage", "drift"), None, ("Paulet Island",), "The way out?"), P("ED04-0056-137", z=(1.0, 1.1))]),
    Beat("Worsley thought marching was too risky. Shackleton overruled him. Before they set out, the weakest animals, including the carpenter's cat, Mrs Chippy, had to be put down. They could not survive what was coming.",
         [P("hurleyshack", "s_oceancamp", z=(1.0, 1.1))]),
    Beat("Hauling two lifeboats on sledges, they set off. Hurley described the surface as a labyrinth of hummocks and ridges. In three days, they covered barely three kilometres. Shackleton gave up, and they made camp where they stood. They called it Ocean Camp.",
         [P("relaying", "stancomb", z=(1.0, 1.12)), P("s_oceancamp", "kitchen", z=(1.0, 1.12))]),
    Beat("Just before Christmas, they tried again. Now the snow was soft, and the men sank to their knees with every step. The carpenter, Harry McNish, refused to keep working. He argued that with the ship gone, he was no longer under orders. Shackleton talked him round, but nobody forgot it.",
         [P("relaying", z=(1.15, 1.0)), P("pressure", z=(1.0, 1.1))]),
    Beat("After seven days, they had made twelve kilometres. It would take us over three hundred days to reach the land, Shackleton wrote. They pitched their tents again. This time they called it Patience Camp. It would be home for more than three months.",
         [quote_card("DECEMBER 1915", "SHACKLETON", "It would take us over three hundred days to reach the land.", WORDS), P("kitchen", "stove", z=(1.0, 1.12))]),
    Beat("Food ran short. Seal meat became the main meal. The ice kept drifting north, and by the middle of March, they were level with Paulet Island, but a hundred and eleven kilometres to the east. It might have been six hundred, Shackleton wrote, for all the chance we had of reaching it.",
         [P("stove", "kitchen", z=(1.0, 1.1)), M(("voyage", "drift"), "camps", ("Paulet Island", "Elephant Island"), "Drifting north")]),
    Beat("They named their three lifeboats after the expedition's sponsors. The James Caird. The Dudley Docker. And the Stancomb Wills.",
         [P("stancomb", z=(1.0, 1.15)), list_card("The lifeboats", ["James Caird", "Dudley Docker", "Stancomb Wills"])]),
    Beat("On the evening of the eighth of April, 1916, the floe they were living on suddenly split in two. The camp was left on a small triangle of ice. It was time to go.",
         [anim(floe_split()), ice(241, z=(1.0, 1.08))], mood="dread", tag="8 APRIL 1916"),

    # ------------------------------------------------------------ 6
    Beat("", [chapter_card(6, "The Boats")], hold=4.2, mood="tense"),
    Beat("At one o'clock the next afternoon, the first boat was launched. Within an hour, all three were away. Shackleton commanded the James Caird. Worsley took the Dudley Docker. Tom Crean, in practice, ran the Stancomb Wills.",
         [P("launchcaird", "stancomb", z=(1.0, 1.12)), ross(95, z=(1.0, 1.06))]),
    Beat("They were still surrounded by ice. They rowed through leads of open water when they could. When they couldn't, they tied the boats to floes, or dragged them up and camped on the ice.",
         [ross(100, z=(1.0, 1.08)), M(("voyage", "drift", "camps"), "boats", ("Elephant Island",), "Into the boats")]),
    Beat("The temperature fell as low as minus twenty-nine degrees. They had little food, and the sea soaked them again and again. It was wearing the men down, in body and mind. Shackleton chose the nearest land of all. Elephant Island.",
         [P("marooned", "firstlanding", z=(1.0, 1.12), p0=(0.5, 0.4)), stat_card("−29 °C", "in open boats", "Little food, soaked by icy seawater")], mood="dread"),
    Beat("On the fourteenth of April, they reached it, but the coast was nothing but cliffs and glaciers. The next day, the James Caird found a narrow shingle beach, and the three boats came together again.",
         [P("firstlanding", "boatsbeach", z=(1.0, 1.12)), P("boatsbeach", z=(1.0, 1.12))], lower=("Elephant Island", "15 April 1916"), mood="hope"),
    Beat("It was the first time any of them had stood on solid land since they left South Georgia, more than sixteen months before.",
         [P("firstdrink", "boatsbeach", z=(1.1, 1.0))], pause=1.0),
    Beat("But the beach flooded at high tide, so they moved along the coast, to a spit of land they named Cape Wild. Elephant Island was remote, and uninhabited. Ships almost never came there. If they waited to be found, they would never be found.",
         [P("marooned", z=(1.0, 1.12)), P("eisland", "marooned", z=(1.0, 1.1))], mood="tense"),

    # ------------------------------------------------------------ 7
    Beat("", [chapter_card(7, "Thirteen Hundred Kilometres")], hold=4.2, mood="tense"),
    Beat("There was only one way out. Someone would have to sail one of the lifeboats across the Southern Ocean, to the whaling stations of South Georgia. About thirteen hundred kilometres. The Falkland Islands were closer, but the winds blew the wrong way.",
         [M(("voyage", "drift", "camps", "boats"), "caird", ("Elephant Island", "South Georgia", "Falkland Islands"), "The only way out")]),
    Beat("Shackleton picked his crew. Worsley, to navigate. Tom Crean. The carpenter McNish, despite the trouble at Patience Camp. And two sailors, John Vincent and Timothy McCarthy.",
         [P("launchcaird", "stancomb", z=(1.0, 1.1)), P("crean", "worsleysun", z=(1.0, 1.1))]),
    Beat("With improvised tools, McNish raised the boat's sides, strengthened her keel, and built a makeshift deck of wood and canvas, sealed with oil paint and seal blood. She was six point nine metres long.",
         [split(P("launchcaird", "stancomb", z=(1.1, 1.25)), anim(caird_voyage(show_days=False))), stat_card("6.9 m", "the James Caird")]),
    Beat("Frank Wild would stay behind in charge of the other twenty-one men. If Shackleton did not come back, Wild was to try for Deception Island the following spring. The boat carried food for only four weeks. If they hadn't found land by then, they never would.",
         [P("eiparty", "marooned", z=(1.0, 1.12))]),
    Beat("On the twenty-fourth of April, 1916, the James Caird sailed.",
         [P("launchcaird", "marooned", z=(1.15, 1.3))], tag="24 APRIL 1916", pause=1.0),
    Beat("Everything depended on Worsley. To find a small island in a vast ocean, he needed sightings of the sun with his sextant. But the sky was almost always overcast. When he did get a chance, the others had to hold him steady as he took the reading in the pitching boat.",
         [P("worsleysun", z=(1.0, 1.12)), anim(caird_voyage())]),
    Beat("Spray froze onto the boat, until she rode low and heavy under a coat of ice. On the fifth of May, a gale nearly destroyed her. Shackleton said the waves were the largest he had seen in twenty-six years at sea.",
         [split(P("worsleysun", z=(1.2, 1.35), p0=(0.5, 0.35)), anim(caird_voyage())), stat_card("26 years", "at sea", "and Shackleton had never seen waves so big")], mood="dread", sfx=[(2.5, "whoosh", 0.4)]),
    Beat("On the eighth of May, they saw South Georgia. It took two more days of fighting hurricane winds and heavy seas before they could get ashore at King Haakon Bay.",
         [P("iss071e581850", z=(1.0, 1.15)), P("sgpano", "cliffs", z=(1.0, 1.12))], tag="10 MAY 1916", mood="hope"),
    Beat("Sixteen days in an open boat. Worsley had found the island.",
         [stat_card("16", "days in an open boat", "Elephant Island to South Georgia")], pause=1.0),

    # ------------------------------------------------------------ 8
    Beat("", [chapter_card(8, "Four, Not Three")], hold=4.2, mood="tense"),
    Beat("But they had landed on the wrong side of the island. The whaling stations were all on the north coast. The boat was too battered, and Vincent and McNish too weak, to sail around. The only way was straight over the mountains, through the island's unexplored interior.",
         [P("iss071e581850", z=(1.15, 1.3), p0=(0.45, 0.5)), P("cliffs", "sgpano", z=(1.0, 1.12))]),
    Beat("At three in the morning on the nineteenth of May, Shackleton, Worsley and Crean set out. They had no map. Their goal was Stromness, about forty kilometres away. There was a nearer station, but they believed it was empty in winter. They didn't know it now stayed open all year.",
         [anim(crossing_profile()), P("sgpano", z=(1.1, 1.0))], tag="19 MAY 1916"),
    Beat("They climbed, took wrong turns, and had to double back. At the end of the first day, with night falling and no way down, they risked everything on a makeshift rope sledge, and slid down the side of a mountain. Then they walked on, by moonlight.",
         [P("cliffs", z=(1.0, 1.15)), split(P("cliffs", z=(1.2, 1.35)), anim(crossing_profile()))]),
    Beat("At seven the next morning, they heard a steam whistle from Stromness. It was, Shackleton wrote, the first sound created by an outside human agency that had come to our ears since we left Stromness Bay in December 1914.",
         [quote_card("20 MAY 1916", "SHACKLETON", "The first sound created by an outside human agency that had come to our ears since we left Stromness Bay in December 1914.", WORDS)], mood="hope"),
    Beat("They climbed down through a freezing waterfall, and walked into the whaling station. The whalers were stunned. Nobody had ever come into that harbour from the mountains. Children and grown men were frightened by how the three of them looked. The manager, Thoralf Sørlle, gave them a wash, food and clean clothes.",
         [P("iss071e581850", z=(1.25, 1.1)), P("hurleyshack", "worsleysun", z=(1.0, 1.1))]),
    Beat("Later, Shackleton wrote something strange about that thirty-six hour march. It seemed to me often, he said, that we were four, not three. Worsley and Crean said they had felt it too. The poet T. S. Eliot later wrote the idea into The Waste Land.",
         [quote_card("SOUTH, 1919", "SHACKLETON", "It seemed to me often that we were four, not three.", WORDS), stat_card("36 hours", "across South Georgia", "No map · walking on by moonlight")]),
    Beat("By the next evening, a whaler had picked up the three men left at King Haakon Bay. All six of the James Caird's crew were safe. But twenty-two more were still waiting on Elephant Island.",
         [P("sl4-142-4577", z=(1.1, 1.25))], pause=1.0),

    # ------------------------------------------------------------ 9
    Beat("", [chapter_card(9, "Four Attempts")], hold=4.2, mood="tense"),
    Beat("Three days after reaching Stromness, Shackleton was already at sea again, in a whaler called the Southern Sky. About a hundred and ten kilometres from Elephant Island, a wall of pack ice stopped them. The ship wasn't built for ice. They had to turn back.",
         [ice(236, z=(1.0, 1.1)), M(("voyage", "drift", "camps", "boats", "caird"), None, ("Elephant Island", "Falkland Islands"), "Rescue attempt 1")]),
    Beat("From the Falkland Islands, he asked London for a ship. Nothing could be sent before October. That was far too late. Uruguay lent him a trawler. The pack ice turned it back too. From Punta Arenas in Chile, a schooner called the Emma tried a third time. The ice beat them again.",
         [list_card("Rescue attempts", ["1 · Southern Sky, May", "2 · Instituto de Pesca No. 1, June", "3 · Emma, July", "4 · ?"]), P("iss008e12107", z=(1.0, 1.12))]),
    Beat("On Elephant Island, the men had built a shelter by turning their two remaining boats upside down on low stone walls, with canvas around the sides. There was about a metre and a half of headroom. Twenty-two men lived under it.",
         [split(P("hut", z=(1.0, 1.15)), anim(hut_cutaway())), P("hut", z=(1.1, 1.0))]),
    Beat("Wild kept them busy. Someone was always on lookout for a ship. There were cooking rotas, hunting trips for seals and penguins, and concerts on Saturday nights.",
         [P("marooned", z=(1.0, 1.12)), P("rescuesighted", "marooned", z=(1.0, 1.1))]),
    Beat("In June, the toes of Perce Blackborow, the stowaway, had to be amputated because of frostbite. The two surgeons operated by candlelight inside the hut, using the last of their chloroform. It took fifty-five minutes, and it was a complete success.",
         [P("hut", z=(1.2, 1.35), p0=(0.5, 0.45))]),
    Beat("By late August, food was running out, and no penguins were coming ashore. Wild began planning to take the last boat to Deception Island in October, hoping to meet a whaling ship.",
         [P("eisland", "marooned", z=(1.0, 1.12))], mood="dread"),
    Beat("Shackleton, meanwhile, had begged the Chilean Navy for help. They lent him a small steam tug, the Yelcho, under Captain Luis Pardo. On the twenty-fifth of August, she sailed. This time, the sea was open.",
         [P("yelcho", z=(1.0, 1.12))], lower=("Yelcho", "Chilean Navy · Captain Luis Pardo"), mood="hope"),
    Beat("On the thirtieth of August, 1916, at eleven forty in the morning, the fog lifted off Elephant Island, and the camp on the beach came into view.",
         [P("rescuesighted", z=(1.0, 1.15))], tag="30 AUGUST 1916 · 11:40 A.M.", pause=0.8),
    Beat("Within an hour, all twenty-two were aboard. They had waited a hundred and twenty-eight days.",
         [P("yelcho_relief", "rescuesighted", z=(1.0, 1.12)), stat_card("22 of 22", "rescued from Elephant Island", "128 days after the James Caird sailed")], pause=1.2),

    # ------------------------------------------------------------ 10
    Beat("", [chapter_card(10, "By Endurance We Conquer")], hold=4.2, mood="calm"),
    Beat("Every one of the twenty-eight men of the Endurance survived. The other half of the expedition was not so lucky. On the far side of Antarctica, the Aurora's shore party was stranded when their ship was blown out to sea. They still laid every food depot, for a crossing that would never come. Three of them died before they were rescued, in January 1917.",
         [P("PIA02639", z=(1.0, 1.1)), M(("voyage", "drift", "camps", "boats", "caird"), None, (), "Every one of the 28 came home")]),
    Beat("The rescued men came home to a world at war. Most of them went straight into military service. Timothy McCarthy, who sailed in the James Caird, and Alfred Cheetham were both killed before the war ended.",
         [P("eiparty", "boatsbeach", z=(1.0, 1.12))]),
    Beat("Harry McNish, the carpenter who rebuilt the James Caird, was one of four men denied the Polar Medal on Shackleton's recommendation, because of his rebellion on the ice.",
         [P("launchcaird", "stancomb", z=(1.0, 1.1))]),
    Beat("Shackleton went south one last time, in 1921, on a ship called the Quest. On the fifth of January, 1922, while she was anchored at South Georgia, he died of a heart attack. At his wife's request, he was buried there, in the cemetery at Grytviken.",
         [P("sl4-142-4577", z=(1.0, 1.12)), P("iss071e581850", z=(1.0, 1.1))]),
    Beat("It was more than forty years before anyone crossed Antarctica. The expedition that finally did it, between 1955 and 1958, set out from Vahsel Bay. The same bay the Endurance had been in sight of when the ice closed around her.",
         [M(("voyage",), None, ("Vahsel Bay",), "Vahsel Bay"), P("ED04-0056-114", z=(1.0, 1.1))]),
    Beat("Shackleton's expedition failed at everything it set out to do. It never landed. It never crossed. It lost its ship. And yet it is remembered as one of the greatest feats of endurance in the history of exploration.",
         [P("finalsink", z=(1.0, 1.12)), P("cutway", z=(1.0, 1.1))]),
    Beat("Not because of where they went, but because of who came back. All twenty-eight of them. By endurance, we conquer.",
         [P("eiparty", "boatsbeach", z=(1.0, 1.25))], pause=2.0),
    Beat("", [title_card("ENDURANCE", "1914 – 1917  ·  PHOTOGRAPHS: FRANK HURLEY")], hold=6.0),
]

if __name__ == "__main__" and "--meta" not in sys.argv:
    out = os.path.join(REPO, "videos", "doc02_endurance.mp4")
    film = Film(beats, A, out)
    print(f"duration {film.total/60:.2f} min, {len(film.shots)} shots, {sum(len(b.text.split()) for b in beats)} words")
    work = "/tmp/claude-0/s/751400955196/scratchpad/doc02/build"
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        film.render(work, stills=ts); print("stills in", work)
    elif "--plan" in sys.argv:
        for s0, s1, sh, b in film.shots:
            print(f"{s0:7.1f} {s1 - s0:5.1f} {sh.kind:5s} {sh.kw.get('key') or os.path.basename(sh.kw.get('path', '') or '')[:20]} | {b.text[:50]}")
    else:
        only = None
        if "--preview" in sys.argv:
            a = float(sys.argv[sys.argv.index("--preview") + 1]); only = (int(a*24), int((a + 40)*24))
            film.out = os.path.join(work, "preview.mp4")
        print(film.render(work, only=only, target_mb=12 if only else 92))

# ---------------------------------------------------------------- upload text (python3 script.py --meta)
TITLE = "Endurance: The Ship the Ice Swallowed, and the 28 Men Who Escaped"
HOOK = ("October 1915. Shackleton's ship Endurance is crushed by the ice of the Weddell Sea, leaving 28 men stranded on the frozen ocean "
        "with no radio and no way home. This is the true story of how all of them survived: months on drifting ice, an open-boat voyage "
        "across the Southern Ocean, a crossing of South Georgia's mountains with no map, and four attempts to reach the men left behind.")
TAGS = ["shackleton", "endurance", "survival story", "antarctica", "history documentary", "frank hurley", "elephant island",
        "james caird", "polar exploration", "true story"]
CHAPTERS = {1: "The Last Great Journey", 2: "Into the Pack", 3: "The Long Night", 4: "Abandon Ship", 5: "Patience Camp",
            6: "The Boats", 7: "Thirteen Hundred Kilometres", 8: "Four, Not Three", 9: "Four Attempts", 10: "By Endurance We Conquer"}
_i = 0
for _b in beats:                      # tag each chapter-card beat with its chapter name (for YouTube chapters)
    if not _b.text and _b.hold == 4.2 and _i < len(CHAPTERS):
        _i += 1; _b.chapter = CHAPTERS[_i]

def meta(film):
    import json
    def ts(s): s = int(s); return f"{s//60}:{s % 60:02d}"
    chapters = [("0:00", "Cold open")]
    for b in film.beats:
        if getattr(b, "chapter", None): chapters.append((ts(b.start), b.chapter))
    credits = json.load(open(os.path.join(HERE, "credits.json")))
    used = sorted({sh.kw["key"] for b in film.beats for s in b.shots for sh in ([s.kw["a"], s.kw["b"]] if s.kind == "split" else [s]) if sh.kind == "photo"})
    hurley = [credits[k]["title"].replace("File:", "") for k in used if credits.get(k, {}).get("source") == "Wikimedia Commons"]
    nasa = [k for k in used if credits.get(k, {}).get("source") == "NASA"]
    lines = [HOOK, "", "Chapters:"] + [f"{t} {name}" for t, name in chapters] + [
        "",
        "Photographs: Frank Hurley and members of the Imperial Trans-Antarctic Expedition, 1914–1917 (public domain), "
        "via Wikimedia Commons, including plates from Shackleton's book 'South' (1919).",
        "Modern photographs and aerial film of Antarctica and South Georgia: NASA (public domain), including NASA Operation IceBridge footage. "
        "They show the same seas and places today, not the expedition. This channel is not affiliated with or endorsed by NASA.",
        "The animated scenes and maps (labelled \"Animated reconstruction\" on screen) are our own illustrations based on the written record; "
        "routes are approximate, and they are not footage.",
        "Narration uses a synthetic voice. Quotations are from Shackleton's, Worsley's and Hurley's own accounts, as given in the sources below.",
        "Sources: Wikipedia, 'Imperial Trans-Antarctic Expedition', 'Endurance (1912 ship)', 'Ernest Shackleton', 'Frank Worsley', 'Elephant Island'.",
        "",
        "Commons files used: " + "; ".join(hurley) + ".",
        "NASA images used: " + ", ".join(nasa) + ".",
        "",
        "#shackleton #endurance #survival",
    ]
    d = "\n".join(lines)
    if len(d) >= 4900:    # keep under YouTube's 5,000-character limit: shorten the file list
        lines[lines.index(next(l for l in lines if l.startswith("Commons files used")))] = f"Commons files used: {len(hurley)} public-domain expedition photographs (listed in credits.json in the channel's repository)."
        d = "\n".join(lines)
    assert len(d) < 5000, len(d)
    return {"title": TITLE, "description": d, "tags": TAGS, "duration_s": round(film.total, 1), "chapters": chapters}

if __name__ == "__main__" and "--meta" in sys.argv:
    import json
    m = meta(Film(beats, A, "/dev/null"))
    json.dump(m, open(os.path.join(HERE, "meta.json"), "w"), indent=1, ensure_ascii=False)
    print(m["title"]); print(m["description"]); print(m["duration_s"])

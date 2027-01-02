"""Documentary #5: Mir, 1997 (survival story). Kept under 14:30 while the channel is unverified.

Facts checked against Wikipedia's 'Mir', 'Mir EO-23', 'Mir EO-24', 'Progress M-34', 'Spektr', 'Shuttle-Mir program',
'Michael Foale' and 'Jerry M. Linenger' articles (fetched 2 Jan 2027) and NASA's own captions for the photos used
(NASA Image and Video Library). Where the sources disagree (the date of the fire, how long it burned, why the
cargo ship hit), the script says so.
Media: NASA (public domain). Wikimedia Commons was rate-limited on 2 Jan 2027, so no Commons files are used.
Animations: our own (engine/docu_mir.py).
Render:  python3 docs/05_mir/script.py [--stills 12,80,...] [--plan] [--meta]
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "engine"))
from docu import Beat, Film, photo, clip, chapter_card, title_card, stat_card, list_card, anim, split  # noqa: E402
from docu_mir import mir, fire, leak, power, thumb, toru, hatch_repair  # noqa: E402

A = os.path.join(HERE, "assets")
CRED = json.load(open(os.path.join(HERE, "credits.json")))
FOALE_FILM = os.path.join(A, "ksc_062408_itow_foale3.mp4")

def P(key, z=(1.0, 1.12), p0=(0.5, 0.5), p1=None, fit=None):
    return photo(key, z=z, p0=p0, p1=p1, fit=fit, credit=f"{CRED[key]['author']} · public domain")

def FILM(t0, gain=0.0, z=(1.0, 1.06)):
    return clip(FOALE_FILM, t0, gain=gain, z=z, credit="NASA/KSC film, 2008 · public domain", crop=(0.141, 0.017, 0.725, 0.978))

YEAR = ("12 Jan · Linenger arrives on Atlantis", "Late Feb · fire in Kvant-1", "29 Apr · spacewalk in a Russian suit",
        "15–24 May · Foale replaces Linenger", "25 Jun · the collision", "Aug–Oct · repairs inside Spektr", "6 Oct · Foale lands in Florida")

beats = [
    # ------------------------------------------------------------ cold open
    Beat("On the twenty-fifth of June, 1997, three men were living on the Russian space station Mir: two cosmonauts, Vasily Tsibliyev and Aleksandr Lazutkin, and a British-born NASA astronaut, Michael Foale.",
         [P("sts084-380-019", z=(1.0, 1.1)), P("sts086-710-007", z=(1.0, 1.15))], lead=1.2, mood="dread", tag="25 JUNE 1997"),
    Beat("That morning, Tsibliyev was steering an uncrewed cargo ship, Progress M thirty-four, back towards the station by remote control. It was a test.",
         [anim(mir("approach"))]),
    Beat("At eighteen minutes past nine, Universal Time, the cargo ship hit the station.",
         [anim(mir("impact"))], pause=0.9),
    Beat("It struck a solar array and punched a hole in the hull of a module called Spektr. Accounts of the programme call it the first depressurization in orbit in the history of spaceflight.",
         [split(P("sts086-720-007", z=(1.05, 1.2)), anim(leak("leak")))]),
    Beat("The leak was slow. But the only way to seal it off was through a hatch, and that hatch was full of cables.",
         [anim(leak("leak")), P("s89e5190", z=(1.0, 1.12))]),
    Beat("And this was not the first emergency of the year. Four months earlier, the same station had been on fire.",
         [anim(fire())], pause=0.9),
    Beat("This is the story of the year Mir nearly died, and of the people who kept it alive.",
         [P("sts084-708-055", z=(1.0, 1.15))], pause=1.0),
    Beat("", [title_card("MIR 1997", "FIRE, COLLISION AND SURVIVAL IN ORBIT")], hold=6.0, mood="tense"),

    # ------------------------------------------------------------ 1
    Beat("", [chapter_card(1, "The Station")], hold=4.2, mood="calm"),
    Beat("Mir was built between nineteen eighty-six and nineteen ninety-six. It was the world's first modular space station: a core module, with one large module after another docked around it.",
         [anim(mir("overview")), P("sts079-s-125", z=(1.0, 1.12))], lower=("Mir", "Built 1986–1996 · low Earth orbit")),
    Beat("One of the last to arrive was Spektr. It carried American experiments, it was where the visiting Americans slept, and its four solar arrays made about half of the station's electricity.",
         [anim(mir("spektr")), P("sts071-701-025", z=(1.0, 1.12))]),
    Beat("Spektr had begun life as a top-secret Soviet military project, code-named Oktant. When the money ran out, it sat unfinished on the ground, until NASA agreed in the mid-nineties to pay for it to be completed, in exchange for carrying American experiments.",
         [P("NM18-307-019", z=(1.05, 1.18), p0=(0.4, 0.5)), P("sts081-736-034", z=(1.1, 1.25))]),
    Beat("After the Cold War, the United States and Russia began flying together. Between nineteen ninety-five and nineteen ninety-eight, seven American astronauts took turns living on Mir for months at a time, carried up and brought home by the Space Shuttle.",
         [P("sts076-713-092", z=(1.0, 1.15)), P("s81e5501", z=(1.0, 1.1))]),
    Beat("But Mir was getting old, and Russia was short of money. Some cargo ships arrived with parts of their loads missing. The main oxygen generator, called Elektron, kept breaking down, so the crews relied more and more on a backup: canisters that released oxygen through a chemical reaction, called Vika.",
         [P("sts084-305-018", z=(1.0, 1.1)), P("NM18-307-019", z=(1.0, 1.12))]),

    # ------------------------------------------------------------ 2
    Beat("", [chapter_card(2, "The Handover")], hold=4.2, mood="calm"),
    Beat("On the twelfth of January, 1997, the shuttle Atlantis lifted off in the dark from Florida. On board was Jerry Linenger, a Navy doctor, on his way to replace John Blaha, who had spent four months on Mir.",
         [P("KSC-97pc145", z=(1.0, 1.1), fit=True), P("s81e5006", z=(1.0, 1.12))], lower=("Kennedy Space Center", "12 January 1997 · 4:27 a.m.")),
    Beat("He had spent two years training in Star City, near Moscow, learning every system on Mir, all in Russian. On the station he would be the chief scientist for more than a hundred American experiments.",
         [P("sts081-372-018", z=(1.0, 1.12))]),
    Beat("The visitors brought supplies, experiments and small gifts. Among them were flashlights. They would be needed.",
         [P("sts081-350-013", z=(1.0, 1.12))]),
    Beat("In February, a Soyuz brought up the new Russian crew, Tsibliyev and Lazutkin, with a German researcher, Reinhold Ewald. For a while, as one crew handed over to the next, the station held both crews.",
         [P("s97-01442", fit=True, z=(1.0, 1.06)), P("sts081-369-003", z=(1.0, 1.1))]),

    # ------------------------------------------------------------ 3
    Beat("", [chapter_card(3, "Fire")], hold=4.2, mood="dread"),
    Beat("On the twenty-third of February, one of the Vika oxygen canisters in the Kvant-One module malfunctioned and caught fire. Some accounts give the date as the twenty-fourth.",
         [anim(fire())], tag="FEBRUARY 1997"),
    Beat("It spewed molten metal. The crew worried it could melt through the hull. Smoke filled the modules, and they pulled on breathing masks. Some of the masks did not work.",
         [split(P("sts081-372-035", z=(1.05, 1.18)), anim(fire()))]),
    Beat("Some of the fire extinguishers on the walls would not come loose. In the end, three extinguishers were used before the fire went out.",
         [anim(fire()), stat_card("3", "fire extinguishers used", "Mir EO-23 record")]),
    Beat("How long did it burn? Russian mission control said about ninety seconds. Linenger has always said it was closer to fourteen minutes.",
         [stat_card("90 s", "according to Russian mission control"), stat_card("14 min", "according to Jerry Linenger")]),
    Beat("Either way, thick smoke hung in the station for about forty-five minutes. It has been described as the most severe fire ever aboard an orbiting spacecraft.",
         [P("sts081-736-034", z=(1.0, 1.15))]),

    # ------------------------------------------------------------ 4
    Beat("", [chapter_card(4, "Everything Breaks")], hold=4.2, mood="tense"),
    Beat("The fire was only the beginning. Over the next months, the oxygen generator failed, the carbon dioxide scrubbing failed, coolant lines leaked, and an antenna stopped tracking.",
         [list_card("Failures, spring 1997", ("Oxygen generator", "Carbon dioxide removal", "Leaking coolant lines", "Antenna tracking", "Urine processing"))]),
    Beat("During a test of the manual docking system, another cargo ship, Progress M thirty-three, narrowly missed the station. And at one point, Mir lost all electrical power and began to tumble slowly through space.",
         [anim(toru()), anim(mir("dark"))]),
    Beat("Still, on the twenty-ninth of April, Linenger and Tsibliyev went outside for a five-hour spacewalk. Linenger became the first American to walk in space from a foreign space station, wearing a Russian Orlan suit.",
         [P("NM23-48-009", z=(1.0, 1.12)), P("NM23-48-003", z=(1.0, 1.12))], lower=("Spacewalk", "29 April 1997 · about five hours")),
    Beat("All three men also climbed into their Soyuz, undocked it, flew it by hand to another port and docked again. That made Linenger the first American to undock from a space station in two different spacecraft.",
         [anim(mir("soyuz"))]),
    Beat("In spite of everything, his crew completed every one of the planned American experiments.",
         [P("NM23-111-026", z=(1.0, 1.12))]),
    Beat("In May, Atlantis came back. For a few days, ten people were aboard the docked spacecraft at once, tying the record.",
         [P("KSC-97PC799", z=(1.0, 1.08), fit=True), P("sts084-704-015", z=(1.0, 1.1))], lower=("STS-84", "15–24 May 1997")),
    Beat("Linenger went home after a hundred and thirty-two days in space. Michael Foale stayed behind. He was an astrophysicist, born in England, who had been turned down twice before NASA finally selected him.",
         [P("KSC-97PC843", z=(1.0, 1.08)), P("s97-06565", fit=True, z=(1.0, 1.05))]),

    # ------------------------------------------------------------ 5
    Beat("", [chapter_card(5, "The Test")], hold=4.2, mood="tense"),
    Beat("Cargo ships normally docked with Mir automatically, using a system called Kurs. It was built in Kyiv, and after the Soviet Union broke up, its price rose sharply.",
         [anim(toru())]),
    Beat("So Russia tested the alternative: a manual remote control called TORU, flown by the commander from inside the station. If it worked, future cargo ships might not need Kurs at all.",
         [split(P("sts084-350-023", z=(1.05, 1.2)), anim(toru()))]),
    Beat("Progress M thirty-four had arrived in April, with food, water, oxygen, equipment for repairing the life support system, two new spacesuits, and three fire extinguishers.",
         [P("s81e5501", z=(1.05, 1.18)), list_card("Progress M-34 cargo, April 1997", ("Food, water and oxygen", "Oxygen candles", "Life-support repair equipment", "Two new spacesuits", "Three fire extinguishers"))]),
    Beat("On the twenty-fourth of June, Progress M thirty-four, loaded with waste, undocked from the station. The next day, Tsibliyev began to fly it back in by hand.",
         [anim(mir("approach")), P("sts084-305-031", z=(1.0, 1.1))], tag="24–25 JUNE 1997"),
    Beat("The sources give different reasons for what happened next. One blames malfunctioning equipment. Another blames a miscalculation of how heavy the ship was with its load of waste.",
         [anim(mir("approach"))]),

    # ------------------------------------------------------------ 6
    Beat("", [chapter_card(6, "Impact")], hold=4.2, mood="dread"),
    Beat("At nine eighteen, Universal Time, the cargo ship struck Spektr. It damaged one of the solar arrays, hit a radiator, and holed the module's outer shell.",
         [anim(mir("impact")), P("sts086-720-007", z=(1.0, 1.15))], tag="09:18 UTC"),
    Beat("Air began to leak out. The crew's lifeboat was the Soyuz capsule docked to the station. If the leak could not be stopped, they would have to abandon Mir in it.",
         [anim(mir("soyuz"))]),
    Beat("The hole was in Spektr. But cables for air and power ran through the open hatchway between Spektr and the rest of the station. The hatch could not close around them.",
         [anim(leak("leak"))]),
    Beat("So the crew cut them. They disconnected the cables, cleared the hatchway, and fitted a cover over the entrance to Spektr.",
         [anim(leak("cut"))]),
    Beat("It worked. The pressure in the rest of the station held. Inside Spektr, it fell to a vacuum, and with it went many of Foale's experiments and his personal belongings. Food, water and other vital supplies were stored elsewhere.",
         [anim(leak("sealed")), P("sts086-405-008", fit=True, z=(1.0, 1.06))]),

    # ------------------------------------------------------------ 7
    Beat("", [chapter_card(7, "In the Dark")], hold=4.2, mood="dread"),
    Beat("Cutting those cables also cut off Spektr's solar arrays, about half of Mir's power. The station powered down. Its link to Moscow went silent, and it began to drift and tumble.",
         [anim(power("lost")), anim(mir("dark"))]),
    Beat("To stop the spin, the ground needed to know exactly how the station was turning. Foale, the astrophysicist, held his thumb against a window as a fixed point, and timed how fast the stars moved past it.",
         [anim(thumb())]),
    Beat("From that, he worked out the station's roll, and told Russian mission control how to stop it. The docked Soyuz was used to steady the station.",
         [anim(thumb()), anim(mir("soyuz"))]),
    Beat("For days afterwards the crew worked by flashlight. With so little power, the cooling system barely worked, and the temperature inside climbed. Progress M thirty-four was steered away and burned up over the Pacific a week after the collision.",
         [P("s86e5358", fit=True, z=(1.0, 1.06)), P("sts086-405-008", z=(1.1, 1.2), p0=(0.5, 0.35))]),
    Beat("On the twelfth of July, Commander Tsibliyev developed an irregular heartbeat and was ordered to take medication. The big repair would have to wait for the next crew.",
         [P("sts084-380-019", z=(1.1, 1.22), p0=(0.45, 0.5))], tag="12 JULY 1997"),

    # ------------------------------------------------------------ 8
    Beat("", [chapter_card(8, "Salvage")], hold=4.2, mood="tense"),
    Beat("In August, a new crew arrived: Anatoly Solovyov and Pavel Vinogradov. In spacesuits, they floated into the dark, airless Spektr, in what was called an internal spacewalk.",
         [split(P("nasa5-326-017", fit=True, z=(1.0, 1.06)), anim(hatch_repair()))], lower=("Mir EO-24", "Solovyov · Vinogradov · Foale")),
    Beat("They fitted a new, specially made hatch cover that let the power cables pass through while the hatch stayed closed. In October, a second trip inside connected two of the arrays to a computer, so they could turn to follow the Sun again.",
         [anim(hatch_repair())]),
    Beat("Together, the repairs brought the station back to about seventy per cent of the power it had before the collision.",
         [anim(power("back"))]),
    Beat("Foale and Solovyov also spent six hours outside in Russian suits, inspecting the damage to Spektr's hull. Foale later received the Yuri Gagarin Gold Medal for his efforts.",
         [P("s89e5190", z=(1.0, 1.15)), anim(mir("sealed"))]),
    Beat("There was more to come. Both the main and backup oxygen systems failed, and the crew repaired them. Computers failed, and the arrays would not point the right way. Looking back, it has been called arguably the most dangerous long-duration mission a NASA astronaut has flown.",
         [P("s86e5346", z=(1.0, 1.1))]),

    # ------------------------------------------------------------ 9
    Beat("", [chapter_card(9, "Stay or Leave")], hold=4.2, mood="calm"),
    Beat("In Washington, the US Congress and NASA asked whether it was still safe to send astronauts to Mir at all. NASA's administrator, Daniel Goldin, made the final decision the night before the next launch. The programme would continue.",
         [P("KSC-97PC1430", z=(1.0, 1.08), fit=True)], lower=("STS-86", "Launch, 25 September 1997")),
    Beat("When Atlantis arrived, its crew brought Foale a package of fresh fruit.",
         [P("s86e5299", z=(1.0, 1.1)), P("NASA5-329-023", fit=True, z=(1.0, 1.06))]),
    Beat("On a five-hour spacewalk, Vladimir Titov and Scott Parazynski attached a cap to the docking module, for a future attempt to seal the leak in Spektr's hull. David Wolf took Foale's place on the station.",
         [P("sts086-729-076", fit=True, z=(1.0, 1.06)), P("NASA5-328-030", z=(1.0, 1.1))]),
    Beat("Wolf had not been the plan. Astronaut Wendy Lawrence was. But after the collision, new Russian rules required everyone on Mir to be trained and ready for spacewalks, and a Russian suit could not be made for her in time.",
         [P("NASA5-328-030", z=(1.1, 1.22), p0=(0.55, 0.45))]),
    Beat("On the sixth of October, 1997, Atlantis landed in Florida. Michael Foale had been away about four and a half months. His wife, Rhonda, and their children, five-year-old Jenna and three-year-old Ian, stayed up late to meet him.",
         [P("KSC-97PC1496", z=(1.0, 1.08)), P("KSC-97PC1507", z=(1.0, 1.1))], lower=("Kennedy Space Center", "6 October 1997 · 5:55 p.m.")),
    Beat("", [list_card("Mir, 1997", YEAR)], hold=8.0),

    # ------------------------------------------------------------ ending
    Beat("The shuttle flights to Mir ended in June nineteen ninety-eight. In all, American astronauts spent almost a thousand days on the station, and NASA learned a great deal about long stays in space, just before it began building the International Space Station.",
         [P("sts089-714-072", z=(1.0, 1.12)), P("sts089-714-066", z=(1.0, 1.12))]),
    Beat("Spektr was never lived in again. It was left airless, cut off from the rest of the station. On the twenty-third of March, two thousand and one, Mir was brought down on purpose, and broke apart in the atmosphere.",
         [P("sts089-716-019", z=(1.0, 1.12)), anim(mir("sealed"))]),
    Beat("Michael Foale flew again. In two thousand and three, he commanded the International Space Station. He is the only NASA astronaut to have lived for long stretches on both Mir and the ISS.",
         [FILM(113.0, 0.0, z=(1.0, 1.04))], lower=("Michael Foale", "NASA interview, 2008")),
    Beat("In the summer of nineteen ninety-seven, when the lights went out and the station was spinning, he helped steady it with nothing more than his thumb and the stars.",
         [anim(thumb())], pause=1.2),
    Beat("", [title_card("MIR", "1986 – 2001")], hold=6.0),
]

if __name__ == "__main__" and "--meta" not in sys.argv:
    out = os.path.join(REPO, "videos", "doc05_mir.mp4")
    film = Film(beats, A, out)
    print(f"duration {film.total/60:.2f} min, {len(film.shots)} shots, {sum(len(b.text.split()) for b in beats)} words")
    assert film.total <= 870, film.total
    work = "/tmp/claude-0/s/751400955196/scratchpad/doc05/build"
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        film.render(work, stills=ts); print("stills in", work)
    elif "--plan" in sys.argv:
        for s0, s1, sh, b in film.shots:
            print(f"{s0:7.1f} {s1 - s0:5.1f} {sh.kind:5s} {sh.kw.get('key') or ''} | {b.text[:50]}")
    else:
        print(film.render(work, target_mb=80))

# ---------------------------------------------------------------- upload text (python3 script.py --meta)
TITLE = "Mir 1997: Fire, Collision and the Fight to Save a Space Station"
HOOK = ("25 June 1997. A cargo ship slams into the Russian space station Mir, punching a hole in its hull. Four months earlier, the same station had been on fire. "
        "This is the true story of the year Mir nearly died: the Vika oxygen-canister fire, the failed docking test, the race to seal the leak, "
        "the days in the dark, Michael Foale's thumb against the window, and the cosmonauts who climbed into an airless module to bring the power back.")
TAGS = ["mir space station", "mir 1997", "space documentary", "survival story", "michael foale", "jerry linenger", "progress m-34",
        "spektr", "shuttle mir", "true story"]
CHAPTERS = {1: "The Station", 2: "The Handover", 3: "Fire", 4: "Everything Breaks", 5: "The Test", 6: "Impact",
            7: "In the Dark", 8: "Salvage", 9: "Stay or Leave"}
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
    files = [f'{CRED[k]["title"]} ({CRED[k]["author"]}, {CRED[k]["nasa_id"]})' for k in used]
    lines = [HOOK, "", "Chapters:"] + [f"{t} {name}" for t, name in chapters] + [
        "",
        "Photographs and film: NASA Image and Video Library (public domain), including a 2008 NASA interview with Michael Foale (shown without sound). "
        "This channel is not affiliated with or endorsed by NASA or Roscosmos.",
        "The animated scenes (labelled \"Animated reconstruction\" on screen) are our own illustrations based on the written record; "
        "shapes, paths and gauges are not to scale, and they are not footage or real data. There are no photographs of the fire in this film.",
        "Narration uses a synthetic voice.",
        "Sources: Wikipedia, 'Mir', 'Mir EO-23', 'Mir EO-24', 'Progress M-34', 'Spektr', 'Shuttle–Mir program', 'Michael Foale', 'Jerry M. Linenger'; "
        "NASA's captions for the photos used. Where these sources disagree (the date of the fire, how long it burned, the cause of the collision), the film gives both accounts.",
        "",
        "Files used: " + "; ".join(files) + ".",
        "",
        "#mir #space #survival",
    ]
    d = "\n".join(lines)
    if len(d) >= 5000:
        lines[-3] = "Files used (NASA ids): " + ", ".join(CRED[k]["nasa_id"] for k in used) + "."
        d = "\n".join(lines)
    assert len(d) < 5000, len(d)
    return {"title": TITLE, "description": d, "tags": TAGS, "duration_s": round(film.total, 1), "chapters": chapters}

if __name__ == "__main__" and "--meta" in sys.argv:
    m = meta(Film(beats, A, "/dev/null"))
    json.dump(m, open(os.path.join(HERE, "meta.json"), "w"), indent=1, ensure_ascii=False)
    print(m["title"]); print(m["description"]); print(m["duration_s"])

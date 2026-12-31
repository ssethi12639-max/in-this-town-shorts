"""Documentary #4: Voyager 1, the farthest journey (space and science). Kept under 14:30 while the channel is unverified.

Facts checked against Wikipedia's 'Voyager 1', 'Voyager Golden Record' and 'Pale Blue Dot' articles (fetched 31 Dec 2026)
and NASA's own captions for the photos and film used (NASA Image and Video Library): the April 2024 recovery film
(commands sent 18 April 2024, data back 20 April, over 15 billion miles, about 22.5 hours each way) and the 17 Nov 2026
one-light-day photos (Empire State Building lit gold; Ann Druyan). Quotations are verbatim from those sources.
Media: NASA (public domain). Animations: our own (engine/docu_space.py).
Render:  python3 docs/04_voyager/script.py [--stills 12,80,...] [--plan] [--meta]
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "engine"))
from docu import Beat, Film, photo, clip, chapter_card, title_card, quote_card, stat_card, anim, split  # noqa: E402
from docu_space import (voyager, solar_route, light_signal, telemetry, memory_chip, centaur_burn, heliosphere,  # noqa: E402
                        family_portrait, golden_record, power_curve, gravity_assist)

A = os.path.join(HERE, "assets")
CRED = json.load(open(os.path.join(HERE, "credits.json")))
TEAM = os.path.join(A, "team_reacts.mp4")

def P(key, z=(1.0, 1.12), p0=(0.5, 0.5), p1=None, fit=None):
    return photo(key, z=z, p0=p0, p1=p1, fit=fit, credit=f"{CRED[key]['author']} · public domain")

def FILM(t0, gain=0.0, z=(1.0, 1.06)):
    return clip(TEAM, t0, gain=gain, z=z, credit="NASA/JPL-Caltech film, 20 April 2024 · public domain")

RECORD_ITEMS = ("116 pictures", "Greetings in 55 languages", "Surf, wind, thunder, birds, whales", "Bach, Mozart, Beethoven", "Louis Armstrong, Chuck Berry")

beats = [
    # ------------------------------------------------------------ cold open
    Beat("On the fourteenth of November, 2023, the most distant machine humans have ever built started talking nonsense.",
         [anim(voyager("signal")), anim(telemetry("stuck"))], lead=1.2, mood="dread", tag="14 NOVEMBER 2023"),
    Beat("Voyager One was more than fifteen billion miles away. Its radio still worked. But instead of science, it was sending the same pattern of ones and zeros, over and over again.",
         [anim(telemetry("stuck")), anim(voyager("quiet"))]),
    Beat("Every command from Earth took twenty-two and a half hours to get there. Every answer took twenty-two and a half hours to come back. For five months, the team at NASA's Jet Propulsion Laboratory heard nothing they could use.",
         [anim(light_signal("22½ hours each way", "over 15 billion miles · 24 billion km", "APRIL 2024", back=True))]),
    Beat("The spacecraft was forty-six years old. Its whole computer memory held about sixty-eight kilobytes.",
         [anim(memory_chip("whole"))]),
    Beat("Then, on the twentieth of April, 2024, the team gathered in a conference room, and waited for an answer.",
         [FILM(1.0, 0.25)], lower=("NASA Jet Propulsion Laboratory", "Pasadena, California · 20 April 2024")),
    Beat("", [FILM(13.0, 0.75, z=(1.04, 1.12))], hold=9.0),
    Beat("This is the story of Voyager One: what it found, the photograph that changed how we see ourselves, and the people still keeping it alive, at the very edge of everything.",
         [P("inter_art", z=(1.0, 1.1)), P("pbd2020", z=(1.0, 1.15), p0=(0.62, 0.55))], pause=1.0),
    Beat("", [title_card("VOYAGER 1", "THE FARTHEST JOURNEY")], hold=6.0, mood="tense"),

    # ------------------------------------------------------------ 1
    Beat("", [chapter_card(1, "The Grand Tour")], hold=4.2, mood="calm"),
    Beat("In the nineteen sixties, scientists proposed a grand tour of the outer planets. NASA began work in the early seventies, but budget cuts shrank the plan to just two worlds: Jupiter and Saturn.",
         [anim(solar_route(0.0, 0.66, "THE PLAN: JUPITER AND SATURN")), P("model", z=(1.0, 1.1))]),
    Beat("Voyager One began life as Mariner Eleven. As the design grew more and more different from the old Mariner probes, it was given a new name.",
         [P("fairing", z=(1.0, 1.1), p0=(0.5, 0.4))]),
    Beat("The Jet Propulsion Laboratory built two of them. Each has a ten-sided body, a radio dish three point seven metres wide, sixteen small thrusters, and eleven science instruments.",
         [split(P("model", z=(1.1, 1.25), p0=(0.5, 0.45)), anim(voyager("cruise"))), P("instruments", z=(1.0, 1.08), fit=True)],
         lower=("Voyager", "Built by NASA's Jet Propulsion Laboratory")),
    Beat("There are no solar panels. Instead, three generators on a long boom turn heat from plutonium into electricity. At launch, they made about four hundred and seventy watts.",
         [anim(voyager("cruise", "Three plutonium generators", "on a boom, away from the instruments")), stat_card("470 W", "of power at launch", "From three radioisotope generators")]),

    # ------------------------------------------------------------ 2
    Beat("", [chapter_card(2, "A Message in a Bottle")], hold=4.2, mood="hope"),
    Beat("The probes would never come home. So the project manager, John Casani, had an idea: they should carry a message. He gave the job to the astronomer Carl Sagan, with a budget of fifteen hundred dollars, and six weeks.",
         [P("sagan", z=(1.0, 1.1), p0=(0.4, 0.45)), anim(golden_record())], lower=("Carl Sagan", "Astronomer, Cornell University")),
    Beat("Sagan's team chose a record. It was made of copper, plated with gold, twelve inches across, because it would last far longer in space than magnetic tape.",
         [P("record_prep", z=(1.0, 1.12), p0=(0.5, 0.45)), anim(golden_record())]),
    Beat("On it are a hundred and sixteen pictures, and the sounds of surf, wind, thunder, birds and whales. Greetings in fifty-five languages, one of them from Sagan's six-year-old son, Nick. And music: Bach, Mozart, Beethoven, Louis Armstrong, Chuck Berry.",
         [anim(golden_record(RECORD_ITEMS)), P("mementos", z=(1.0, 1.1), p0=(0.5, 0.6))]),
    Beat("They wanted Here Comes the Sun by the Beatles. The band liked the idea. But the record company, which held the copyright, said no.",
         [P("record", z=(1.0, 1.1))]),
    Beat("The cover shows how to play the record, and where Earth is, using a map of fourteen pulsars. It even carries a tiny sample of uranium, so that whoever finds it could work out how old it is.",
         [P("record_cover", z=(1.0, 1.1), p0=(0.45, 0.5)), P("dodd", z=(1.0, 1.12), p0=(0.45, 0.4))]),
    Beat("Etched by hand near the centre are the words: to the makers of music, all worlds, all times.",
         [quote_card("1977", "THE GOLDEN RECORD", "To the makers of music – all worlds, all times.", "Hand-etched on the record")], pause=1.0),
    Beat("Sagan knew the odds. The spacecraft will be encountered and the record played only if there are advanced space-faring civilizations in interstellar space. But the launching of this bottle into the cosmic ocean says something very hopeful about life on this planet.",
         [quote_card("1977", "CARL SAGAN", "The launching of this 'bottle' into the cosmic 'ocean' says something very hopeful about life on this planet.", "His words · re-created reading")], pause=1.0),

    # ------------------------------------------------------------ 3
    Beat("", [chapter_card(3, "Three Point Four Seconds")], hold=4.2, mood="tense"),
    Beat("Voyager Two launched first, on the twentieth of August, 1977. Voyager One followed on the fifth of September, from Cape Canaveral, on a Titan Centaur rocket. It was on a faster path, and would reach Jupiter and Saturn first.",
         [P("vehicle", z=(1.0, 1.1), p0=(0.5, 0.4)), P("launch2", z=(1.0, 1.15), p0=(0.5, 0.35))], tag="5 SEPTEMBER 1977"),
    Beat("But the launch nearly failed. The Titan's second stage shut down too early, leaving about twelve hundred pounds of fuel unburned.",
         [split(P("launch", z=(1.0, 1.1), p0=(0.45, 0.4)), anim(centaur_burn()))]),
    Beat("The computers on the Centaur upper stage made up for it, and burned far longer than planned. When the engine finally cut off, there were just three point four seconds of fuel to spare.",
         [anim(centaur_burn()), stat_card("3.4 seconds", "of fuel to spare", "Centaur cut-off, 5 September 1977")]),
    Beat("If the same fault had happened on Voyager Two's launch, its Centaur would have run dry before reaching the right path.",
         [P("launch3", z=(1.0, 1.12), p0=(0.5, 0.35))]),
    Beat("Ahead lay Jupiter's intense radiation. Shortly before launch, engineers had even wrapped strips of ordinary kitchen foil around some of the cables, for extra shielding.",
         [P("fairing", z=(1.1, 1.25), p0=(0.5, 0.55)), anim(voyager("cruise"))]),

    # ------------------------------------------------------------ 4
    Beat("", [chapter_card(4, "Jupiter")], hold=4.2, mood="hope"),
    Beat("By December 1978, still eighty-three million kilometres out, Voyager One was already seeing Jupiter in more detail than the best telescopes on Earth.",
         [P("jup_early", z=(1.0, 1.1), fit=True), P("jup_first", z=(1.0, 1.1), fit=True)], tag="DECEMBER 1978"),
    Beat("On the twenty-fifth of February, 1979, it sent back the first detailed image of the Great Red Spot.",
         [P("grs", z=(1.0, 1.18), p0=(0.45, 0.45)), P("grs2", z=(1.0, 1.12))], tag="25 FEBRUARY 1979"),
    Beat("On the fifth of March, it passed about three hundred and forty-nine thousand kilometres from the planet's centre. Most of what it learned came in the forty-eight hours around that moment.",
         [split(P("grs_mosaic", z=(1.05, 1.2)), anim(voyager("jupiter"))), stat_card("349,000 km", "from Jupiter's centre", "Closest approach · 5 March 1979")], tag="5 MARCH 1979"),
    Beat("The biggest surprise was the moon Io. Voyager saw volcanoes erupting there. It was the first time anyone had seen active volcanoes on another world.",
         [P("io", z=(1.0, 1.15), fit=True), P("jup_io", z=(1.0, 1.1), fit=True)], lower=("Io", "Jupiter's innermost large moon")),
    Beat("It also found faint rings around Jupiter, and two new moons, Metis and Thebe. Near Io, it took a dose of radiation a thousand times what would kill a person.",
         [P("jup_moons", z=(1.0, 1.1), fit=True), stat_card("1,000×", "a lethal dose for a human", "Radiation near Io")]),
    Beat("Then Jupiter's gravity bent Voyager's path, and flung it on towards Saturn.",
         [anim(gravity_assist())]),

    # ------------------------------------------------------------ 5
    Beat("", [chapter_card(5, "The Choice")], hold=4.2, mood="calm"),
    Beat("On the twelfth of November, 1980, Voyager One swept within a hundred and twenty-four thousand kilometres of Saturn's cloud tops.",
         [P("sat_c", z=(1.0, 1.1), fit=True), split(P("rings", z=(1.0, 1.1), fit=True), anim(voyager("saturn")))], tag="12 NOVEMBER 1980"),
    Beat("It found complex, braided structures in the rings, and timed Saturn's day: ten hours, thirty-nine minutes.",
         [P("rings", z=(1.1, 1.3), fit=False), P("sat_montage", z=(1.0, 1.1))]),
    Beat("But the team had to make a choice. Voyager One could go on to Pluto. Or it could fly close to Titan, Saturn's largest moon, which was known to have a thick atmosphere. They chose Titan.",
         [P("titan_c", z=(1.0, 1.1), fit=True), anim(solar_route(0.6, 0.75, "PLUTO, OR TITAN?"))], lower=("Titan", "Saturn's largest moon")),
    Beat("Titan's orange haze hid its surface. But Voyager's measurements led scientists to wonder whether there were lakes of liquid hydrocarbons down below.",
         [P("titan_c", z=(1.1, 1.25), fit=True)]),
    Beat("The pass took Voyager One beneath Saturn's south pole, and up out of the plane of the planets. Its tour was over. Had it failed at Titan, Voyager Two would have been sent there instead, and would never have reached Uranus and Neptune.",
         [anim(solar_route(0.66, 1.0, "OUT OF THE PLANE OF THE PLANETS")), P("sat_montage", z=(1.1, 1.25), p0=(0.45, 0.5))]),

    # ------------------------------------------------------------ 6
    Beat("", [chapter_card(6, "The Pale Blue Dot")], hold=4.2, mood="hope"),
    Beat("As Voyager One left Saturn, Carl Sagan suggested that one day, it should turn around and take one last picture of Earth. It would have little scientific value. But it might show us where we really are.",
         [split(P("sagan", z=(1.1, 1.25), p0=(0.35, 0.4)), anim(voyager("turn"))), anim(voyager("turn"))]),
    Beat("There were fears that pointing the camera so close to the Sun could damage it. The people who wrote the commands were being moved to other jobs. In the end, NASA's administrator, Richard Truly, made sure it happened.",
         [P("perspective", z=(1.0, 1.1))]),
    Beat("On the fourteenth of February, 1990, from six billion kilometres away, Voyager One took sixty pictures: a family portrait of six planets.",
         [anim(family_portrait()), P("mosaic60", z=(1.0, 1.0), fit=True)], tag="14 FEBRUARY 1990"),
    Beat("The pictures took months to come home. In three of them, Earth was just a point of light, less than a single pixel, sitting in a band of sunlight reflected inside the camera.",
         [P("six", z=(1.0, 1.08), fit=True), P("pbd", z=(1.0, 1.35), fit=True, p0=(0.58, 0.62))]),
    Beat("Four years later, Sagan wrote about that dot. Look again at that dot. That's here. That's home. That's us.",
         [P("pbd2020", z=(1.0, 1.2), p0=(0.62, 0.55)), quote_card("1994", "CARL SAGAN", "Look again at that dot. That's here. That's home. That's us.", "From his book Pale Blue Dot · re-created reading")], pause=1.2),
    Beat("Soon after the family portrait, Voyager's cameras were switched off for good, to save power. The software to run them has since been removed.",
         [anim(voyager("dark")), P("pbd2020", z=(1.2, 1.4), p0=(0.62, 0.55), fit=False)]),

    # ------------------------------------------------------------ 7
    Beat("", [chapter_card(7, "Leaving the Sun Behind")], hold=4.2, mood="tense"),
    Beat("The Sun blows out a constant wind of charged particles, and that wind fills a vast bubble around the planets. Voyager's new goal was the edge of that bubble.",
         [anim(heliosphere("cross"))]),
    Beat("In 1998, it overtook Pioneer Ten to become the most distant spacecraft. In December 2004, it crossed the termination shock, where the solar wind slows down suddenly.",
         [anim(heliosphere("cross")), P("stone2017", z=(1.0, 1.1), p0=(0.5, 0.35))], lower=("Ed Stone", "Voyager project scientist")),
    Beat("Then, on the twenty-fifth of August, 2012, the particles from the Sun almost disappeared, and cosmic rays from outside jumped.",
         [anim(heliosphere("particles"))], tag="25 AUGUST 2012"),
    Beat("Was it outside? Not everyone agreed. The magnetic field hadn't turned, as some expected. And the instrument that measured plasma directly had broken in 1980.",
         [P("stone2013", z=(1.0, 1.12), p0=(0.45, 0.35))]),
    Beat("In December 2012, the project scientist, Ed Stone, put it like this. Voyager has discovered a new region of the heliosphere that we had not realized was there. We're still inside, apparently. But the magnetic field now is connected to the outside. So it's like a highway letting particles in and out.",
         [quote_card("3 DECEMBER 2012", "ED STONE, VOYAGER PROJECT SCIENTIST", "We're still inside, apparently. But the magnetic field now is connected to the outside. So it's like a highway letting particles in and out.", "His words · re-created reading")], pause=1.0),
    Beat("The proof came from the Sun itself. A solar outburst sent a wave out through space. In 2013, it reached Voyager, and set the gas around it vibrating. The pitch showed the gas was about eighty times denser than before. It was interstellar space.",
         [P("sounds", z=(1.0, 1.08), fit=True), P("inter_art2", z=(1.0, 1.12))]),
    Beat("On the twelfth of September, 2013, NASA made it official. Voyager One was the first human-made object to reach interstellar space.",
         [P("dodd", z=(1.0, 1.1), p0=(0.45, 0.4)), P("inter_art", z=(1.05, 1.2))], lower=("NASA Headquarters", "12 September 2013")),

    # ------------------------------------------------------------ 8
    Beat("", [chapter_card(8, "Sixty-Eight Kilobytes")], hold=4.2, mood="dread"),
    Beat("Keeping it going gets harder every year. Its power is fading, so heaters and instruments have been switched off one by one. Fuel lines to its thrusters have clogged. In 2017, the team fired thrusters that hadn't been used since 1980. They worked.",
         [anim(power_curve()), anim(voyager("dark"))]),
    Beat("Then came November 2023. The flight data computer, which packages everything Voyager sends home, stopped working properly with the radio. A reboot didn't fix it.",
         [anim(telemetry("stuck")), split(P("dss43", z=(1.0, 1.1)), anim(voyager("quiet")))], tag="NOVEMBER 2023"),
    Beat("Voyager could still hear commands, and its steady carrier signal showed it was alive. By March 2024, the team was starting to understand what it was sending.",
         [anim(voyager("quiet", "Only a carrier signal", "the spacecraft is alive, but sends nothing readable")), anim(light_signal("22½ hours each way", "over 15 billion miles", "EVERY TEST TAKES TWO DAYS", back=True))]),
    Beat("They found the fault: one memory chip in that computer. About three percent of it was corrupted beyond repair, perhaps hit by a high-energy particle, or simply worn out by age.",
         [anim(memory_chip("chip"))]),
    Beat("The code stored there had to move. But in sixty-eight kilobytes, there wasn't room for even two hundred and fifty-six extra bits. So the engineers deleted code nobody needed any more, including the code for sending back data from Jupiter.",
         [anim(memory_chip("move"))]),
    Beat("They sent the commands on the eighteenth of April. Almost two days later, the answer came back.",
         [FILM(14.0, 0.3)], tag="20 APRIL 2024"),
    Beat("Readable data, for the first time in five months. In June, all four of its science instruments were sending again.",
         [anim(telemetry("back")), FILM(26.0, 0.25, z=(1.05, 1.1))]),
    Beat("That October, a fault made Voyager shut off its main radio and fall back to a backup transmitter it hadn't used since 1981. The team found the faint signal, and by mid-November had the main radio working again.",
         [anim(voyager("quiet", "October 2024", "a backup transmitter, last used in 1981")), P("dss43", z=(1.1, 1.25), p0=(0.5, 0.45))]),

    # ------------------------------------------------------------ 9
    Beat("", [chapter_card(9, "One Light-Day")], hold=4.2, mood="calm"),
    Beat("In 2025, engineers revived backup thrusters that hadn't worked since 2004. They were racing a deadline: the giant dish in Canberra, the only antenna that can send Voyager commands, was going offline for upgrades.",
         [P("dss43c", z=(1.0, 1.12)), P("dss43b", z=(1.0, 1.1))], lower=("Deep Space Station 43", "Canberra, Australia")),
    Beat("And in November 2026, Voyager One became the first spacecraft to reach one light-day from Earth. A radio signal, the fastest thing there is, now takes a full day to cross the gap.",
         [anim(light_signal("24 hours", "about 16.1 billion miles · 25.9 billion km", "ONE LIGHT-DAY"))], tag="NOVEMBER 2026"),
    Beat("In New York, the Empire State Building was lit gold, for the record. Ann Druyan, the record's creative director and Carl Sagan's widow, was there. NASA asked people to shine a light at the sky and flash V G R, Voyager's call sign, in Morse code.",
         [P("esb", z=(1.0, 1.12), p0=(0.5, 0.45)), P("druyan", z=(1.0, 1.1), p0=(0.5, 0.4))], lower=("Empire State Building", "New York · 17 November 2026")),
    Beat("Two of its instruments are still working. Its power may last long enough to send engineering data until about 2036. After that, Voyager One will fall silent.",
         [anim(voyager("dark")), anim(power_curve())]),
    Beat("But it will keep going. In about three hundred years, it should reach the Oort cloud. In about forty thousand years, it will pass within one point six light-years of a star called Gliese four four five.",
         [anim(voyager("dark", "Heading towards the constellation Ophiuchus")), P("inter_art", z=(1.1, 1.25), p0=(0.6, 0.5))]),
    Beat("It left Earth in 1977 to visit two planets. It ended up looking back at all of us from six billion kilometres away, and then going further than anything we have ever made.",
         [P("pbd", z=(1.0, 1.25), fit=True, p0=(0.58, 0.62)), P("launch2", z=(1.0, 1.1), p0=(0.5, 0.3))], mood="hope"),
    Beat("Somewhere out there, past the edge of the Sun's wind, it still carries a golden record, and a message for whoever finds it: to the makers of music, all worlds, all times.",
         [anim(golden_record()), anim(voyager("dark"))], pause=1.5),
    Beat("", [title_card("VOYAGER 1", "LAUNCHED 5 SEPTEMBER 1977")], hold=6.0),
]

if __name__ == "__main__" and "--meta" not in sys.argv:
    out = os.path.join(REPO, "videos", "doc04_voyager.mp4")
    film = Film(beats, A, out)
    print(f"duration {film.total/60:.2f} min, {len(film.shots)} shots, {sum(len(b.text.split()) for b in beats)} words")
    assert film.total <= 870, film.total
    work = "/tmp/claude-0/s/751400955196/scratchpad/doc04/build"
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        film.render(work, stills=ts); print("stills in", work)
    elif "--plan" in sys.argv:
        for s0, s1, sh, b in film.shots:
            print(f"{s0:7.1f} {s1 - s0:5.1f} {sh.kind:5s} {sh.kw.get('key') or ''} | {b.text[:50]}")
    else:
        print(film.render(work, target_mb=80))

# ---------------------------------------------------------------- upload text (python3 script.py --meta)
TITLE = "Voyager 1: The Farthest Journey Ever Made"
HOOK = ("November 2023. Voyager 1, more than 15 billion miles from Earth, starts sending gibberish. Every command takes 22 and a half hours to arrive. "
        "This is the true story of humanity's most distant spacecraft: the near-failed launch, the volcanoes of Io, the choice at Saturn, the Golden Record, "
        "the Pale Blue Dot, the crossing into interstellar space, and the engineers who rewrote a 46-year-old computer from 15 billion miles away.")
TAGS = ["voyager 1", "space documentary", "nasa", "golden record", "pale blue dot", "interstellar space", "carl sagan",
        "science documentary", "space exploration", "true story"]
CHAPTERS = {1: "The Grand Tour", 2: "A Message in a Bottle", 3: "Three Point Four Seconds", 4: "Jupiter", 5: "The Choice",
            6: "The Pale Blue Dot", 7: "Leaving the Sun Behind", 8: "Sixty-Eight Kilobytes", 9: "One Light-Day"}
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
        "Photographs and film: NASA Image and Video Library (public domain), including the NASA/JPL-Caltech film of the Voyager team on 20 April 2024. "
        "This channel is not affiliated with or endorsed by NASA.",
        "The animated scenes (labelled \"Animated reconstruction\" on screen) are our own illustrations based on the written record; "
        "distances, paths and graphs are not to scale, and they are not footage or real data.",
        "Narration and the re-created readings use a synthetic voice; quotations are as given in the sources below.",
        "Sources: Wikipedia, 'Voyager 1', 'Voyager Golden Record', 'Pale Blue Dot'; NASA's captions for the photos and film used.",
        "",
        "Files used: " + "; ".join(files) + ".",
        "",
        "#voyager1 #space #science",
    ]
    d = "\n".join(lines)
    if len(d) >= 5000:   # keep under YouTube's limit: shorten the file list to ids
        lines[-3] = "Files used (NASA ids): " + ", ".join(CRED[k]["nasa_id"] for k in used) + "."
        d = "\n".join(lines)
    assert len(d) < 5000, len(d)
    return {"title": TITLE, "description": d, "tags": TAGS, "duration_s": round(film.total, 1), "chapters": chapters}

if __name__ == "__main__" and "--meta" in sys.argv:
    m = meta(Film(beats, A, "/dev/null"))
    json.dump(m, open(os.path.join(HERE, "meta.json"), "w"), indent=1, ensure_ascii=False)
    print(m["title"]); print(m["description"]); print(m["duration_s"])

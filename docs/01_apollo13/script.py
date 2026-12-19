"""Documentary #1: Apollo 13 — The 87 Hours.

Facts checked against Wikipedia's 'Apollo 13' article (research notes in the session) and NASA captions.
All photos and film: NASA, public domain (see credits.json). The radio lines are re-created readings of the
real air-to-ground transcript and are labelled as such on screen.
Render:  python3 docs/01_apollo13/script.py [--stills 12,80,...] [--preview SECONDS]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "engine"))
from docu import (Beat, Film, photo, clip, chapter_card, title_card, quote_card, stat_card, list_card,  # noqa: E402
                  trajectory, anim, split)
from docu_anim import apollo_stack, tank_cutaway, co2_mailbox, reentry, ship_systems  # noqa: E402

A = os.path.join(HERE, "assets")
LAUNCH = os.path.join(A, "KSC-19700411-MH-NAS01-0001-Apollo_13_Launch_Post_Launch_with_Spiro_Agnew_and_Billie_Brandt_B_0664.mp4")
SPLASH = os.path.join(A, "KSC-19700417-MH-NAS01-0001-Apollo_13_Splashdown_and_Recovery_B_1373.mp4")
PRESS = os.path.join(A, "KSC-19700413-MH-NAS01-0001-Apollo_13_Lunar_Landing_Abort_Press_Conference_B_2150.mp4")
EARTH_IMG, MOON_IMG = os.path.join(A, "as13-60-8588.jpg"), os.path.join(A, "as13-60-8703.jpg")
RADIO = "Air-to-ground transcript · re-created reading"
# path fractions on the trajectory diagram
F_TLI, F_BANG, F_DPS, F_MOON, F_PC2, F_HOME = 0.03, 0.30, 0.36, 0.52, 0.60, 0.995
MARKS = [(F_BANG, "!Oxygen tank explodes"), (F_DPS, "Burn back to free return"),
         (F_MOON, "Behind the Moon"), (F_PC2, "PC+2 burn")]

def sclip(t0, **kw):
    """Splashdown film: its 4:3 picture sits inside black bars, so crop to it."""
    return clip(SPLASH, t0, crop=(0.147, 0.008, 0.722, 0.992), **kw)

def traj(f0, f1, title="", n=None):
    return trajectory(f0, f1, [m for m in MARKS if n is None or m[0] <= n], title, EARTH_IMG, MOON_IMG)

beats = [
    # ------------------------------------------------------------ cold open
    Beat("On the night of April thirteenth, 1970, three men were drifting through the dark, more than three hundred thousand kilometres from home.",
         [photo("as13-60-8588", z=(1.25, 1.0))], lead=1.2, mood="dread", tag="APRIL 13, 1970"),
    Beat("Back in Houston, the room watching over them was quiet. The flight had been going so smoothly that the television networks hadn't even bothered to show the crew's latest broadcast.",
         [photo("s70-35368", p0=(0.3, 0.5), p1=(0.6, 0.45)), photo("S70-34627", z=(1.1, 1.0))]),
    Beat("Then, fifty-five hours and fifty-four minutes into the mission, the spacecraft shook with a loud bang.",
         [split(photo("as13-59-8484", z=(1.0, 1.25), p0=(0.5, 0.45)), anim(apollo_stack("explosion", t_event=4.6)))], sfx=[(4.6, "boom", 0.9)], pause=1.4),
    Beat("", [quote_card("055:55:20", "SWIGERT", "Okay, Houston, we've had a problem here.", RADIO)],
         quote=("SWIGERT", "Okay, Houston, we've had a problem here.", "am_michael"), pause=1.2, lead=0.8),
    Beat("What followed were eighty-seven hours of improvisation, cold and fear, as engineers on the ground and three astronauts in space tried to bring a broken ship home.",
         [photo("as13-59-8500", z=(1.0, 1.15)), photo("S70-34902", p0=(0.4, 0.5), p1=(0.6, 0.5))]),
    Beat("This is the true story of Apollo thirteen.", [photo("S69-60662", z=(1.0, 1.08), fit=True)], pause=1.0),
    Beat("", [title_card("APOLLO 13", "THE 87 HOURS")], hold=6.0, mood="tense"),

    # ------------------------------------------------------------ 1
    Beat("", [chapter_card(1, "The Thirteenth Apollo")], hold=4.2, mood="calm"),
    Beat("By the spring of 1970, going to the Moon had started to feel almost routine. Apollo eleven had landed in July. Apollo twelve followed in November. For a lot of people watching at home, the race was already won.",
         [photo("S70-32990", z=(1.0, 1.1)), clip(LAUNCH, 250, z=(1.0, 1.05))]),
    Beat("Apollo thirteen was meant to be the third landing. Its target was a hilly region called Fra Mauro, where scientists hoped to find some of the oldest rock on the Moon.",
         [photo("as13-60-8703", z=(1.0, 1.15)), photo("as13-60-8675", p0=(0.3, 0.5), p1=(0.6, 0.5))]),
    Beat("Its commander was Jim Lovell. At forty-two, he had already flown on Gemini seven, Gemini twelve and Apollo eight, the first crew ever to circle the Moon. No astronaut had spent more time in space.",
         [photo("S69-62224", z=(1.0, 1.1)), photo("as08-13-2329", z=(1.0, 1.12), p0=(0.6, 0.5))],
         lower=("Jim Lovell", "Commander · 572 hours in space")),
    Beat("Fred Haise, thirty-six, would walk on the Moon beside him. And flying the command module would be Ken Mattingly.",
         [photo("S70-34687", z=(1.0, 1.1)), photo("S70-24016", z=(1.0, 1.1))]),
    Beat("Except he never got the chance. Seven days before launch, backup astronaut Charlie Duke caught rubella, German measles, from a friend of his son. The crews had trained together, so everyone had been exposed. Of the five men, only Mattingly had no immunity.",
         [photo("S70-24009", p0=(0.4, 0.5), p1=(0.55, 0.45)), photo("S70-27036", z=(1.0, 1.12))], mood="tense"),
    Beat("Two days before launch, he was grounded. His backup, Jack Swigert, took the seat. Mattingly never did get sick. He would fly to the Moon two years later, on Apollo sixteen.",
         [photo("108-KSC-70PC-105", z=(1.0, 1.1)), photo("S70-34851", z=(1.0, 1.1))], lower=("Jack Swigert", "Command module pilot · joined 2 days before launch")),
    Beat("Swigert joined in such a rush that he forgot one small thing. His federal income tax return was due on April fifteenth. When he mentioned it over the radio, the flight controllers burst out laughing.",
         [photo("S70-36485", z=(1.0, 1.1))], mood="calm"),
    Beat("On April eleventh, at thirteen minutes past two in the afternoon, the Saturn five's engines lit.",
         [clip(LAUNCH, 1150, z=(1.0, 1.03)), clip(LAUNCH, 1165)], lower=("Kennedy Space Center, Florida", "April 11, 1970 · 2:13 p.m. EST")),
    Beat("", [clip(LAUNCH, 1170, gain=0.55, z=(1.0, 1.08)), clip(LAUNCH, 1188, gain=0.55)], hold=9.0,
         sfx=[(0.0, "rumble", 0.5)]),
    Beat("Even the launch wasn't perfect. During the climb, the centre engine of the second stage shut down about two minutes early, shaken by violent vibrations called pogo. The other engines simply burned longer to make up for it, and the ship reached orbit almost exactly where it should have.",
         [clip(LAUNCH, 1205, speed=0.7), clip(LAUNCH, 1287, z=(1.0, 1.08))]),
    Beat("About two hours later, the third stage fired again and sent Apollo thirteen toward the Moon. The crew had named their two spacecraft. The command module was Odyssey. The lunar module, which would carry Lovell and Haise down to the surface, was Aquarius, after the bringer of water.",
         [traj(0.0, F_TLI + 0.12, "Translunar coast", n=0), anim(apollo_stack("cruise", earth=EARTH_IMG))]),
    Beat("For two days, almost nothing went wrong.", [photo("as13-60-8588", z=(1.0, 1.1))], pause=1.0),

    # ------------------------------------------------------------ 2
    Beat("", [chapter_card(2, "A Routine Stir")], hold=4.2),
    Beat("Fifty-five hours in, the crew gave a television tour of their ship, with Lovell playing host. But none of the networks carried it. Marilyn Lovell, Jim's wife, had to go to a viewing room at Mission Control just to watch her husband.",
         [photo("S70-34901", p0=(0.3, 0.5), p1=(0.4, 0.45)), photo("S70-35012", z=(1.0, 1.1))], tag="MET 055:00:00"),
    Beat("When the broadcast ended, Haise began closing up Aquarius, and Lovell put the camera away. They were about three hundred and thirty thousand kilometres from Earth.",
         [traj(F_TLI + 0.12, F_BANG - 0.01, "April 13, 1970 · 10 p.m. EST", n=0)]),
    Beat("Behind them, in the service module, sat two tanks of super-cold oxygen. They fed the fuel cells that made the ship's electricity and water, and they held the air the men would breathe. Every day, little fans inside the tanks were switched on to stir the contents, so the gauges would read correctly.",
         [split(photo("S70-35369", p0=(0.4, 0.5), p1=(0.6, 0.5)), anim(tank_cutaway("normal"))), photo("S70-34904", z=(1.0, 1.12))], mood="tense"),
    Beat("Capcom Jack Lousma passed the request up. Swigert flipped the switches, and after a few seconds, turned them off again.",
         [photo("S70-34902", z=(1.05, 1.2), p0=(0.5, 0.4))], tag="MET 055:53"),
    Beat("Ninety-five seconds later, the crew heard what they called a pretty large bang. The ship shuddered. Warning lights came on. For almost two seconds, Houston lost all data from the spacecraft.",
         [split(photo("as13-59-8484", z=(1.2, 1.35)), anim(tank_cutaway("stir")), w=1.3), stat_card("1.8", "seconds of silence", "Telemetry lost at 055:54:53")], sfx=[(1.7, "boom", 1.0)], mood="dread"),
    Beat("Lovell's first thought was a prank. Haise liked to startle his crewmates with a valve in the lunar module that made a loud bang of its own. But one look at Haise's face told him this was something else.",
         [photo("S69-62224", z=(1.15, 1.3), p0=(0.5, 0.4)), photo("S70-36485", z=(1.1, 1.25))]),
    Beat("", [quote_card("055:55:20", "SWIGERT", "Okay, Houston, we've had a problem here.", RADIO)],
         quote=("SWIGERT", "Okay, Houston, we've had a problem here.", "am_michael"), pause=0.8, lead=0.6),
    Beat("", [quote_card("055:55:42", "LOVELL", "Houston, we've had a problem. We've had a Main B Bus undervolt.", RADIO)],
         quote=("LOVELL", "Houston, we've had a problem. We've had a Main B Bus undervolt.", "am_eric"), pause=1.2, lead=0.4),

    # ------------------------------------------------------------ 3
    Beat("", [chapter_card(3, "We've Had a Problem")], hold=4.2),
    Beat("At first, nobody in Mission Control understood what they were looking at. Oxygen pressure was dropping. Power was failing. So many readings went wrong at once that some controllers suspected a fault in the instruments rather than the spacecraft.",
         [photo("S70-34902", p0=(0.35, 0.5), p1=(0.6, 0.5)), photo("S70-35012", z=(1.1, 1.0))], mood="tense"),
    Beat("The lead flight director was Gene Kranz, in charge of the White team. Around him, dozens of engineers began working the problem, one system at a time.",
         [photo("S70-35139", z=(1.0, 1.12)), photo("s70-35368", z=(1.1, 1.0))]),
    Beat("Then Lovell looked out of his window. Something was streaming away from the ship. He reported a gas of some sort, venting into space.",
         [split(photo("as13-58-8458", z=(1.0, 1.3)), anim(apollo_stack("venting"))), quote_card("", "LOVELL", "…a gas of some sort.", RADIO)]),
    Beat("That changed everything. These weren't false readings. The ship was bleeding oxygen.",
         [photo("as13-59-8501", z=(1.0, 1.2))], mood="dread"),
    Beat("Oxygen tank two was gone. Tank one was leaking. Two of the three fuel cells were dead. And without oxygen, the last fuel cell would die too, taking the command module's power, water and air with it.",
         [stat_card("2 of 3", "fuel cells dead", "Oxygen tank 2: empty · Oxygen tank 1: leaking")]),
    Beat("Odyssey was the only part of the ship built to survive the fall back through Earth's atmosphere. Its batteries had to be saved for that final plunge. So the crew needed somewhere else to live.",
         [photo("as13-59-8500", z=(1.05, 1.2)), photo("AS13-59-8562", z=(1.0, 1.15))]),
    Beat("Lovell and Haise powered up the lunar module, Aquarius, while Swigert shut Odyssey down. The landing craft was now a lifeboat.",
         [split(photo("as13-59-8484", z=(1.0, 1.12)), anim(apollo_stack("lifeboat")))]),
    Beat("On Earth, the news broke fast. The Moon landing was off. The only mission now was to bring three men home alive.",
         [clip(PRESS, 1850, z=(1.0, 1.06)), clip(PRESS, 3412)], lower=("Manned Spacecraft Center, Houston", "Press briefing · April 13, 1970")),

    # ------------------------------------------------------------ 4
    Beat("", [chapter_card(4, "The Lifeboat")], hold=4.2, mood="tense"),
    Beat("Aquarius was a remarkable machine, but it was never meant for this. It was designed to keep two men alive on the surface of the Moon for about two days.",
         [stat_card("2 men · 2 days", "what Aquarius was built for")]),
    Beat("Now it had to keep three men alive for four.", [stat_card("3 men · 4 days", "what it now had to survive")], pause=0.9),
    Beat("And there was a bigger problem. To reach Fra Mauro, Apollo thirteen had left the free-return path, the route that loops around the Moon and falls back to Earth on its own. On its current course, it would not come home.",
         [traj(F_BANG - 0.03, F_DPS - 0.01, "Off the free-return path", n=F_BANG)]),
    Beat("The service module's big engine could have fixed that. But nobody knew how badly the service module was damaged. So Houston chose the lunar module's descent engine, the one built to land on the Moon. New procedures had to be worked out, because nobody had ever planned to steer the whole stack with it.",
         [photo("S70-35369", z=(1.0, 1.12)), photo("S70-34627", p0=(0.4, 0.5), p1=(0.6, 0.5))]),
    Beat("At sixty-one hours and twenty-nine minutes, it fired for thirty-four seconds. Apollo thirteen was back on a path that would bring it home.",
         [traj(F_DPS - 0.01, F_DPS + 0.06, "Burn 1 · descent engine · 34 seconds", n=F_DPS)], tag="MET 061:29:43"),
    Beat("But that path would take about four days, and end in the Indian Ocean, where NASA had few recovery ships. Supplies were too tight to wait. So the space centre's director, Robert Gilruth, approved a second burn to speed them up.",
         [photo("S70-35139", p0=(0.3, 0.5), p1=(0.5, 0.5)), photo("S70-35012", z=(1.0, 1.1))]),
    Beat("On April fourteenth, the crew swung around the far side of the Moon, cut off from all radio contact with Earth.",
         [traj(F_DPS + 0.06, F_MOON + 0.02, "Far side of the Moon", n=F_MOON), photo("as13-60-8635", p0=(0.4, 0.5), p1=(0.6, 0.5))], mood="calm"),
    Beat("At their farthest point, they were four hundred thousand kilometres from Earth. No human beings had ever been so far from home. That record would stand for fifty-six years, until Artemis two flew around the Moon in 2026.",
         [stat_card("", "kilometres from Earth", "The farthest humans had ever travelled", count=(0, 400171, "{:,.0f}")), photo("as13-60-8675", z=(1.0, 1.15))]),
    Beat("For Haise and Swigert, on their first spaceflight, it was the closest look at the Moon they would ever get.",
         [photo("as13-60-8703", z=(1.0, 1.2))], pause=1.0),
    Beat("Two hours after their closest approach, Aquarius fired its descent engine again, this time for more than four minutes. It would cut about twelve hours off the trip, and bring them down in the Pacific. The ship was surrounded by glittering debris, so the crew checked their aim against the one star that debris could never hide. The Sun.",
         [traj(F_MOON + 0.02, F_PC2 + 0.05, "Burn 2 · PC+2 · 4 min 23 s", n=F_PC2), photo("as13-59-8501", z=(1.0, 1.15))], tag="PC+2", mood="hope"),

    # ------------------------------------------------------------ 5
    Beat("", [chapter_card(5, "The Mailbox")], hold=4.2, mood="tense"),
    Beat("Power and water were serious problems. But the most urgent threat was invisible. With every breath, the three men were filling the cabin with carbon dioxide.",
         [photo("as13-59-8484", z=(1.15, 1.3), p0=(0.45, 0.4))]),
    Beat("Aquarius scrubbed its air with canisters of lithium hydroxide, but it only carried enough for two men over two days. Odyssey had plenty of spare canisters. The problem was their shape. The command module's were square. The lunar module's were round. They didn't fit.",
         [list_card("The problem", ["Aquarius: round canisters, for 2 men", "Odyssey: square canisters, plenty spare", "They didn't fit"]), anim(co2_mailbox("fit"))]),
    Beat("In Houston, engineers gathered copies of everything the crew had on board and built a fix on a table. Plastic bags. Cardboard covers from the flight plan. Suit hoses. And a lot of duct tape. They called it the mailbox.",
         [split(photo("S70-35013", z=(1.0, 1.15)), anim(co2_mailbox("build")))]),
    Beat("Capcom Joe Kerwin read the instructions up to the crew, step by step, for about an hour. Swigert and Haise built it. And almost immediately, the carbon dioxide levels began to fall.",
         [photo("as13-62-8929", z=(1.0, 1.15))], mood="hope"),
    Beat("Lovell later called it a fine example of cooperation between ground and space.",
         [photo("as13-62-8929", z=(1.2, 1.3), p0=(0.5, 0.4))], pause=0.9),

    # ------------------------------------------------------------ 6
    Beat("", [chapter_card(6, "Cold, Dark and Thirsty")], hold=4.2, mood="dread"),
    Beat("To save power, almost everything was switched off. The heaters. Most of the lights. The computers. Inside the spacecraft, the temperature fell as low as three degrees Celsius, and the cabin grew cold and wet.",
         [split(photo("as13-59-8484", z=(1.0, 1.1)), anim(ship_systems()), w=1.4), stat_card("3 °C", "inside the spacecraft")]),
    Beat("Lovell thought about having the crew put on their spacesuits, but decided they would be too hot. Instead, he and Haise pulled on their lunar boots, the boots they should have worn on the Moon.",
         [photo("S70-28229", z=(1.0, 1.1))]),
    Beat("Water was rationed to two hundred millilitres per person per day. Less than a glass. Together, the three men lost fourteen kilograms. Haise developed a serious urinary infection from drinking so little.",
         [stat_card("200 ml", "of water per person, per day", "The crew lost 14 kg between them")]),
    Beat("Then the ship began drifting off course. With the lunar module's guidance system shut down, Houston gave the crew an old trick from Earth orbit. Hold the line between day and night on the Earth steady in the window, and use it to aim. At a hundred and five hours, the engine fired for fourteen seconds. It worked.",
         [photo("as13-60-8588", z=(1.0, 1.2)), traj(F_PC2 + 0.05, 0.86, "Course correction · 14 seconds", n=F_PC2)], tag="MET 105:18:42", mood="tense"),
    Beat("Meanwhile, flight controller John Aaron, along with Ken Mattingly, the astronaut left behind, worked out how to bring the frozen command module back to life. It had never been meant to restart from a full shutdown in flight. Every bit of battery power had to count.",
         [photo("s70-35368", z=(1.0, 1.12)), photo("S70-35139", p0=(0.6, 0.5), p1=(0.4, 0.5))]),

    # ------------------------------------------------------------ 7
    Beat("", [chapter_card(7, "Re-entry")], hold=4.2, mood="tense"),
    Beat("On April seventeenth, Earth filled the windows. Hours before re-entry, the crew let the damaged service module go.",
         [photo("as13-60-8588", z=(1.0, 1.35)), split(photo("as13-58-8464", z=(1.0, 1.3)), anim(apollo_stack("sm_jettison")))]),
    Beat("For the first time, they could see what had happened. An entire panel was missing from its side. The fuel cells were tilted. The high-gain antenna was damaged.",
         [photo("as13-59-8500", z=(1.05, 1.25)), photo("as13-58-8458", z=(1.1, 1.4))], mood="dread"),
    Beat("Next, they had to leave Aquarius behind. Pushing the two craft apart safely needed just the right air pressure in the tunnel between them. The calculation came from a team of University of Toronto engineers, led by Bernard Etkin.",
         [split(photo("AS13-59-8562", z=(1.0, 1.15)), anim(apollo_stack("lm_jettison")))]),
    Beat("The lifeboat that had kept them alive for four days drifted away, and burned up in the atmosphere.",
         [photo("AS13-59-8562", z=(1.15, 0.85))], pause=1.0),
    Beat("Then Odyssey hit the atmosphere. A normal re-entry meant about four minutes of radio silence, while the air around the capsule turned to fire. Apollo thirteen's shallow path stretched it to six. In Houston, controllers feared the heat shield had failed.",
         [split(photo("S70-17646", z=(1.0, 1.15)), anim(reentry()), w=1.4), sclip(330, z=(1.0, 1.05))], mood="dread"),
    Beat("", [sclip(690, z=(1.0, 1.08), gain=0.35)], hold=5.0),
    Beat("Then, on television screens around the world, three parachutes appeared over the Pacific.",
         [sclip(884, gain=0.3), photo("S70-35471", z=(1.0, 1.1))], mood="hope"),
    Beat("Odyssey splashed down southeast of American Samoa, just six and a half kilometres from the recovery ship, the USS Iwo Jima.",
         [sclip(1036, z=(1.0, 1.08)), photo("S70-35651", z=(1.0, 1.12))], lower=("South Pacific Ocean", "April 17, 1970")),
    Beat("An estimated forty million Americans watched it live. In Mission Control, the cigars came out.",
         [photo("S70-35145", z=(1.0, 1.12)), photo("S70-35145", z=(1.25, 1.4), p0=(0.55, 0.45))]),
    Beat("Lovell, Haise and Swigert stepped onto the deck of the Iwo Jima. Exhausted. Thinner. Alive.",
         [sclip(3164), sclip(3290, gain=0.25), photo("S70-35614", z=(1.0, 1.1))], pause=1.2),

    # ------------------------------------------------------------ 8
    Beat("", [chapter_card(8, "What Went Wrong")], hold=4.2, mood="calm"),
    Beat("Investigators traced the disaster back long before launch. The shelf holding oxygen tank two had originally been fitted to another spacecraft. While it was being removed, it was accidentally dropped about five centimetres. Nobody thought much of it.",
         [photo("S70-41984", z=(1.0, 1.12))]),
    Beat("Then, two weeks before launch, during a test at the pad, the tank wouldn't empty normally. So technicians switched on the heaters inside it, to boil the oxygen away.",
         [split(photo("S70-32990", z=(1.1, 1.0)), anim(tank_cutaway("heater")))]),
    Beat("Those heaters had safety switches, meant to cut out before the tank got hot. But the switches were made for twenty-eight volts. The ground equipment supplied sixty-five. The switches fused shut.",
         [photo("S70-40850", z=(1.0, 1.2)), stat_card("28 V → 65 V", "the switches fused shut")]),
    Beat("Inside the heater tube, temperatures may have reached five hundred and forty degrees Celsius. But the tank's gauge only read up to twenty-nine. The technician watching saw nothing unusual.",
         [stat_card("", "°C inside the heater tube", "The gauge only read up to 29 °C", count=(29, 540, "{:,.0f}"))]),
    Beat("The heat cooked the Teflon insulation on the wires inside the tank. And it flew that way, all the way to the Moon. When Swigert switched on the fans, the damaged wires shorted, the insulation caught fire in pure oxygen, and the tank burst.",
         [anim(tank_cutaway("stir"), w=1.3), photo("as13-59-8500", z=(1.0, 1.15))], mood="dread"),
    Beat("For the next flight, the tanks were redesigned. Wiring near them was sheathed in stainless steel, and a third oxygen tank was added, kept apart from the other two.",
         [photo("S71-16745", z=(1.0, 1.1), fit=True)], mood="calm"),

    # ------------------------------------------------------------ 9
    Beat("", [chapter_card(9, "A Successful Failure")], hold=4.2, mood="hope"),
    Beat("Apollo thirteen never landed on the Moon. Lovell called it a successful failure. Others have called it NASA's finest hour.",
         [photo("S70-35600", z=(1.0, 1.1)), photo("S70-15501", z=(1.0, 1.1))]),
    Beat("In February 1971, Apollo fourteen landed at Fra Mauro, the place Apollo thirteen had been aiming for.",
         [photo("as14-66-09293", z=(1.0, 1.12))]),
    Beat("None of the three Apollo thirteen astronauts ever flew in space again. Jack Swigert left NASA for politics, and was elected to the House of Representatives in 1982, but died of cancer before he could take his seat. He was fifty-one.",
         [photo("7008011", z=(1.0, 1.1)), photo("S70-15506", z=(1.0, 1.1))]),
    Beat("Jim Lovell retired from NASA and the Navy in 1973. He died in 2025, at the age of ninety-seven.",
         [photo("200907200098HQ", z=(1.0, 1.08))], pause=1.0),
    Beat("And the line everyone remembers, failure is not an option, was never said during the mission. It was written for the 1995 film. The real story didn't need it.",
         [photo("S70-35747", z=(1.0, 1.1))]),
    Beat("What saved Apollo thirteen wasn't a slogan. It was a room full of people who refused to guess, a crew that kept working in the cold, and a box made of cardboard and tape.",
         [photo("S70-35139", z=(1.0, 1.12)), photo("as13-62-8929", z=(1.0, 1.1))]),
    Beat("Three men left Earth to walk on the Moon. They came back with something rarer. Proof that when everything goes wrong, people can still find a way home.",
         [photo("as13-60-8588", z=(1.0, 1.4))], pause=2.0),
    Beat("", [title_card("APOLLO 13", "APRIL 11 – 17, 1970  ·  ARCHIVAL MEDIA: NASA")], hold=6.0),
]

if __name__ == "__main__" and "--meta" not in sys.argv:
    out = os.path.join(REPO, "videos", "doc01_apollo13.mp4")
    film = Film(beats, A, out)
    print(f"duration {film.total/60:.2f} min, {len(film.shots)} shots, {sum(len(b.text.split()) for b in beats)} words")
    work = "/tmp/claude-0/s/751400955196/scratchpad/doc01"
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
TITLE = "Apollo 13: The 87 Hours That Nearly Killed Three Astronauts"
HOOK = ("April 13, 1970. 330,000 km from Earth, an oxygen tank explodes aboard Apollo 13. "
        "This is the true story of how three astronauts and a room full of engineers improvised their way home: "
        "a lunar module turned lifeboat, a carbon-dioxide filter made of cardboard and tape, and a re-entry nobody was sure they'd survive.")
TAGS = ["apollo 13", "space history", "documentary", "nasa history", "jim lovell", "houston we have a problem",
        "moon mission", "space disaster", "history documentary", "survival story"]

def meta(film):
    import json
    def ts(s): s = int(s); return f"{s//60}:{s % 60:02d}"
    chapters = [("0:00", "Cold open")]
    for b in film.beats:
        if getattr(b, "chapter", None): chapters.append((ts(b.start), b.chapter))
    credits = json.load(open(os.path.join(HERE, "credits.json")))
    lines = [HOOK, "", "Chapters:"] + [f"{t} {name}" for t, name in chapters] + [
        "",
        "All photographs and film in this video are NASA archival media (public domain), "
        "courtesy of the NASA Image and Video Library. This channel is not affiliated with or endorsed by NASA.",
        "The animated scenes (labelled \"Animated reconstruction\" on screen) are our own illustrations, based on the mission and accident-investigation reports; they are not footage.",
        "Narration and the re-created radio readings use a synthetic voice; the words of the radio calls come from the mission's air-to-ground transcript.",
        "Main source: Wikipedia, 'Apollo 13', and NASA image captions.",
        "",
        "Archival film (NASA, 1970): " + "; ".join(sorted({credits[os.path.splitext(os.path.basename(sh.kw["path"]))[0]]["title"]
                                                         for b in film.beats for sh in b.shots if sh.kind == "clip"})) + ".",
        "Archival photographs (NASA IDs): " + ", ".join(sorted({sh.kw["key"] for b in film.beats for sh in b.shots if sh.kind == "photo"}
                                                              | {"as13-60-8588", "as13-60-8703"}, key=str.lower)) + ".",
        "",
        "#apollo13 #spacehistory #documentary",
    ]
    d = "\n".join(lines)
    assert len(d) < 5000, len(d)
    return {"title": TITLE, "description": d, "tags": TAGS, "duration_s": round(film.total, 1), "chapters": chapters}

CHAPTERS = {1: "The Thirteenth Apollo", 2: "A Routine Stir", 3: "We've Had a Problem", 4: "The Lifeboat", 5: "The Mailbox",
            6: "Cold, Dark and Thirsty", 7: "Re-entry", 8: "What Went Wrong", 9: "A Successful Failure"}
_i = 0
for _b in beats:                      # tag each chapter-card beat with its chapter name (for YouTube chapters)
    if not _b.text and _b.hold == 4.2 and _i < 9:
        _i += 1; _b.chapter = CHAPTERS[_i]

if __name__ == "__main__" and "--meta" in sys.argv:
    import json
    m = meta(Film(beats, A, "/dev/null"))
    json.dump(m, open(os.path.join(HERE, "meta.json"), "w"), indent=1, ensure_ascii=False)
    print(m["title"]); print(m["description"]); print(m["duration_s"])

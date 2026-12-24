# Series 02: In This World

**Rule:** In this world, every choice matters. (This series uses "In this world" instead of "In this town": the channel owner's own story idea.)
**Tone:** mystery and adventure, then emotional and hopeful. Cinematic: glitches, glowing light, dramatic skies, music that changes with each scene.
**Style:** Part 1 was blocky 3D (`engine/engine3d.py`). **From Part 2 on, the original flat 2D style** (`engine/engine.py`), because the 2D Shorts far outperformed it (see AUTOMATION.md section 3). Part 2 is `part2_2d.py`; its Alex, Ruler, lava and portal looks are the ones to reuse in Parts 3 and 4.
**Based on:** the channel owner's "In This World" storyboard (10 scenes), split into four parts. The game is never named, and no real game's logo or screens are shown.

## Cast (exact looks and voices in `cast.py`)
- **Alex, the narrator (voice am_puck).** An excited gamer who discovers what really matters. Black hoodie, messy black hair, dark trousers, white shoes.
- **The Guide (bm_fable, with echo).** A glowing blue figure with a simple smiling face. Calm and mysterious.
- **The Ruler (am_onyx, deep with echo).** Black armour, horns, glowing purple eyes. Wants to control the whole world.
- **Noah (am_liam).** Brown hair, tan jacket, blue jeans. Trapped in a cage; becomes Alex's friend.

## Part 1: "Just another game"
- Night, a dark bedroom. Alex finds an unknown game with one glowing Play button, and presses it. Glitch, white flash.
- He wakes up on a floating island in a purple sky, with the title "IN THIS WORLD". No players, no sound.
- A light falls from the sky and becomes the Guide: "Welcome, traveler. In this world, your choices matter… Choose wrong, and it breaks."
- **Cliffhanger:** the sky turns red, and giant purple eyes open in it: "Finally… a new player."

## Part 2: "Prove you're worthy"
- Opens: "In this world, every choice matters. And something had just found me."
- The Ruler rises in a red ruined kingdom: "Prove you're worthy." The only way forward is a bridge of blocks over lava.
- Alex runs; the blocks fall behind him. He barely makes it.
- He finds a fork: a glowing EXIT portal, a way home, and a dark red path.
- **Cliffhanger:** as he reaches for the portal, a voice from the dark: "Wait! Please… don't leave me here!"

## Part 3: "The choice"
- Opens: "In this world, every choice matters. And now I had to make one." One path led home; the other to Noah, in a cage.
- Noah has been stuck for days. Helping him might close the door home.
- Alex chooses the harder path: "Maybe getting out isn't the most important thing." The cage opens.
- The twist: freeing Noah breaks the world. Islands crumble, the Guide fades. "What have I done?"
- **Cliffhanger:** the Ruler towers over them in purple light: "You broke the rules. Now this world is mine."

## Part 4: "My purpose"
- Opens: "In this world, every choice matters. And mine had broken everything." Sunset; Noah tells him saving someone isn't wrong.
- Alex realises: "This world isn't about escaping. It's about making a difference."
- He faces the Ruler: "You don't get to decide what this world becomes."
- He gives up the EXIT portal to heal the world with the golden core: "If this is my world now… I'll protect it."
- Sunrise over a restored city, with Noah and the returned Guide: "In this world, I finally found my purpose."
- **Loop line:** "And I thought it was just another game." (flows back to Part 1's opening, "I thought it was just another game.")

## Titles (same opening phrase for all four)
- Part N: "In this world, every choice matters 🌍 | Part N #shorts"

## Rendering
- Part 1: the blocky `videos/s02_in_this_world_p1.mp4` (posted 22 Dec).
- Part 2: `python3 series/02_in_this_world/part2_2d.py` → `videos/s02_in_this_world_p2_2d.mp4` (2D; posted 24 Dec).
- **Parts 3 and 4: don't post the blocky pre-renders** (`s02_in_this_world_p3.mp4`, `p4.mp4`). On each part's day, write `part3_2d.py` / `part4_2d.py` in the same 2D style as `part2_2d.py`, with the same lines as the blocky `part3.py` / `part4.py` (Noah: `NOAH = dict(body="#c39a68", skin="#e8b98f", hair="#7a4b2a", hair_style="short", legs="#4a6fa5")`; the Guide: a glowing light-blue figure), the soft pad music (bpm 68) and the voices am_puck (Alex, speed 1.0), am_onyx deep+echo (Ruler), am_liam (Noah), bm_fable echo (Guide). Render to `videos/s02_in_this_world_pN_2d.mp4`, check frames, then upload with the title above.

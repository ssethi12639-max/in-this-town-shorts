# How a new video is made and posted

The channel posts **one video a day**, alternating between two kinds (the owner's choice, from 2026-12-21):
- **Documentary days:** a 15–20 minute long-form documentary (see "Long-form documentaries" at the end).
- **Shorts days:** the next "In This Town" Short, i.e. the next part of the current 4-part series (steps 1–8 below).

**Which day is which:** count the days from 2026-12-21 (in India time, the schedule's time zone). An even count (0, 2, 4…: 21, 23, 25 Dec…) is a documentary day; an odd count (22, 24, 26 Dec…) is a Shorts day. Every day before 2026-12-21 is a Shorts day. Comment replies (step 8) happen on every run either way.

So Shorts series now come out one part every other day. The rule "never mention parts inside the video" still holds.

## 1. Set up
```bash
./setup.sh
```

## 2. Write the next part of the current series
Shorts come out as **4-part series**, one part a day. When Part 4 of a series is posted, the next run starts a new series.

### Decide what to make
- Look at `uploads.json`. Find the latest series and the highest part of it that has been uploaded.
- **Parts 1–3 are posted:** make the next part of that series.
- **Part 4 is posted, or no series exists yet:** start a new series by planning all four parts first (see below), then make Part 1.
- **A series folder in `series/` has a `plan.md` but none of its parts are in `uploads.json`:** it was planned ahead. Use that plan and make its Part 1; don't plan a new one.
- **Pre-rendered parts:** if the series' `plan.md` says its parts are pre-rendered, and `videos/sNN_<slug>_pN.mp4` exists for the part due, don't rewrite or re-render it. Check it (step 4) and go straight to uploading (step 6), using the title written in `plan.md`. Series 02, *In This World*, is like this: all four parts are ready.

### Planning a new series (only on a Part 1 day)
Create `series/NN_<slug>/plan.md`, where NN is the next series number. It holds:
- **The rule:** one strange "In this town, …" rule. Check `uploads.json` and `series/` so it hasn't been used before.
- **The cast:** 1 main character and 2–3 others, each with a name, a one-line personality and exact colours: `body`, `skin`, `hair`, `hair_style` and `legs`. Put these in `series/NN_<slug>/cast.py` as dicts, and import them in every part so the characters look identical every day.
- **The four parts,** each outlined in 3–5 lines:
  - **Part 1:** the rule, the main character and the problem, ending on a strong cliffhanger.
  - **Part 2:** the problem gets bigger or a mystery deepens, ending on a cliffhanger.
  - **Part 3:** a twist that changes what we thought was going on, ending on the biggest cliffhanger.
  - **Part 4:** the payoff, a satisfying and emotional or funny resolution that answers everything set up earlier.
- **Tone:** vary it from series to series (emotional, funny, mystery, eerie-but-safe or wholesome).

Write the plan once, then **follow it** on later days. Small improvements are fine, but don't change the ending you set up.

### Writing a part
- **Suitable for everyone:** no gore, no sexual content, nothing hateful, and no real people, brands or existing characters.
- **Length:** 10–13 narrated lines, under 60 seconds once rendered (about 120–150 words).
- **Hook in the first 2 seconds:**
  - **Part 1:** open on the rule, shown happening straight away.
  - **Parts 2–4:** open with "In this town, [the rule, in a few words]." and a one-line recap of the last cliffhanger, then go straight into new events.
  - No intro, title card or fade from black.
- **Endings:**
  - **Parts 1–3:** end on a strong cliffhanger. The cliffhanger is the final narrated line, and the video ends right after it (pad 0.8–1.2 seconds).
  - **Part 4:** ends on the payoff, with a looping last line that flows back into the series' opening line where it fits naturally.
- **Never mention parts inside the video:** no "Part 2 tomorrow", "to be continued", "follow for part 2" or similar narration, and no "PART N OF 4" badge or any other on-screen part label. Don't pass `title=` to `build(...)`. The story should speak for itself.
- **Characters:** import `cast.py`, and reuse the series' settings and visual motifs so it all looks like one story.

## 3. Animate it (original 2D style)
**Decision of 24 Dec 2026 (the channel owner asked Claude to compare the two styles and keep the better one):** the four original flat-2D Shorts of Series 01 got about 1,000–1,400 views each on their first day (about 45–55% average view percentage), while the blocky-3D Part 1 of Series 02 had 6 views after two days. **So every Short from Series 02 Part 2 on uses the original flat 2D style in `engine/engine.py`**, like `series/01_lost_shadow/` and `series/02_in_this_world/part2_2d.py`: `Scene(...)` with `zoom=1.0`, `person(...)` characters, hand-drawn sets, captions, and the original soft pad music (`build(..., chords=[...], bpm=68)` with no `mood=`).
- **Narrator:** pick a Kokoro voice that fits the narrator, as Series 01 did (`af_heart` for a girl). Series 02 keeps `am_puck` for Alex (at normal speed) so his voice doesn't change mid-series. Other characters may use other voices and `fx`.
- **Re-check the decision every 4 Shorts:** compare first-day views (`get_data` fields `video`, `date`, `views`, `average_view_percentage`) and note the result here.
  - 28 Dec 2026 check: 2D Series 02 Part 2 got 206 first-day views (32% average view percentage) against 0 for the blocky Part 1 on its first day. Keep 2D. The current series is `series/03_blank_letter/` (starts 30 Dec).

### Blocky 3D style (retired 24 Dec 2026; kept for reference only)
- **The part file:** create `series/NN_<slug>/partN.py`. It adds the repo's `engine/` folder and its own series folder to `sys.path`, then runs `from engine import *`, `from engine3d import *` and `from cast import *`. Use `engine/example_3d.py` as the model.
- **The cast:** in `cast.py`, characters are dicts of `body`, `skin`, `hair`, `hair_style` (`short`, `long`, `bun`, `spiky`, `ponytail` or `bald`), plus optional `sleeves`, `hat`, `hat_col`, `glasses`, `backpack` and `collar` and `legs`, passed to `blocky(world, x, z, t, **CHAR, ...)`. Keep the colours identical across all four parts.
- **Each scene function:**
  1. `scene_bg(ctx, mood, t)`, where mood is `day`, `sunset`, `night`, `indoor` or `indoor_night` (use the indoor moods with `room(...)`, `bed`, `table` and `sofa` for interiors).
  2. Build a camera, `cam = lerp_cam((eye0, target0), (eye1, target1), t/S.dur)`, so the camera always moves a little: a slow push-in, pan or orbit. Never use a frozen shot.
  3. `w = world_for(mood, cam)`.
  4. Add the set: `baseplate`, `road`, `house`, `shop`, `tree`, `bush`, `fence`, `mailbox`, `lamp_post`, `block`, or `room` for interiors.
  5. Add the characters with `blocky(...)`.
  6. Add 2D extras with `tag3d` or `speech3d`, or a custom `w.after(fn)`.
  7. `w.render(ctx)`.
- **Wrap scenes with `Scene3D(...)`,** not `Scene`, so the 2D zoom is off.
- **Framing:** the camera target sits at about y 3–4.6 and the camera 7–22 units away. Use 7–9 for close-ups on one face and 16–22 for wide shots. Keep everyone inside x ±5 at 20 units away (±2 at 8 units), or they're cut off at the sides.
- **Acting:**
  - `expr`: happy, smile, laugh, sad, cry, worried, surprised, angry, closed or neutral.
  - `arms`: down, up, wave, out, spread, face, hold, or a (left, right) pair.
  - `walk=t` while walking, `talking=True` while that character speaks, `look=-1..1` to turn the head, and `lie=1` to lie down.
  - `extra=fn(world, R, Hm, b)` adds props in the character's own frame.
- **Narrator voice (blocky style only, retired):** the narrator was Kokoro voice `am_puck` (the energetic boy). Set `VOICE = "am_puck"` in `cast.py`, pass it as `build`'s `default_voice`, and use `speed=1.08` for a fast, punchy storyteller pace. Other characters' spoken lines may use other voices, but the narration is always `am_puck`.
- **Music (blocky style only, retired):** use `mood="upbeat"` with `bpm` 100–115 by default in every part. Only for a single tense moment or a sad payoff may a part use `"suspense"` (bpm 80–90) or `"emotional"` (bpm 70–80). The music has drums and bass and dips under the narration.
- **Rendering:**
  - Output goes to `videos/sNN_<slug>_pN.mp4`. For example, Part 2 of series 02 "rainbow_rule" is `videos/s02_rainbow_rule_p2.mp4`.
  - Render with `python3 series/NN_<slug>/partN.py`.
  - The script prints the duration in seconds. If it's 60 or more, shorten pauses or lines, or raise `speed` to 1.12 in `build(...)`, and render again.
- **Never imitate a real game, brand or channel:** no logos, game names, UI or trademarked characters. The look is our own blocky style.

## 4. Check it
- Pull 6–8 frames with ffmpeg and look at them.
- Make sure no character or caption is cut off at the edges and no speech bubble is off-screen. Fix any problems and render again.
- Confirm the video is 1080x1920 and shorter than 60 seconds:
```bash
ffprobe -v error -show_entries format=duration:stream=width,height -of csv=p=0 videos/sNN_<slug>_pN.mp4
```

## 5. Save it to GitHub
Commit the series folder (the plan, the cast and the part file) and the MP4 to `main`, then push.

## 6. Upload it
Use the Windsor.ai YouTube `upload_video` action with:
- **account:** `206826`
- **video_url:** `https://raw.githubusercontent.com/ssethi12639-max/in-this-town-shorts/main/videos/sNN_<slug>_pN.mp4`
- **privacy_status:** `public`
- **made_for_kids:** `false`
- **category_id:** `24` (Entertainment)
- **title:** under 70 characters, as "In this town, … | Part N" followed by `#shorts` (a series whose plan.md gives its own titles, such as Series 02's "In this world, …", uses those). All four parts start with the same "In this town, …" phrase so they're easy to find as a set.
- **description:** a 1–2 line hook; then, for Parts 2–4, a line reading "Part 1: <url>" with a link to each earlier part; then hashtags: `#inthistown #animation #storytime #shorts` plus 2–3 that fit the story
- **tags:** 6–10 relevant tags

### Link the previous part to this one
For Parts 2–4, after a successful upload, add a line "▶ Part N: <new url>" to the end of the previous part's description with `update_video_details`. Send the previous part's full existing description with the line added: it's stored in `uploads.json`. This lets viewers move forward through the series.

### Add it to the playlist
Right after a successful upload, including a queued video, add the new video to the channel's **IN THIS TOWN** playlist. Use the Windsor.ai YouTube `add_video_to_playlist` action with account `206826`, playlist_id `PLbaVQetPetT4` and the new video_id. If that fails, still record the upload, note the error in the summary, and try again next run. A video already in the playlist is not added twice.

## 7. Record it
- Add an entry to `uploads.json` with `n`, `series` (for example "01_lost_shadow"), `part` (1–4), `slug`, `title`, `description`, `premise` (one line), `video_id`, `url`, `date` and `in_playlist` (true or false).
- Commit and push.

## 8. Reply to comments (every run, even when no new video is made)
1. **Get new comments:** use the Windsor.ai YouTube connector with `get_data` and these fields: `comment_id`, `comment_video_id`, `comment_author`, `comment_text` and `comment_published_at`. Use `date_preset` `last_7dT`.
2. **Skip comments already handled:** any `comment_id` listed in `replied_comments.json` has been dealt with.
3. **Reply to each remaining comment once** with the `reply_to_comment` action, at most 20 replies per run. Each reply costs 50 units of YouTube's daily API quota.
   - Keep replies short, warm and specific to what the person said, written as the channel's own voice. Vary the wording, with no copy-pasted replies, and use at most one emoji.
   - When someone suggests a rule or story idea, thank them, and you can say you might use it. Never promise a date.
   - Ask a light question back now and then, such as "What would your number be?", to keep the conversation going.
4. **Don't reply** to spam, links, self-promotion, hateful or sexual comments, comments that share personal information, or comments in a language you can't reply to well. Record them as `"skipped"` and leave them alone: no moderation or deletion, which is for the channel owner to decide.
5. **Never** ask for subscribes, likes or follows in exchange for anything. Never claim to be a person, and never make up facts about the channel owner.
6. **Record every comment handled:** add `{"comment_id", "video_id", "action": "replied" | "skipped", "date"}` to `replied_comments.json`, then commit and push.

## Daily upload limit
Windsor.ai's free plan allows **one YouTube upload per day**, resetting at midnight Pacific time. On each run:
- **A video in `uploads.json` has `"video_id": null`, is not marked `"skipped": true`, and has no `"scheduled"` date later than today:** upload the oldest one, using its stored title, description and tags. Make no new video that run. Never upload an entry marked `"skipped": true`, and never upload an entry before its `"scheduled"` date.
- **Every video due has been posted:** make and upload today's video (a Short or a documentary, by the day rule at the top).

## If something fails
- **The upload fails** (connection, quota or authorization): still commit the video. Add it to `uploads.json` with `"video_id": null` and the error, and push. The next run retries videos that have a null `video_id` (and aren't skipped) before making a new one.
- **Never upload the same video twice.** Check `uploads.json` first.

---

# Long-form documentaries (documentary days)

Realistic, 15–20 minute documentaries in the style of the big "true story" channels: real archival photos and film, slow camera moves, chapter cards, maps and big-number cards, a deep narrator and a quiet cinematic score. The engine is `engine/docu.py`; `docs/01_apollo13/` is the model to copy.

## Topics
Rotate through the owner's three themes, one after another, never the same theme twice in a row:
1. **History mysteries** (e.g. the Roanoke colony, the Dyatlov Pass incident, the Mary Celeste, Amelia Earhart's disappearance).
2. **Space and science** (e.g. Apollo 13, Voyager's Golden Record, the Challenger investigation, Hubble's flawed mirror).
3. **Survival stories** (e.g. Shackleton's Endurance, the Andes flight disaster told respectfully, the Chilean miners).

Pick a topic that has **enough public-domain or freely licensed media** (check before writing). Never repeat a topic in `uploads.json`. Treat tragedies with respect: no gore, no graphic descriptions, no sensationalising deaths.

## 1. Research and fact-check
- Read the topic's Wikipedia article (`https://en.wikipedia.org/w/index.php?title=<Title>&action=raw`) and save it to the scratchpad. Use it plus the archive captions as the main sources.
- **Every claim in the script must be in your sources.** Don't invent dialogue, numbers or feelings. Quotes must be verbatim and attributed. If two sources disagree, use the safer wording ("about", "an estimated").
- Point out popular myths when the sources do (e.g. "Failure is not an option" was written for the 1995 film).

## 2. Get the media (public domain or free licences only)
Use `engine/archive.py` (it writes `docs/NN_<slug>/credits.json`):
- `nasa_search` / `nasa_fetch` for NASA images and video (images-api.nasa.gov);
- `commons_fetch` for Wikimedia Commons files, which it accepts only under Public domain, CC0, CC BY or CC BY-SA (it records the author and licence for the credits);
- the US National Archives catalog (catalog.archives.gov) for government film and photos.
Put files in `docs/NN_<slug>/assets/` (git-ignored, they're large). Aim for 40–60 photos and 2–4 films.

**Never use** footage or stills from other YouTubers, TV news channels, films, TV shows or stock sites, and skip archive clips that show a TV network's logo or caption (for example a "CBS NEWS" bug). Don't use the NASA logo as a graphic or imply NASA (or anyone else) endorses the channel.

Check films before using them: make contact sheets (one frame every 5–40 s) and choose clean stretches, avoiding colour bars, black frames, tape glitches and burned-in network captions. If a film is pillarboxed, use the clip's `crop=`.

## 3. Write the script (`docs/NN_<slug>/script.py`)
- **Length:** 2,100–2,700 narrated words, giving 15–19 minutes with the narrator at speed 0.92. **But YouTube rejects uploads over 15 minutes from channels that aren't phone-verified**, and both 15+ minute documentaries (Apollo 13, 1KTc04MktGU; Endurance, d7Ts3LR0gps) came out "Video unavailable" on 24 Dec 2026, although the upload call reported success. Before each documentary, check whether long videos work: `curl -s -o /dev/null -w '%{http_code}' 'https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=d7Ts3LR0gps'`. If it returns 404, the channel is still unverified: keep the documentary to **14:30 or less** (about 1,700–1,850 words). Once it returns 200 (or the channel owner says the channel is verified), go back to 15–19 minutes. After any upload, check the new video with the same oEmbed URL a few minutes later, and if it's 404, report it instead of calling it posted. While the channel is unverified, the two long documentaries already made can be published as short cuts the way `docs/02_endurance/script_short.py` does it (drop beats, keep every chapter, re-run `--meta`): Endurance went up that way on 25 Dec 2026. Apollo 13 went up the same way on 27 Dec 2026 (`docs/01_apollo13/script_short.py`). Documentary 03 (Amelia Earhart, a history mystery, 13:00) went up on 29 Dec 2026. Documentary 04 (Voyager 1, space and science, 13:31, animations in `engine/docu_space.py`) went up on 31 Dec 2026. Documentary 05 (Mir 1997, a survival story, 12:44, animations in `engine/docu_mir.py`; NASA media only because Commons was rate-limited) went up on 2 Jan 2027. **The next documentary (4 Jan 2027) is a history mystery**, then space and science; keep each to 14:30 or less while the channel is unverified.
- **Wikimedia rate limits:** the Commons API and thumbnail server often answer 429 from this network, and after many retries they refuse under their robot policy. What worked on 29 Dec: read licences from each file page's raw wikitext (`commons.wikimedia.org/w/index.php?title=File:NAME&action=raw`, accept only PD-*, CC0, CC BY or CC BY-SA templates; "Flickr-no known copyright restrictions" alone is not enough), take file names from the Wikipedia article's own wikitext, and download originals from `upload.wikimedia.org/wikipedia/commons/H/HH/NAME` (H = md5 of the underscored name) with a few seconds between files. Stop when it says robot policy. Prefer NASA-heavy topics on days Commons is throttled. The National Archives catalog API needs a key (it returns the web page), so it isn't usable.
- **Structure:** a cold open (about 1 minute) that drops the viewer into the most dramatic moment, then the title card, then 7–10 chapters (`chapter_card`), and an ending that answers the opening and ties back to it.
- **Each `Beat`** is a paragraph of narration with 1–2 shots (`photo`, `clip`, `split`, `anim`, `stat_card`, `quote_card`, `list_card`, `trajectory` or a custom `draw`). Change the picture every 4–10 seconds; use `lower=` for places and dates, `tag=` for clocks and timestamps, `mood=` (calm, tense, dread, hope) for the score, and a few silent beats (`hold=`) where the archival sound carries the moment (`clip(..., gain=0.3–0.6)`).
- **Voice:** the narrator is the deep voice in `docu.NARRATOR` (am_fenrir, speed 0.92, pitched down a little). Real people's recorded words may be re-created with `quote=` only if they're verbatim from a transcript, and the card must say "re-created reading".
- **Our own animations, side by side with the archive (the owner's request).** Every documentary mixes in 10–16 animated reconstructions made with `engine/docu_anim.py`:
  - **Split screen:** `split(photo(...) or clip(...), anim(...))` puts the real archive on the left and our animation on the right. Each half is labelled "ARCHIVE" or "ANIMATED RECONSTRUCTION", and the credit line names both. Use this for the key moments: the event itself, how a machine worked, what went wrong.
  - **Full screen:** `anim(...)` for explanations that need the whole frame.
  - **Building blocks:** a tiny 3D renderer (`Part`, `frustum`, `box`, `disc`, `render`, `fit_view`) for vehicles, ships, buildings and capsules; 2D helpers (`space_bg`, `caption`, `puff`) for cutaways, meters and maps. `apollo_stack`, `tank_cutaway`, `co2_mailbox`, `reentry` and `ship_systems` are examples to copy. Write new scene functions for each topic (for example a ship in pack ice, a cutaway of a mine, a map of a route), drawing inside `docu.VW x docu.VH` so they work in both full and split layouts.
  - Animations must show only what the sources say happened (no invented details). The description says they are illustrations, not footage.
- Check stills with `--stills t1,t2,…` (include every split and animation) and fix framing or bad frames before the full render.

## 4. Render and check
- `python3 docs/NN_<slug>/script.py` renders 1920x1080 at 24 fps in 4 parallel parts and encodes to **under 92 MB** (GitHub refuses files over 100 MB, and so does the upload action). It takes about 40–60 minutes.
- Pull 8–10 frames with ffmpeg and look at them. Confirm the duration is 15–20 minutes and the size is under 95 MB.
- `python3 docs/NN_<slug>/script.py --meta` writes `meta.json`: the title, a description with YouTube chapter timestamps and the credits, and tags. Make a 1280x720 `thumbnail.jpg` (see `docs/01_apollo13/thumbnail.py`).

## 5. Host the file on a temporary branch
GitHub releases are not available to the cloud session, and `main` must stay small, so each documentary goes on its own branch:
```bash
cd /home/user/in-this-town-shorts
B=doc-video-NN
git worktree add --orphan -b $B /tmp/$B 2>/dev/null || (git worktree add --detach /tmp/$B && cd /tmp/$B && git checkout --orphan $B && git rm -rqf .)
mkdir -p /tmp/$B/videos && cp videos/docNN_<slug>.mp4 /tmp/$B/videos/
cd /tmp/$B && git add videos && git commit -qm "Documentary NN video (temporary hosting)" && git -c push.negotiate=true push -u origin $B
```
The video's URL is `https://raw.githubusercontent.com/ssethi12639-max/in-this-town-shorts/doc-video-NN/videos/docNN_<slug>.mp4`. Check that it returns 200 before uploading. **Never commit the MP4 to `main`** (`videos/doc*.mp4` is git-ignored there).

## 6. Upload
Use Windsor.ai's YouTube `upload_video` with account `206826`, the raw URL, `privacy_status` `public`, `made_for_kids` false, `category_id` `27` (Education), and the title, description and tags from `meta.json`. Titles are under 70 characters, factual, with a strong hook ("Apollo 13: The 87 Hours That Nearly Killed Three Astronauts"), with no "#shorts" and no part numbers. Documentaries are **not** added to the IN THIS TOWN playlist.

**Don't call `update_video_thumbnail` in unattended (scheduled) runs:** in this session it needs an approval prompt, and an unanswered prompt stalls the run. Keep `thumbnail.jpg` committed in `docs/NN_<slug>/`, record `"thumbnail_set": false`, and tell the user they can set it in YouTube Studio (or ask Claude to set it while they're watching).

After a successful upload, try to delete the branch once: `git push origin --delete doc-video-NN` (and `git worktree remove /tmp/doc-video-NN`). **The session's git proxy refuses branch deletion (HTTP 403, a policy denial): don't retry it or work around it.** Record `"branch_deleted": false` and tell the user they can delete the `doc-video-NN` branches on GitHub (Branches page) once the video is live.

## 7. Record it
Add an entry to `uploads.json` with `"type": "documentary"`, `n`, `doc` (for example "01_apollo13"), `title`, `description`, `tags`, `video_id`, `url`, `date`, `duration_s` and `branch_deleted` (true/false). Commit the `docs/NN_<slug>/` folder (script, credits.json, meta.json, thumbnail) to `main` and push.

## Ready-made documentaries
A documentary may be prepared ahead: its `uploads.json` entry then has `"video_id": null`, a `"scheduled"` date and a `"video_url"` on its branch. On that date, check the URL returns 200 and upload it with the stored text; don't make a new one.

# How a new Short is made and posted

A scheduled run follows these steps to post one new "In This Town" Short: the next part of the current 4-part series.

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

## 3. Animate it (blocky 3D style)
**From Series 02 onward, every part uses the blocky 3D style in `engine/engine3d.py`.** These are original chunky block characters and simple 3D sets with a moving camera. Series 01, *The Lost Shadow*, finishes in the original flat 2D style so it stays consistent.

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
- **Narrator voice (chosen by the channel owner):** from Series 02 on, the narrator is Kokoro voice `am_puck` (the energetic boy). Set `VOICE = "am_puck"` in `cast.py`, pass it as `build`'s `default_voice`, and use `speed=1.08` for a fast, punchy storyteller pace. Other characters' spoken lines may use other voices, but the narration is always `am_puck`.
- **Music (chosen by the channel owner):** use `mood="upbeat"` with `bpm` 100–115 by default in every part. Only for a single tense moment or a sad payoff may a part use `"suspense"` (bpm 80–90) or `"emotional"` (bpm 70–80). The music has drums and bass and dips under the narration.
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
- **A video in `uploads.json` has `"video_id": null` and is not marked `"skipped": true`:** upload the oldest one, using its stored title, description and tags. Make no new video that run. Never upload an entry marked `"skipped": true`.
- **Every video has been posted:** make and upload a new one, following steps 1–7.

## If something fails
- **The upload fails** (connection, quota or authorization): still commit the video. Add it to `uploads.json` with `"video_id": null` and the error, and push. The next run retries videos that have a null `video_id` (and aren't skipped) before making a new one.
- **Never upload the same video twice.** Check `uploads.json` first.

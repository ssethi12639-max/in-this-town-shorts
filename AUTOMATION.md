# How a new Short is made and posted

A scheduled run follows these steps to post one new "In This Town" Short.

## 1. Set up
```bash
./setup.sh
```

## 2. Write a new story
- **Original and in the series format:** it opens with "In this town, …" and a single strange rule, then tells a short personal story that ends on a twist or an emotional payoff.
- **Check it's new:** read `uploads.json` and the existing `stories/s*.py` files, and use a rule or premise that hasn't been done yet.
- **Mix the tone across runs:** emotional, funny, eerie-but-safe or wholesome.
- **Keep it suitable for everyone:** no gore, no sexual content, nothing hateful, and no real people, brands or existing characters.
- **Length:** 10–13 narrated lines, under 60 seconds once rendered (about 120–150 words).

## 3. Animate it
- Create `stories/sNN_<slug>.py` by copying the structure of an existing story file. NN is the next number.
- Use the drawing helpers in `engine/engine.py`: `person`, `tag`, `speech`, `town`, `room`, `hill`, `sky`, `sun`, `moon`, `stars`, `heart` and the rest.
- Give each scene its own visuals that match the line, and animate the story's key moment, the way the counters and shrinking work in earlier stories.
- Output goes to `videos/NN_<slug>.mp4`. Render with:
```bash
python3 stories/sNN_<slug>.py
```
The script prints the duration in seconds. If it's 60 or more, shorten pauses or lines, or pass `speed=1.08` to `build(...)`, and render again.

## 4. Check it
- Pull 6–8 frames with ffmpeg and look at them.
- Make sure no character or caption is cut off at the edges and no speech bubble is off-screen. Fix any problems and render again.
- Confirm the video is 1080x1920 and shorter than 60 seconds:
```bash
ffprobe -v error -show_entries format=duration:stream=width,height -of csv=p=0 videos/NN_<slug>.mp4
```

## 5. Save it to GitHub
Commit the story file and the MP4 to `main`, then push.

## 6. Upload it
Use the Windsor.ai YouTube `upload_video` action with:
- **account:** `206826`
- **video_url:** `https://raw.githubusercontent.com/ssethi12639-max/in-this-town-shorts/main/videos/NN_<slug>.mp4`
- **privacy_status:** `public`
- **made_for_kids:** `false`
- **category_id:** `24` (Entertainment)
- **title:** under 70 characters, starting "In this town, …" and ending with `#shorts`
- **description:** a 1–2 line hook, then hashtags: `#inthistown #animation #storytime #shorts` plus 2–3 that fit the story
- **tags:** 6–10 relevant tags

## 7. Record it
- Add an entry to `uploads.json` with `n`, `slug`, `title`, `premise` (one line), `video_id`, `url` and `date`.
- Commit and push.

## Daily upload limit
Windsor.ai's free plan allows **one YouTube upload per day**, resetting at midnight Pacific time. On each run:
- **A video in `uploads.json` has `"video_id": null`:** upload the oldest one, using its stored title, description and tags. Make no new video that run.
- **Every video has been posted:** make and upload a new one, following steps 1–7.

## If something fails
- **The upload fails** (connection, quota or authorization): still commit the video. Add it to `uploads.json` with `"video_id": null` and the error, and push. The next run retries videos that have a null `video_id` before making a new one.
- **Never upload the same video twice.** Check `uploads.json` first.

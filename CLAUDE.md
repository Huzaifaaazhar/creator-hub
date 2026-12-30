# Creator Hub: working rules

## Every new reel the user sends
1. Pick a short snake_case name and make `media/<video>/`. Copy the raw clips there as `1.mp4`, `2.mp4`, ... in recording order.
2. Write the edit as `media/<video>/build_<video>.py` (with `--preview`). Scratch, fonts, sources and transcripts go in `media/<video>/work/`.
3. Render the final cut to `media/upload_ready/4k/<video>_reel_4k.mp4` (2160x3840), with `<video>_caption.txt` next to it.
4. Send the final 4K video and the caption in the chat as well.
5. Commit the build script. Footage, renders and `work/` are ignored by git (see `.gitignore`).

## Edit style
- Clip 1 keeps its camera-to-face start uncut. Trim every clip before the eyes or hand go to the phone's stop button.
- Remove retakes and false starts; keep the best take.
- Montserrat Bold with shadows and bright colours, never a background behind text, unless the user names another style.
- Headlines above the head, captions just below the chin, never over the face.
- For news, search online, check the facts, and show real images and article cutouts with credit.

## With every reel
- A short, curiosity-led Instagram caption that does not copy the speech.
- 15 keywords (2-5 words each, broad and niche, at least 3 trend/format terms), searched online. The user is in Karachi, Pakistan.

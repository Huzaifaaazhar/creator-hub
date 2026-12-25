# Instagram Carousels: playbook, tools, workflow

**Claude: read this whole file first whenever the task is an Instagram carousel.** It is the single source for what to do, which skills/tools exist, and how to build and ship. Update it when something proves wrong. Research done 2026-12-16; most numbers come from marketing blogs, so confidence is marked per item.

Nothing is posted by Claude. There is no Instagram upload tool. The user posts the finished files.

---

## 0. Visual style (the user's standing preference, overrides section 6 where they differ)

The user rejected flat text-on-colour and pure abstract-geometry slides as "too dull" and gave screenshots of the look they want (premium AI-news carousels). Reproduce the style, not the other creator's branding.

What the references have in common:
- **Cover**: big editorial serif headline on top (roman + italic accent), one surreal glossy 3D hero in the middle (a hand lifting a chrome cloche over a glossy app-icon tile; a hand holding a compact with a logo and a script "We are Back"), chromatic rim light, film grain, sparkles, a small label bottom-left with an arrow button bottom-right, `1/N` counter pill top-right.
- **Inside slides**: hero on top (glossy 3D spheres, app-icon tiles on a pastel gradient, a sketch next to the UI built from it), then a very heavy tight sans headline (3 lines max) with one coloured phrase (green, cyan), one grey subhead line, a `Swipe for ... ->` row, a thin rule and a footer `Nº 423 · @handle · 1/7`. A date sits top-right; a huge faded wordmark can sit across the top.
- **Widgets, logos, 3D art are all welcome**: app UI mockups, icon tiles, brand logos for news topics, glossy objects.
- Colour: dark base, one or two saturated glows (blue/orange, teal, pastel mesh), cream type, one accent per slide.

Rules to apply:
1. Every slide gets a hero: a 3D object or a widget mockup, never just text.
2. 6 slides max per carousel. Two carousels in one ask means two different palettes and topics.
3. Headlines: 2 lines, ~100px heavy grotesk, `letter-spacing -.045em`, one highlighted phrase. Cover can be serif.
4. Text never under 32px. Keep widget copy short; use real placeholders (`[N]`) instead of invented numbers.
5. Deliver in chat with the exact caption + 15 search keywords. From carousel K onward: **no hashtags**; the caption ends with a bracketed keyword list like `[llm, chatgpt, claude, aiexplained, machinelearning]`, and **every slide is animated** (see rule 9).
6. Build with `media/carousels/build_carousels_3d.py`: three.js renders the 3D (`3d/scene.js`: kinds `tile`, `sphere`, `cube`, `text`, `glyph`, `torus`; glyphs circle/quarter/square/half/triangle/spark/bookmark/check), HTML/CSS lays out the widgets, headless Chromium screenshots 1080x1350. Setup: `cd media/carousels && npm i three opentype.js`. Flatten overlapping font contours first (fontTools `removeOverlaps`) or letters look notched.
7. Real brand logos on every slide that names a tool or company: `simple-icons` npm; OpenAI from `@lobehub/icons-static-svg` (simple-icons dropped it; Slack and Adobe are missing from both, so skip them). Never redraw a logo from memory.
8. Every new carousel differs from the previous ones in design AND colour (background type, palette, hero object, type pairing). Dark glossy 3D (A, B) is one look; C is cream paper + ink + green with a matte voxel robot (`build_carousel_c.py`). D is an acid-yellow poster with a white dot-grid panel, piano-black/chrome 3D and a wide display face (`build_carousel_d.py`). No date and no issue number (`Nº`) on any carousel from D onward. Unused looks from the references: black + orange construction-brutalist, white split compare cards, peach numbered UI step grid.

9. **Animation (user rule from carousel K onward).** Each slide is a looping MP4 (1080x1350, 24 fps, 4 s seamless loop, H.264 `yuv420p`, `+faststart`) plus a PNG still. Build the slide as HTML with a deterministic `window.seek(t)` timeline (floating 3D sprites, drifting bubbles, sheen sweeps, typing text, filling bars, staggered reveals that fade out at the end of the loop), capture frames with Playwright, encode with ffmpeg. Reference: `media/carousels/build_carousel_k.py`.

Palettes used so far: D `#FFE600` yellow + ink `#0A0A0A` + off-white `#FAFAF5`; C `#EFE8D8` paper + ink `#10140F` + green `#0E8F50` + marker yellow `#FFD84A`; A `#070A1E` navy + blue `#2E5BFF` + orange `#FF7A3D` + lime `#C6F000`; B `#12051F` plum + magenta `#FF2D87` + cyan `#22E5D3` + tangerine `#FF8A1F`.

---

## 1. Context to assume

- Niche: AI, taught by someone working in the industry. Audience is people eager to learn AI. Based in Karachi, Pakistan; spoken content is Hinglish/Roman Urdu with English tech terms.
- The repo already holds transcripts of past reels at `media/<video>/work/words.json` (ai_terms, ai_projects, interview_prep, ai_job_eater, resume_mistakes, how_to_prompt, ...). Those are ready raw material for carousels via `/ig-repurpose`.
- Latest brand tokens (used on the ai_reality_check reel): ink `#1B1B26`, gold `#C9A24B`, font Alfa Slab One (`media/ai_reality_check/work/fonts/AlfaSlabOne.ttf`). Reuse for carousels unless the user says otherwise.
- Standing preferences from reels (see memory): be quick, no filler, caption must not just copy the speech, text never over the face. Apply the same taste here.

## 2. Hard facts (platform and format)

| Item | Value | Confidence |
|---|---|---|
| Max slides | 20 (photos and videos mixed) | High, [MacRumors](https://www.macrumors.com/2024/08/08/instagram-20-photos-carousel-posts/) |
| Upload size | 1080x1350 (4:5) PNG or JPEG. App also accepts 3:4 (1080x1440); schedulers using Meta's API cap at 4:5 | Medium, blogs disagree, [Krumzi](https://www.krumzi.com/blog/instagram-carousel-size-guide) / [Buffer](https://buffer.com/resources/instagram-grid/) |
| Profile grid tile | Now 3:4. A 4:5 slide loses about 33px per side (1350 x 3/4 = 1012px visible width) | Medium |
| One shape | Slide 1 sets the ratio for the whole carousel | Medium |
| Hashtags | Capped at 5 per post (Dec 2025); Mosseri: few specific tags beat long generic lists | High, [Social Media Today](https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/) |
| Per-slide captions | Reported June 2026: a separate caption per slide, up to 20 | Low, single source ([Dataconomy](https://dataconomy.com/2026/06/19/instagram-adds-unique-captions-carousel-slides/)); check in the app |
| Music | Photo-only carousels get a 5-90 s track shown above the post; added at the last step | Medium (2023 launch), [TechCrunch](https://techcrunch.com/2023/08/11/instagram-will-now-let-you-add-music-to-photo-carousels/) |
| Google indexing | Public posts from Business and Creator accounts are indexed since July 2025 (captions, alt text, hashtags). Settings > Privacy > Search engine indexing must be on | Medium, [Metricool](https://metricool.com/instagram-indexing-on-google/) |
| Ranking signals | Mosseri names watch time, likes per reach and sends per reach. Sends reach non-followers best. Saves are called the key carousel signal by many blogs, not by Instagram | High for the three, low for saves, [Buffer](https://buffer.com/resources//instagram-algorithms/) |
| Second chance | A carousel scrolled past can be shown again starting at slide 2 or 3, so every slide must stand alone | Medium (Mosseri comment), [Pulse](https://www.pulse-advertising.com/?p=18822), [Social Media Today](https://www.socialmediatoday.com/news/ig-chief-recommends-posting-carousels-to-improve-reach/730232/) |
| Benchmarks | Save rate 3-8% "good", carousel engagement 1-3.7%. Sources conflict, none are Instagram's own. Compare against your own Insights only | Low |
| Best time (Pakistan) | No real Pakistan study found. Folk advice: weekday 8-11pm, weekend 9am-12pm PKT. Test and read Insights | Low |

## 3. When a carousel, when not

Carousel: the idea has **sequence and gets re-read**: steps, a framework, a list, a before/after, a roadmap, a cheat sheet, a checklist, a myth-vs-reality. Reel: motion, face, a payoff that must be seen. One single claim: neither, make a Reel (`/ig-reel`).

## 4. What to cover: formats that suit this niche

Reference-style formats earn saves; contrarian and "reality" formats earn sends.

1. **Roadmap / how to become X**: "AI engineer roadmap, 6 steps."
2. **Cheat sheet**: AI terms in plain words (LLM, RAG, fine-tuning, agents, tokens), one term per slide.
3. **Prompt pack / template**: copy-ready prompts with the result shown.
4. **Tool stack**: "5 tools I use daily" with what each replaces.
5. **Myth vs reality**: "AI will take your job: what is actually happening."
6. **Mistakes list**: resume mistakes, interview mistakes, beginner project mistakes.
7. **Interview questions**: question on the slide, one-line answer under it.
8. **Project ideas**: idea, stack, what a recruiter sees.
9. **Before / after**: bad prompt vs good prompt, weak CV line vs strong one.
10. **Case / story**: one real moment, told in 6-8 slides (outcome first, method second).
11. **News breakdown**: what happened, why it matters, what to do. Needs a real source slide.
12. **Weekly recap**: three things in AI this week.
13. **Beginner explainers**: "Explain X in 7 slides, no jargon."

Pick one idea per carousel. If the topic needs two, make two.

## 5. Structure (from the `ig-carousel` skill, confirmed by research)

6 to 10 slides. Under 5 the swipe never starts; near 20 nobody finishes. No authoritative optimum exists, so default to 7-9.

```
1      COVER     hook, 6 words or fewer, + one promise line
2      STAKE     why it matters now, one sentence (also a second cover)
3..N   ONE IDEA per slide: headline 3-7 words + at most 25 words
N+1    RECAP     the whole thing as a list (the screenshot / send slide)
LAST   CTA       exactly one action: save, send, comment a keyword, or follow
```

**Cover hook formulas** (pick one, keep it specific):
- Number + outcome: "7 AI skills that get interviews"
- Contrarian: "Stop learning prompts. Learn this."
- Partial reveal: result stated, method withheld ("Slide 2 has the one change")
- Reality check: "The AI job market in 5 slides"
- Mistake: "5 mistakes killing your AI resume"
- Time/cost: "Build a chatbot in 30 minutes, free"
- Identity: "If you are a student starting AI in 2026"

Curiosity, specificity and contrast are the three triggers. Never promise what the slides do not deliver: filler slides are where readers drop.

**Retention tricks**: number the slides (3/8); end each slide on an open loop or a visual that bleeds to the right; put a small "swipe" arrow on the cover and slide 2 only; tease slide N+1's payoff on slide N.

## 6. Design rules

- Canvas 1080x1350. Keep everything important inside the middle 1012px and 120px away from every edge.
- One accent colour plus ink and paper. Same grid, same fonts, same positions on every slide. Consistency reads as a series and helps recognition.
- Contrast first: dark on light or light on dark, nothing busy behind text. Check it in a thumbnail.
- Type: cover headline 110-160px, slide headline 72-96px, body 40-48px, nothing under 32px. It is read on a phone at a third of its size.
- No slide is a paragraph. Over 25 words: split it.
- Handle small in a bottom corner of every slide; screenshots travel without you.
- Faces: if a photo of the creator is used, text goes above the head or below the chin, never over the face.
- Each slide gets one visual idea: a number, a diagram, a screenshot, a before/after. Real screenshots (papers, tool UIs, chats) beat stock art for a tech audience.
- Cover test before approval: shrink to about 300px wide. If the headline cannot be read, it is too small or too long.

Common mistakes: tiny text, low contrast, walls of text, inconsistent templates, cover that needs context, CTA on every slide, 15+ slides, no recap.

## 7. Caption and SEO

Job B of `/ig-caption`: the cover used its six words, so the caption does real work.

- **Line 1**: the keyword plus the hook, readable before the "... more" cut. Do not copy slide text. Do not copy the speech of a related reel.
- Body: 2-4 short lines of context or a counterpoint. End with **one** ask (save, send to a friend who ..., or comment KEYWORD).
- Hashtags: 3-5 specific ones (cap is 5). They aid search, not reach.
- **On-slide text is indexed**: put the target keyword in the cover and in at least two slide headlines, naturally.
- **Alt text**: write it by hand for every slide (cover at minimum). Describe the slide plainly, work the keyword in once, no stuffing.
- Keyword research: Instagram search-bar autocomplete, plus `WebSearch` for what people in Pakistan and the wider audience search. Use 2-5 word phrases, mix broad (AI roadmap) and niche (AI engineer jobs Pakistan).
- Language: put searchable terms in English; Roman Urdu is fine for the supporting lines. Confirm with the user per carousel.
- Run copy through `/ig-human` (removes machine-sounding patterns: em dashes, slop words).

## 8. Distribution tactics (platform-wide)

Researched items are marked; the rest is standard practice, not verified here.

- Design for **sends**: slide 2 and the recap should be something a friend would want (researched).
- Add the **recap slide** as the screenshot slide (researched).
- Comment-keyword CTA with a DM delivery (`/ig-dm` covers the wording). Use only if there is something real to deliver.
- Reply to early comments within the first hour (`/ig-reply`); comment on peers' posts before posting (`/ig-comment`).
- Share the carousel to Stories with a prompt (`/ig-story`) and turn the strongest slide into a Reel or the reverse (`/ig-repurpose`).
- Collab posts with another creator, pinning the best carousel to the profile, and posting on a steady schedule (`/ig-plan`) are general features, not researched here.
- Post-mortem after 48 h: save rate (saves / reach), send rate (sends / reach), follows from post, and which slide people stopped at. `/ig-audit` structures it.

## 9. Production workflow

1. **Brief**: topic, one goal (save, send, follow, comment), audience, source material (a reel transcript, a doc, a link). Pick a format from section 4.
2. **Copy**: run `/ig-carousel`. Output is the numbered slide-by-slide list, then the caption. Show it. Build after the user approves, unless they said to just build.
3. **Polish**: `/ig-human` on slide copy and caption. Lint the caption (command in section 11).
4. **Build** the slides as one HTML file (one `<section>` per slide, 1080x1350, brand tokens as CSS variables).
5. **Render** each slide to PNG with headless Chrome. Tested on this PC, gives an exact 1080x1350 image:
   ```
   "C:/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1080,1350 --screenshot=<out>.png file:///<path>/slide-1.html
   ```
   Show one slide per page (for example `slide-N.html` or a `#N` hash that hides the others). Pillow (in the repo venv) is the fallback for pure text-on-colour slides, as the reel build scripts do.
6. **QA** (all must hold): cover readable at 300px, 1080x1350 exact, nothing within 120px of an edge, min font 32px, slides numbered, handle on each slide, one CTA, alt text for every slide, caption line 1 has the keyword, 3-5 hashtags, no more than 10 slides unless justified.
7. **Deliver** (paths follow the reel convention):
   - Scratch (HTML, drafts): `media/carousels/<slug>/work/`
   - Final: `media/upload_ready/carousels/<slug>/slide-01.png ...`, plus `caption.txt` and `alt.txt` next to them
   - Delete scratch files that are no longer needed.

## 10. Skills and tools available

Skills load with the Skill tool. The list changes between sessions, so confirm it before relying on a name.

**Instagram skills (installed, verified this session)**
- `ig-carousel` (the core: structure, slide copy, output format), `ig-caption`, `ig-human`, `ig-plan`, `ig-repurpose`, `ig-audit`, `ig-profile`, `ig-viral`, `ig-story`, `ig-reel`, `ig-comment`, `ig-reply`, `ig-dm`.

**Writing and strategy skills**
- `copywriting`, `copy-editing`, `content-strategy`, `ai-seo` (AI answer engines, not Instagram), `ab-testing`, `analytics`. (`virality` is for short video, not carousels.)

**Design skills**
- `ui-ux-pro-max:design`, `ui-ux-pro-max:ui-ux-pro-max` (brand, tokens, styling, layout).
- `remotion-*` / `remocn` / `video` if a carousel slide should be animated or a carousel becomes a Reel. Static slides do not need Remotion.

**Connectors and MCP tools (available, need no sign-in unless stated)**
- Canva: `create-design`, `export-design`, `generate-image`, `upload-asset-from-url`, `resize-design`, `remove-background`. Use when the user wants a Canva-editable deck.
- Gamma: `generate` and related tools for fast deck-style output; export to PNG/PDF; less control over type than HTML.
- Image generation: Canva `generate-image`, Gamma `generate_image`, abracadabrax image (text-to-image only).
- Stock: Shutterstock `search` (reference only).
- Google Drive: store or hand off finished files.
- `claude-artifacts` (`publish_files`, `publish_version`): publish a private HTML preview of all slides to review on a phone. Read its `guide` first.
- `WebSearch`: trend, keyword and competitor research.
- **Not usable right now**: Figma, Apify (need sign-in in an interactive session). No tool posts to Instagram.

**Local, in this repo/PC (verified)**
- Headless Chrome (`C:\Program Files\Google\Chrome\Application\chrome.exe`) and Edge. Render command in section 9.
- Python venv `.venv\Scripts\python.exe` with Pillow 11.3. Run the venv with the full path; uv path is in memory.
- Node 24 and the Remotion project `reels-remotion/` (`npx remotion still` renders one frame as PNG; not tested for carousels yet).
- ffmpeg via `imageio-ffmpeg` (PNG to JPEG, or slides to a video).
- Fonts in `media/*/work/fonts/`: Alfa Slab One, Montserrat, Cinzel Decorative, Robot Reavers, Jost, plus Windows fonts (Arial, Georgia, Segoe UI).
- Caption linter (from the `ig-caption` skill), run from the repo root:
  ```
  PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe "C:/Users/Dell/.claude/plugins/synced/2397abb1-a491-4aeb-8e8f-0130913f7f28_266cf863-eb94-4469-97ef-d052bc92b070/ig-caption/skills/ig-caption/caption.py" media/carousels/<slug>/caption.txt --keywords "a,b,c"
  ```
  If the path fails, Glob for `**/ig-caption/caption.py` under `~/.claude` and ignore the `.trash` copy.

## 11. Open decisions (ask once, then record here)

- Carousel palette and font: reuse ink/gold + Alfa Slab One, or a separate carousel look?
- Language mix on slides (English only, or English headlines + Roman Urdu support lines).
- Handle text to print on every slide.
- Whether to publish a phone preview artifact for approval, or send PNGs only.

## 12. Sources

- [Mosseri: carousels and sends (Uppbeat)](https://uppbeat.io/blog/creator-news/whats-working-on-instagram-right-now-carousels-and-sends-says-adam-mosseri)
- [IG chief recommends carousels (Social Media Today)](https://www.socialmediatoday.com/news/ig-chief-recommends-posting-carousels-to-improve-reach/730232/)
- [How the Instagram algorithm works 2026 (Buffer)](https://buffer.com/resources//instagram-algorithms/)
- [Instagram grid change (Buffer)](https://buffer.com/resources/instagram-grid/) and [carousel size guide (Krumzi)](https://www.krumzi.com/blog/instagram-carousel-size-guide)
- [Instagram hashtag limit (Social Media Today)](https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/)
- [Instagram SEO (Later)](https://later.com/blog/instagram-seo/) and [(Metricool)](https://metricool.com/instagram-seo/); [Google indexing of Instagram (Metricool)](https://metricool.com/instagram-indexing-on-google/)
- [Carousel hook design principles 2026](https://www.trymypost.com/blog/instagram-carousel-hook-design-principles-2026), [carousel design mistakes](https://hautestock.co/instagram-carousel-design-mistakes-to-avoid/)
- [20-slide carousels (MacRumors)](https://www.macrumors.com/2024/08/08/instagram-20-photos-carousel-posts/), [music on carousels (TechCrunch)](https://techcrunch.com/2023/08/11/instagram-will-now-let-you-add-music-to-photo-carousels/)

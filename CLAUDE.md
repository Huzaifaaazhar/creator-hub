# Creator Hub: standing instructions for Claude

Read `mds/carousels/instagram-carousels.md` (whole file) before any Instagram carousel task.

## Carousel visual style (the user has said this more than once; do not make them explain it again)

Flat text on flat colour, or abstract shapes alone, is **too dull**. Make carousels look like premium AI-news posts:

- A rich **3D hero** on most slides: glossy plastic/chrome objects (app-icon tiles, spheres, extruded numbers, stacked blocks), rim-lit in the palette colours, with sparkles and film grain. Logos and real app UI are welcome when the topic has them.
- **Widgets and UI mockups** as the story device: search bars, job-post cards, chat bubbles, resume cards, checklists, before/after cards, stat cards.
- Heavy, tight bold sans headline, 2 lines, with **one highlighted phrase** in the accent colour. Cover may use a big serif (roman + italic accent) instead.
- Meta row on top (kicker left, date right), footer rule with issue number and `n / total`, a swipe teaser with a long arrow (last slide: Save pill).
- Dark, cinematic backgrounds with two soft colour glows and a vignette.
- The user's Instagram handle is **@chainofthoughts.ai** (display name "Chain of thoughts"). Put it on **every slide** (footer, and top-centre on a cover).
- Max **6 slides** per carousel. When asked for two carousels, give them **different palettes** and topics.
- Deliver the PNGs **in chat** (SendUserFile) together with the exact caption and keywords.
- The reference screenshots came from another creator's account: copy the style, never their name, handle, watermark or branding.

Generator: `media/carousels/build_carousels_3d.py` (three.js 3D + HTML widgets, rendered with headless Chromium; setup in its docstring).

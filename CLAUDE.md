# Creator Hub: standing instructions for Claude

Read `mds/carousels/instagram-carousels.md` (whole file) before any Instagram carousel task.

## Carousel visual style (the user has said this more than once; do not make them explain it again)

Flat text on flat colour, or abstract shapes alone, is **too dull**. Make carousels look like premium AI-news posts:

- A rich **3D hero** on most slides: glossy plastic/chrome objects (app-icon tiles, spheres, extruded numbers, stacked blocks), rim-lit in the palette colours, with sparkles and film grain. Logos and real app UI are welcome when the topic has them.
- **Widgets and UI mockups** as the story device: search bars, job-post cards, chat bubbles, resume cards, checklists, before/after cards, stat cards.
- Heavy, tight bold sans headline, 2 lines, with **one highlighted phrase** in the accent colour. Cover may use a big serif (roman + italic accent) instead.
- Meta row on top (kicker left, topic tag right), footer with the handle and `n / total`, a swipe teaser with a long arrow (last slide: Save pill). **Never write a date and never write an issue/carousel number (no `Nº 01`, `Nº 02`) on any carousel** (user rule from carousel D onward).
- **Every new carousel must differ from the previous ones in design AND colour**: new background type, palette, hero object and type pairing. The user said this explicitly; do not make them repeat it. Dark cinematic with two colour glows is only one option, not the rule. Looks used so far: A dark navy glossy 3D, B plum glossy 3D, C cream paper + ink + green with a voxel robot and hard-shadow sticker cards, D acid-yellow poster with a white panel, piano-black glossy 3D and a wide display face, E lilac + indigo + orange with white glossy logo tiles (`build_carousel_e.py`, display serif Gloock). F black + safety-orange construction-brutalist with alternating black/off-white slides, Big Shoulders + Tektur and a 3D slab stack (`build_carousel_f.py`). G white split "X vs Y" compare cards: pale cobalt/coral cards, black VS badge, huge condensed Smooch Sans headline, Bricolage titles (`build_carousel_g.py`, reuses E's 3D page). H serif magazine cover with film-strip "photos" (petrol teal + bone + apricot, Instrument Serif roman + italic, tilted film strip with 3D and UI frames; `build_carousel_h.py`, reuses E's 3D page). All three reference ideas are now used, so the next carousel needs a brand-new look.
- **Logos of every tool and company named on a slide** (Gmail, n8n, Claude, OpenAI, Supabase, ...). Take them from the `simple-icons` npm package; OpenAI comes from `@lobehub/icons-static-svg` because simple-icons dropped it (Slack and Adobe are missing from both: leave those out, never redraw a logo by hand).
- The user's Instagram handle is **@chainofthoughts.ai** (display name "Chain of thoughts"). Put it on **every slide** (footer, and top-centre on a cover).
- Max **6 slides** per carousel. When asked for two carousels, give them **different palettes** and topics.
- Deliver the PNGs **in chat** (SendUserFile) together with the exact caption and keywords.
- The reference screenshots came from another creator's account: copy the style, never their name, handle, watermark or branding.

Generators (three.js 3D + HTML widgets, rendered with headless Chromium; setup in each docstring): `media/carousels/build_carousels_3d.py` (A and B), `media/carousels/build_carousel_c.py` (C, voxel robot + logos; it writes its own `3d/voxel.*` so it rebuilds from git), `build_carousel_d.py`, `build_carousel_e.py`, `build_carousel_f.py` (F imports D's 3D page), `build_carousel_g.py` (G imports E's 3D page), `build_carousel_h.py` (H imports E's 3D page).

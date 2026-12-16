# Creator Hub

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Branches

- `development` — active work
- `production` — stable releases

## Layout

- `build_reel.py`: shared reel helpers (also builds the grimyapper reel). Imported by a few build scripts.
- `media/<video>/`: that reel's source clips, its `build_<video>.py` script and a `work/` scratch folder. Run from the repo root: `.venv\Scripts\python.exe media/<video>/build_<video>.py [--preview]`.
- `media/upload_ready/4k/`: finished 4K reels (footage and renders are not in git; the build scripts are).
- `reels-remotion/`: Remotion project for the Student of the Year graphics overlay.
- `mds/`: notes by topic: `carousels/` (Instagram carousel playbook), `tools-and-skills/`, `seo-keywords/`.

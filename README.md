# Slightly-Autonomous/.github

The organisation's public face and its shared conventions.

| Path | What |
| :-- | :-- |
| [`profile/README.md`](profile/README.md) | The organisation page |
| [`profile/assets/`](profile/assets/) | Its drawings: banner, architecture, lineage |
| [`tools/sa_graphics.py`](tools/sa_graphics.py) | Generates every drawing, and a banner for any program |
| [`assets/repos/`](assets/repos/) | Generated banners for the existing programs |
| [`standards/`](standards/) | Visual standards, documentation conventions, reserved names |
| [`tools/docs_check.py`](tools/docs_check.py) | The shared docs check every repository's CI runs, through [`.github/workflows/docs.yml`](.github/workflows/docs.yml) |
| [`templates/repo/`](templates/repo/) | Starting files for a new program: README, architecture overview, first decision record |

## Regenerate the drawings

```bash
python3 tools/sa_graphics.py profile
```

## Start a new program

```bash
cp -R templates/repo/. ../NEW-REPO/
python3 tools/sa_graphics.py banner --code SA-04 --name NEW-REPO --subtitle "What it does" --domains S-01,S-03 --out ../NEW-REPO/docs/images/banner.svg
```

Then add it to MIND's registry (`code`, `tagline`, `left_behind`), which regenerates the program table in `profile/README.md`, add it to `REPOS` in the drawing generator, and give it a `docs.yaml` and the docs job in its CI.

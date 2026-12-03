# Gone for Good: a replication

A one-page website that presents our replication of

> Baccini, L. and Weymouth, S. (2021). Gone For Good: Deindustrialization, White Voter Backlash, and US Presidential
> Voting. _American Political Science Review_ 115(2), 550–567. https://doi.org/10.1017/S0003055421000022

Problem Set 4, Empirical Methods, University of Zurich, autumn 2026.
William Giovanni Pigato, Simon te Biesebeek, Tjark Beier, Philippe John Kucera.

- Website: _link added after publication_
- Our replication code (Problem Set 3): https://github.com/GorillaTj/Empirical-Methods-Problem-Set-03
  (notebook `replicate_gone_for_good_final.ipynb`, commit `2b601aa45014d21a8bc8ba6e5c69c0c1bbe5a33f`)
- The authors' replication package: Harvard Dataverse, https://doi.org/10.7910/DVN/UW8G4Y (version 1).
  It is **not** included here. Download it from Dataverse if you want to rebuild the data.

## What is in this repository

| Path                          | What it is                                                                                                                                                 |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `src/routes/+page.svelte`     | The article: all text, in reading order.                                                                                                                   |
| `src/lib/components/`         | One Svelte component per figure, table or interface piece (tile map, decile chart, method diagram, county table, survey table, extension chart and so on). |
| `src/lib/data/site.json`      | Every estimate and number shown on the page, with its source. Generated; do not edit by hand.                                                              |
| `src/lib/data/states.json`    | State averages of county values for the tile map. Generated.                                                                                               |
| `src/lib/styles/`             | Design tokens (colours, type, motion) and base styles.                                                                                                     |
| `pipeline/`                   | Python scripts that produce the two data files (see below).                                                                                                |
| `pipeline/*.csv`              | Intermediate results: our group's estimates, the paper's printed tables, and the cell-by-cell comparison.                                                  |
| `NUMBERS.md`                  | Registry of every number in the text: value, source, locator in the paper or notebook, and where it appears on the page. Generated.                        |
| `DISCREPANCIES.md`            | Every place where the paper, the authors' code and our replication disagree, and how the website treats it.                                                |
| `tests/site.e2e.ts`           | Browser checks (Playwright) at 320, 390, 768 and 1440 px.                                                                                                  |
| `.github/workflows/pages.yml` | Builds the site and publishes it on GitHub Pages.                                                                                                          |

## What is not in it, and why

- **No code or output from the authors.** Their package is CC0 on Dataverse; we link to it instead of copying it.
- **No raw data and no individual-level records.** The survey data (CCES 2016, ANES) stay on Dataverse. The site shows
  only regression results and averages over groups of counties or states.
- The election figures in the authors' county file come from Dave Leip's Atlas of US Presidential Elections, a
  commercial source. We publish only averages over states and over tenths of counties, never county-level vote counts.
- Layoff figures come from the US Census Bureau's Quarterly Workforce Indicators, which are public.

## Run the site

Requires Node.js 22 or later (built with 24.19).

```sh
npm ci
npm run dev        # http://localhost:5173
npm run build      # static site in build/
npm run preview    # serve the build on http://localhost:4173
npm run check      # type check
npm test           # Playwright checks; installs the browsers on first run
```

## Rebuild the data

Only needed if you change the analysis. Requires Python 3.11 or later.

```sh
python -m venv .venv
.venv/Scripts/activate            # Windows; on macOS or Linux: source .venv/bin/activate
pip install -r pipeline/requirements.txt
```

1. Download the replication package from https://doi.org/10.7910/DVN/UW8G4Y and unzip it into a folder outside this
   repository, for example `../data_raw/`. It must contain `county_level.dta` and `individual_level.dta`.
2. Descriptive data and a local re-estimate of Tables 2–5:
   `python pipeline/build_data.py --raw ../data_raw --out pipeline/_build`
3. Our group's estimates, read from the Problem Set 3 notebook at the pinned commit (its SHA-256 is checked against
   `pipeline/group_notebook.sha256`):
   `python pipeline/group_results.py` (downloads the notebook) or `python pipeline/group_results.py --notebook path/to/replicate_gone_for_good_final.ipynb`
4. The paper's printed Tables 1–7, typed in from the article: `python pipeline/published_tables.py`
5. Cell-by-cell comparison of the paper and our replication: `python pipeline/compare_published.py`
6. Independent re-estimate of our extension (state × white terms):
   `python pipeline/extension_check.py --raw ../data_raw`
7. Website data, plus `NUMBERS.md`: `python pipeline/build_site_data.py --descriptive pipeline/_build`

On Windows, run step 7 with `python -X utf8` so the console can print minus signs.

## Rebuild the podcast

The audio companion (under the standfirst; transcript in a sheet) is made from `podcast/script.md`:

1. `python podcast/build_elevenlabs.py` writes the parts to voice (`podcast/elevenlabs/part-NN.txt`, each under
   2,000 characters, numbers in words, delivery tags) and `podcast/transcript.txt`. A part that has been voiced is
   frozen: the script refuses to change its text.
2. Voice each part in ElevenLabs (Text to Dialogue, Eleven v4) and save it unchanged as
   `podcast/audio/raw/part-NN.mp3`.
3. `python podcast/build_audio.py` (needs numpy and ffmpeg; `pip install imageio-ffmpeg` provides one) joins the
   recorded parts into `static/podcast/companion.mp3` and writes `src/lib/data/podcast.json`: chapters, turns with
   their start times and the audio's length. Chapters not yet recorded show as such.
   - Turn times: each part is cut into stretches of speech at its pauses; each stretch's pitch says which voice it
     is (host about 210 Hz, analyst about 110 Hz); the stretches are then matched to the script's turns in order,
     each turn's length fitting its share of the text. The script stops if a turn's pitch is on the wrong side and
     prints "check by ear" for a turn spoken much faster or slower than the rest.
   - Loudness: in each part both voices are brought to the midpoint of the two voices' overall loudness (the
     script stops if they were more than 12 dB apart in a part, which would suggest wrong turn times). One gain then
     brings the whole file to -18 LUFS, with a look-ahead limiter taking off the short peaks above -2 dBFS; there
     is no slow gain riding, so the voices stay level. -18 rather than the -16 LUFS many podcast apps use because the
     analyst's voice has sharp peaks for its loudness: at -16 the limiter would act on about 9% of 10 ms frames
     instead of 5%.

## How numbers reach the page

Text never contains a typed-in result. Each number in the article is written as `<N k="key" />`, which looks up
`numbers[key]` in `site.json`; hovering it shows its source. `NUMBERS.md` lists every key, its value, source and
where it is used, so a reader can trace any figure on the page back to the paper or to our notebook.

Every figure, and every number's source text, carries one of four labels: **From the paper**, **Our replication
(PS3)** (the group's report and notebook), **Added for this website** (averages from the authors' county file,
our arithmetic on reported numbers, the cell-by-cell comparison) and **Illustration**. `src/lib/provenance.ts`
maps each source wording in `site.json` to a label; a wording it does not know stops the build.

## Publishing on GitHub Pages

The workflow in `.github/workflows/pages.yml` builds with `BASE_PATH=/<repository name>` and deploys the `build/`
folder. In the repository settings, set **Pages → Build and deployment → Source** to **GitHub Actions**.

## Licence

To be decided by the group before publication (proposal: MIT for the code, CC BY 4.0 for the text and figures).
The typefaces (Newsreader, Public Sans, Big Shoulders Display) are under the SIL Open Font Licence.

## Use of AI

The website code, the data checks and a first draft of the text were prepared with an AI assistant (Claude, by
Anthropic). The group reviewed, rewrote and checked the content and is responsible for it.

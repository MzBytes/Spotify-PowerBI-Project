# What makes a song popular on Spotify?

Data Visualization project (Topic B, Spotify): an interactive **Power BI** report, a written report and a study guide for the team.

**Study guide (live):** https://mzbytes.github.io/Spotify-PowerBI-Project/

## The answer in one paragraph

No single ingredient makes a hit. Genre and artist matter most: pop-film, K-pop and pop are the most popular genres, and streams
are concentrated on a few stars (10% of artists earn 53% of all streams, 40 artists earn half). Audio features have only weak,
hump-shaped links with popularity (middle danceability and energy do best). Explicit songs (42.1 vs 38.4) and songs with featured
artists (40.5 vs 38.1) are slightly more popular, but solo songs get more streams, and the effects change from genre to genre.

## Deliverables

| File | What |
|---|---|
| [`Spotify_DataVizProject_PowerBI.pbix`](Spotify_DataVizProject_PowerBI.pbix) | The Power BI report to submit (8 pages, model and 64 measures) |
| [`report/Spotify_DataVizProject_Report.pdf`](report/Spotify_DataVizProject_Report.pdf) | Written report: question, sources, cleaning steps, data model, DAX measures, findings, limits |
| [`powerbi/`](powerbi/) | The same report as a Power BI Project (`.pbip`): model in TMDL, pages in PBIR |
| [`docs/`](docs/) | The study guide (GitHub Pages) |
| [`data/raw/`](data/raw/) | The two input datasets |
| [`scripts/`](scripts/) | Independent re-check of every number (`analysis.py`) and the model/report generators |

## Brief requirements → where they are met

| Requirement | Where |
|---|---|
| Import and clean data with Power Query | `Tracks_Clean` and `Streams_Clean` queries (missing rows, popularity 0, duplicates, broken streams row, thousands separators, encoding errors, bands) |
| Star schema, ≥ 1 fact and ≥ 2 dimensions | 3 facts (FactTrack, FactStream, FactSongArtist), 6 dimensions, 11 one-to-many relationships |
| DAX incl. running totals and rankings | `Cumulative Streams Share` (running total), `Artist Rank by Streams`, `Genre Popularity Rank` … (64 measures) |
| ≥ 5 pages, ≥ 20 visuals, ≥ 6 visual types | 8 pages, 61 visuals, 9 types incl. decomposition tree |
| Titles state the finding, one theme | e.g. "Mid-range danceability (0.5-0.7) is the most popular"; theme `Spotify Story` |
| ≥ 3 slicers, drill-through, tooltip, buttons, bookmark | 4 slicers; drill-through into page 3 Artists; custom tooltips on the scatter charts; navigation buttons; bookmarks "All genres" / "K-pop only" |
| Join by song name and artist, report the match | 302 of 952 most-streamed songs matched (31.7%) |

## Data

* **Kaggle – Spotify Tracks Dataset** (maharshipandya): 114,000 tracks, 114 genres, popularity and audio features.
* **Kaggle – Most Streamed Spotify Songs 2023** (nelgiriyewithana): 953 songs with streams, playlists and charts.

## Opening the report

Open `Spotify_DataVizProject_PowerBI.pbix` in Power BI Desktop (the data is inside). To refresh on another computer:
*Home → Transform data → Edit parameters → DataFolder* = the full path of `data\raw\` (ending with `\`), then *Refresh*.

"""Builds the written report as a PDF (HTML laid out like a Word document, printed with Microsoft Edge).

Output: report/Spotify_DataVizProject_Report.html and .pdf
Run:  python scripts/build_written_report.py
"""
import json
import subprocess
import tempfile
import time
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report"
OUT.mkdir(exist_ok=True)
d = json.loads((ROOT / "docs" / "data.json").read_text(encoding="utf-8"))
measures = json.loads((ROOT / "docs" / "measures.json").read_text(encoding="utf-8"))
IMG = ROOT / "docs" / "img"
fig_no = 0


def figure(name, caption, width="100%"):
    global fig_no
    fig_no += 1
    return (f'<div class="fig"><img src="{(IMG / name).as_uri()}" style="width:{width}">'
            f'<p class="cap">Figure {fig_no}: {escape(caption)}</p></div>')


folders = {}
for m in measures:
    folders.setdefault(m["folder"][2:], []).append(m["name"])
measure_rows = "".join(f"<tr><td>{escape(f)}</td><td class='c'>{len(n)}</td><td>{escape(', '.join(n))}</td></tr>"
                       for f, n in folders.items())
dax = {m["name"]: m["dax"] for m in measures}
g = d["genres"]
c = d["features"]["corr"]
art = d["artists"]
ex = d["explicit"]
fe = d["featured"]
hi = d["hits"]
jn = d["join"]
top_art_rows = "".join(f"<tr><td class='c'>{i+1}</td><td>{escape(a['artist'])}</td><td class='c'>{a['streams']/1e9:.1f}</td>"
                       f"<td>{escape(art['top_hits'][i]['artist'])}</td><td class='c'>{art['top_hits'][i]['hits']}</td></tr>"
                       for i, a in enumerate(art["top_streams"]))

html = f"""<!doctype html><html><head><meta charset="utf-8"><title>Data Visualization Project - Topic B</title>
<style>
@page {{ size: A4; margin: 2.3cm 2.2cm 2.2cm 2.2cm;
  @bottom-center {{ content: counter(page); font: 10pt Calibri, Arial, sans-serif; color: #444; }} }}
@page :first {{ @bottom-center {{ content: none; }} }}
body {{ font: 11pt/1.4 Calibri, "Segoe UI", Arial, sans-serif; color: #000; }}
h1 {{ font-size: 15pt; color: #1f3864; margin: 16pt 0 6pt; font-weight: bold; }}
h1, h2 {{ break-after: avoid; page-break-after: avoid; }}
h2 {{ font-size: 12pt; color: #1f3864; margin: 10pt 0 4pt; font-weight: bold; }}
p {{ margin: 0 0 7pt; text-align: justify; }}
ol, ul {{ margin: 0 0 7pt 18pt; padding: 0; }} li {{ margin-bottom: 3pt; text-align: justify; }}
table {{ border-collapse: collapse; width: 100%; margin: 4pt 0 4pt; font-size: 9.5pt; }}
th, td {{ border: 1px solid #000; padding: 2.5pt 5pt; vertical-align: top; text-align: left; }}
th {{ background: #d9d9d9; font-weight: bold; }}
td.c, th.c {{ text-align: center; }}
.tcap {{ font-size: 9.5pt; font-style: italic; text-align: center; margin: 0 0 9pt; }}
.fig {{ margin: 6pt 0 8pt; text-align: center; page-break-inside: avoid; }}
.fig img {{ border: 1px solid #999; }}
.cap {{ font-size: 9.5pt; font-style: italic; text-align: center; margin: 3pt 0 0; }}
.code {{ font: 8.5pt/1.3 Consolas, "Courier New", monospace; border: 1px solid #999; padding: 5pt 7pt; margin: 3pt 0 8pt;
  white-space: pre-wrap; page-break-inside: avoid; }}
.cover {{ height: 24.5cm; text-align: center; page-break-after: always; display: flex; flex-direction: column; }}
.cover .uni {{ font-size: 16pt; font-weight: bold; margin-top: 1.2cm; }}
.cover .fac {{ font-size: 13pt; margin-top: 4pt; }}
.cover .course {{ font-size: 12pt; margin-top: 4pt; }}
.cover .title {{ font-size: 22pt; font-weight: bold; color: #1f3864; margin-top: 4cm; line-height: 1.25; }}
.cover .sub {{ font-size: 13pt; margin-top: 10pt; }}
.cover table {{ width: 70%; margin: 2.2cm auto 0; font-size: 11pt; }}
.cover .date {{ margin-top: auto; font-size: 11pt; }}
.small {{ font-size: 9.5pt; }}
</style></head><body>

<div class="cover">
  <div class="uni">Alexandria University</div>
  <div class="fac">Faculty of Computer and Data Sciences</div>
  <div class="course">Data Visualization</div>
  <div class="title">What Makes a Song<br>Popular on Spotify?</div>
  <div class="sub">Power BI Project Report &ndash; Topic B (Spotify)</div>
  <table>
    <tr><th style="width:55%">Team member</th><th>Student ID</th></tr>
    <tr><td>&nbsp;</td><td>&nbsp;</td></tr><tr><td>&nbsp;</td><td>&nbsp;</td></tr><tr><td>&nbsp;</td><td>&nbsp;</td></tr>
    <tr><td>&nbsp;</td><td>&nbsp;</td></tr><tr><td>&nbsp;</td><td>&nbsp;</td></tr>
  </table>
  <p style="text-align:center;margin-top:14pt">Team: DataVizProject &nbsp;&nbsp;|&nbsp;&nbsp; File: Spotify_DataVizProject_PowerBI.pbix</p>
  <div class="date">December 2026</div>
</div>

<h1>1. Introduction</h1>
<p>The question of our project is: what makes a song popular on Spotify? We looked at five possible factors: genre, audio features
(danceability, energy, valence, tempo and acousticness), the artist, explicit lyrics and featured artists. Success is measured in two
ways: the popularity score (0 to 100) from the Spotify Tracks dataset and the number of streams from the Most Streamed Spotify Songs 2023
dataset. We built a Power BI report with a home page and seven question pages.</p>
<p>Our main conclusion is that there is no single ingredient that makes a hit. The genre and the artist matter most: some genres are much
more popular than others, and streams are concentrated on a small number of artists. The audio features have only weak links with
popularity, and songs with middle values do best. Explicit songs and songs with featured artists are slightly more popular, but the
differences are small and they change between genres and between the two measures of success.</p>

<h1>2. Data Sources</h1>
<table>
<tr><th style="width:24%">Dataset</th><th>Content</th><th style="width:22%">File</th><th class="c" style="width:10%">Rows</th></tr>
<tr><td>Kaggle: Spotify Tracks Dataset</td><td>Songs from 114 genres with popularity (0-100), duration, explicit flag and audio features.</td><td>spotify_tracks.csv</td><td class="c">114,000</td></tr>
<tr><td>Kaggle: Most Streamed Spotify Songs 2023</td><td>Total streams, number of artists, release date, playlist and chart counts, BPM, key and audio features (in %).</td><td>spotify_2023_most_streamed.csv</td><td class="c">953</td></tr>
</table>
<p class="tcap">Table 1: Data sources</p>
<p>The two datasets have no shared ID. As the project description asks, we joined them on the song title and the main artist after
simplifying both texts (lower case, removing the part in brackets such as "feat." or "Remastered", and keeping only letters and digits).
<b>{jn['matched']} of the {jn['most_streamed']} most-streamed songs ({jn['rate']*100:.1f}%) were found in the tracks dataset.</b>
The rest are missing mostly because the tracks dataset is a sample of about 1,000 songs per genre, not the full Spotify catalogue.</p>

<h1>3. Data Cleaning in Power Query</h1>
<ol>
<li>A text parameter <i>DataFolder</i> holds the folder of the files, and a function <i>fnReadCsv</i> reads a CSV as UTF-8 and promotes the headers.</li>
<li><b>Tracks dataset:</b> we removed the unnamed index column, set the data types (decimals with the English locale), removed one row with no artist and the rows with popularity 0 (these are duplicate or unavailable versions of songs), and removed rows where the same track appears twice in the same genre. This left {d['counts']['track_genre_rows']:,} rows ({d['counts']['unique_tracks']:,} different songs). A song that belongs to two genres is kept once in each genre.</li>
<li>We added new columns: main artist (text before the first ";"), number of artists, Solo / With featured artists, Explicit / Clean, the key name (for example "C#-Major" from the key number and mode), duration in minutes and a duration band, and bands of 0.1 for danceability, energy, valence and acousticness, and of 20 BPM for tempo.</li>
<li><b>Most-streamed dataset:</b> we renamed the columns, removed one row where the streams column contained text instead of a number, removed the thousands separator from two columns ("1,021" to 1021), replaced blanks in the Shazam column with 0 and blank keys with "Unknown", and created a release date from the year, month and day columns.</li>
<li>105 song or artist names had broken characters from a wrong file encoding (for example "Taylorï¿½s Version"). We removed these characters. The original letters cannot be recovered, so a few names stay incomplete (for example "Seo" for "Señorita").</li>
<li>We ranked the songs by streams and added a Top 100 / Other songs column.</li>
<li>For the join we wrote a function <i>fnMatchKey</i> and built the key "title|main artist" in both tables, then merged the most-streamed table with the tracks table (left outer join) and kept the highest popularity of the matching tracks.</li>
<li>The artist names in the most-streamed list were split into one row per credited artist (table FactSongArtist), so that featured artists also get credit for a song.</li>
<li>The dimension tables were built in Power Query: artists from both datasets with their rank by streams, genres, a key table with all 24 keys, small tables for Solo/Featured and Explicit/Clean, and a release-year table with the decade.</li>
</ol>

<h1>4. Data Model</h1>
<p>The model is a star schema with three fact tables and six dimension tables (Figure 1), connected by 11 one-to-many relationships with a
single filter direction. Some dimensions are shared by both datasets (artist, key, solo/featured), which lets one slicer filter both.</p>
<ul>
<li><b>Fact tables:</b> FactTrack (one row per track per genre, {d['counts']['track_genre_rows']:,} rows), FactStream (one row per most-streamed song, {jn['most_streamed']} rows) and FactSongArtist (one row per credited artist per song).</li>
<li><b>Dimension tables:</b> DimArtist, DimGenre, DimKey, DimCollab, DimContent and DimReleaseYear. All measures are stored in a separate table called _Measures.</li>
</ul>
{figure("pbi-model.png", "Data model in Power BI (Model view)")}

<h1>5. DAX Measures</h1>
<p>We wrote {len(measures)} measures, grouped in display folders (Table 2).</p>
<table><tr><th style="width:18%">Folder</th><th class="c" style="width:7%">No.</th><th>Measures</th></tr>{measure_rows}</table>
<p class="tcap">Table 2: DAX measures by folder</p>
<p><b>Running total.</b> Cumulative Streams Share adds up the streams of the artists ranked 1 to N and divides by the total. It is used for the
Pareto curve on page 3:</p>
<div class="code">{escape(dax["Cumulative Streams Share"])}</div>
<p><b>Ranking.</b> Artist Rank by Streams ranks the artists by the streams of all songs they are credited on. It is also used as a filter
(rank 10 or less) for the top-10 charts:</p>
<div class="code">{escape(dax["Artist Rank by Streams"])}</div>
<p><b>Correlation.</b> We calculated the Pearson correlation between each audio feature and popularity in DAX:</p>
<div class="code">{escape(dax["Corr Danceability"])}</div>

<h1>6. Report Pages</h1>
<p>The report has eight pages: a home page and seven question pages, all with the same theme and layout (question header, navigation
buttons, KPI cards with a short answer, and charts whose titles state the finding). There are 61 visuals of 9 types: cards, line, bar,
column, scatter, table, donut, decomposition tree and slicers.</p>
<ul>
<li><b>Slicers:</b> lyrics (page 1), genre (page 2), release decade (page 5) and solo/featured (page 6).</li>
<li><b>Drill-through:</b> page 3 (Artists) uses the artist as its drill-through field. Right-clicking an artist in the table on page 6 opens page 3 for that artist only.</li>
<li><b>Custom tooltips:</b> the scatter charts on pages 2 and 7 show extra fields when hovering a point (for example the artist, release year and rank of a song).</li>
<li><b>Buttons and bookmarks:</b> every page has navigation buttons, and page 2 has two bookmarks ("All genres" and "K-pop only").</li>
</ul>
{figure("pbi-features.jpg", "Page 2 - audio features and popularity", "88%")}

<h1>7. Main Findings</h1>
<h2>Q1. Genres</h2>
<p>After cleaning, most genres still have close to 1,000 songs because the dataset was collected as about 1,000 songs per genre
(sertanejo has the most with 999, jazz the fewest with 318 after removing songs with popularity 0). The genres with the highest average
popularity are pop-film ({g[0]['avg_pop']}), K-pop ({g[1]['avg_pop']}) and pop ({g[2]['avg_pop']}); the lowest are romance and Iranian music.
Having more songs does not make a genre more popular.</p>
<h2>Q2. Audio features</h2>
<p>All five features have a very weak linear correlation with popularity: danceability {c['danceability']:+.3f}, energy {c['energy']:+.3f},
valence {c['valence']:+.3f}, tempo {c['tempo']:+.3f} and acousticness {c['acousticness']:+.3f}. The line charts show why: songs with middle
values (danceability 0.5-0.7, energy 0.4-0.7, acousticness 0.2-0.4) are the most popular, while very low or very high values are less
popular. Inside one genre the links can be stronger; in K-pop, for example, acousticness has a correlation of -0.42.</p>
<h2>Q3. Artists</h2>
<table><tr><th class="c">#</th><th>Artist (streams)</th><th class="c">Streams (bn)</th><th>Artist (hits)</th><th class="c">Hits</th></tr>{top_art_rows}</table>
<p class="tcap">Table 3: Top 10 artists by streams and by number of songs in the most-streamed list</p>
<p>Yes, a few artists get most of the streams. The top 10 main artists earn {art['top10_share']*100:.0f}% of all streams, the top 10% of
artists (46 of {art['n_primary_artists']}) earn {art['top10pct_share']*100:.0f}%, and only {art['artists_for_half']} artists together earn half of all streams.</p>
<h2>Q4. Explicit songs</h2>
<p>On average explicit songs do better: average popularity {ex['explicit']['avg_pop']} against {ex['clean']['avg_pop']} for clean songs,
and their hit rate (popularity 70 or more) is {ex['explicit']['hit_rate']*100:.1f}% against {ex['clean']['hit_rate']*100:.1f}%. However, only
about 1 song in 12 is explicit, and inside some genres the result is the opposite (for example hip-hop and K-pop).</p>
<h2>Q5. Featured artists</h2>
<p>The answer depends on the measure. Songs with featured artists have a slightly higher popularity ({fe['popularity']['featured']} against
{fe['popularity']['solo']}), but in the most-streamed list solo songs have more streams (median {fe['streams']['solo_median']/1e6:.0f} million
against {fe['streams']['featured_median']/1e6:.0f} million). Most featured songs were released after 2020.</p>
<h2>Q6. Hit songs</h2>
<p>The top-100 songs by streams have on average {hi['top100_avg_streams']/1e9:.2f} billion streams, against {hi['all_avg_streams']/1e6:.0f} million for
all 952 songs, and together they earn 38% of all streams. They are older (average release year {hi['top100_avg_year']:.0f} against
{hi['all_avg_year']:.0f}) and appear in about four times more Spotify playlists, but their audio features are almost the same as the other
songs (danceability {hi['streams']['danceability_%']['top100']}% against {hi['streams']['danceability_%']['all']}%, energy
{hi['streams']['energy_%']['top100']}% against {hi['streams']['energy_%']['all']}%).</p>
<h2>Q7. Our own questions</h2>
<p>(a) The join matched {jn['matched']} songs ({jn['rate']*100:.1f}%). (b) The number of playlists a song is in is the strongest link to
streams that we found (r = {d['extra']['corr_playlists_streams']:.2f}). (c) Songs of 3 to 4 minutes have the highest average popularity, and
very short or very long songs are less popular.</p>

<h1>8. Limitations</h1>
<ul>
<li>The analysis shows relationships, not causes. For example, songs in many playlists get more streams, but being popular also puts a song in more playlists.</li>
<li>The popularity score is calculated by Spotify from recent plays, so it changes over time and is not the same as total streams.</li>
<li>The tracks dataset is a sample of about 1,000 songs per genre, so it does not show the real size of each genre on Spotify.</li>
<li>Only about one third of the most-streamed songs could be matched by title and artist, and some names were damaged by the file encoding.</li>
<li>The most-streamed list contains only very successful songs, so it cannot show what makes a song fail.</li>
</ul>

<h1>9. Conclusion</h1>
<p>Popularity on Spotify is not explained by one factor. The genre and the artist have the biggest influence, and streams are concentrated on
a small group of stars. Audio features, explicit lyrics and featured artists have only small effects, and these effects are different
between genres and between popularity and streams.</p>
<p class="small"><b>References:</b> Kaggle - Spotify Tracks Dataset (maharshipandya); Kaggle - Most Streamed Spotify Songs 2023
(nelgiriyewithana); Microsoft Power BI documentation.</p>
</body></html>"""

html_path = OUT / "Spotify_DataVizProject_Report.html"
html_path.write_text(html, encoding="utf-8")
pdf = OUT / "Spotify_DataVizProject_Report.pdf"
if pdf.exists():
    pdf.unlink()
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
profile = tempfile.mkdtemp(prefix="edge-pdf-")
subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={profile}",
                "--no-first-run", f"--print-to-pdf={pdf}", html_path.as_uri()], check=True, timeout=120)
for _ in range(120):
    if pdf.exists() and pdf.stat().st_size > 0:
        time.sleep(1)
        break
    time.sleep(0.5)
print("written", pdf, pdf.stat().st_size)

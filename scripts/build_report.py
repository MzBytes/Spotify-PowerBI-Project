"""Writes the Power BI report pages and visuals (PBIR format) of Spotify_DataVizProject_PowerBI.

Helpers (visual builders, colours) are in report_base.py. Every chart title states the finding.
Run:  python scripts/build_report.py
"""
import json
import shutil
from report_base import *  # noqa: F401,F403
from report_base import (DEFN, SCHEMA, V_PAGE, V_VISUAL, W, H, RED, INK, PAPER, GOLD, GREY, NAVY, SKY, nid, lit, color, col,
                         mea, agg, flt, visual, P, card, textbox, shape, nav_button, slicer, series_colors, line, bar, scatter,
                         table, matrix, donut, treemap, gauge, decomp, roles)

GREEN = RED


def measure_filter(name, measure, kind, value):
    """Visual-level filter on a measure, e.g. [Artist Rank by Streams] <= 10 (kind 4 = less or equal)."""
    return {"name": name, "field": mea(measure), "type": "Advanced", "filter": {
        "Version": 2, "From": [{"Name": "m", "Entity": "_Measures", "Type": 0}],
        "Where": [{"Condition": {"Comparison": {"ComparisonKind": kind,
                                               "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure}},
                                               "Right": {"Literal": {"Value": f"{value}L"}}}}}]}}


def column_filter(name, table_, prop, kind, value):
    return {"name": name, "field": col(table_, prop), "type": "Advanced", "filter": {
        "Version": 2, "From": [{"Name": "t", "Entity": table_, "Type": 0}],
        "Where": [{"Condition": {"Comparison": {"ComparisonKind": kind,
                                               "Left": {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": prop}},
                                               "Right": {"Literal": {"Value": f"{value}L"}}}}}]}}


F_GENRE = col("DimGenre", "Genre")
F_ARTIST = col("DimArtist", "Artist")
F_CONTENT = col("DimContent", "Content")
F_COLLAB = col("DimCollab", "Collab")
F_DECADE = col("DimReleaseYear", "Decade")
F_MODE = col("DimKey", "Mode")
F_HITGROUP = col("FactStream", "HitGroup")

PAGES = [
    ("home", "Home"), ("genres", "1 Genres"), ("features", "2 Audio features"), ("artists", "3 Artists"),
    ("explicit", "4 Explicit songs"), ("featured", "5 Featured artists"), ("hits", "6 Hit songs"), ("extra", "7 Our questions"),
]
NAV = list(PAGES)


def pid(key):
    return "p_" + key


def header(page_key, title, question):
    vs = [shape(0, 0, W, 64, INK),
          textbox(24, 6, 900, 54, [(title, 20, "#FFFFFF", True), (question, 10, "#D7D7D2", False)])]
    x = 24
    for key, label in NAV:
        w = 132 if key != "home" else 64
        vs.append(nav_button(x, 72, w, 26, label, pid(key), active=(key == page_key)))
        x += w + 6
    return vs


def answer_box(x, y, w, h, text):
    return textbox(x, y, w, h, [("THE ANSWER", 8, GREEN, True), (text, 11, INK, False)], bg="#FFFFFF")


def page_home():
    vs = [shape(0, 0, W, 300, INK),
          textbox(40, 26, 760, 150, [("DATA VISUALIZATION PROJECT - TOPIC B", 11, GREEN, True),
                                    ("What makes a song popular on Spotify?", 30, "#FFFFFF", True),
                                    ("Two datasets: 114,000 tracks with a popularity score (0-100) and the 953 most-streamed songs of 2023. "
                                     "This report tests genre, audio features, artists, explicit lyrics and featured artists.", 12, "#D7D7D2", False)]),
          answer_box(820, 26, 420, 150, "No single ingredient makes a hit. Popularity depends mostly on the genre and the artist: "
                     "streams are concentrated on a few stars (10% of artists earn 53% of streams). Songs with middle values of "
                     "danceability and energy, explicit lyrics or a featured artist score slightly higher, but the effects are small.")]
    kpis = [("Unique Tracks", "Tracks (after cleaning)"), ("Genres", "Genres"), ("Avg Popularity", "Average popularity"),
            ("Songs", "Most-streamed songs"), ("Total Streams", "Total streams")]
    x = 40
    for m, label in kpis:
        vs.append(card(x, 196, 228, 90, m, label, GREEN if m in ("Avg Popularity", "Total Streams") else INK))
        x += 240
    vs.append(table(40, 310, 700, 395, "Blinding Lights is the most-streamed song in the list (3.7 bn streams)",
                    [(col("FactStream", "Rank"), "Rank"), (col("FactStream", "Track"), "Song"), (col("FactStream", "Artists"), "Artists"),
                     (agg("FactStream", "Streams"), "Streams"), (col("FactStream", "ReleaseYear"), "Year")],
                    sort=(agg("FactStream", "Streams"), "Descending")))
    vs.append(textbox(760, 310, 480, 40, [("Explore the questions", 14, INK, True)]))
    for i, (key, label) in enumerate(NAV[1:]):
        vs.append(nav_button(760 + (i % 2) * 244, 352 + (i // 2) * 42, 236, 34, label, pid(key)))
    vs.append(textbox(760, 528, 480, 177, [
        ("HOW TO USE THIS REPORT", 8, GREEN, True),
        ("Click a button to open a question. Each page has a slicer at the top right. On page 6, right-click an artist in "
         "the table and choose Drill through > 3 Artists to see that artist only. Hover the dots on pages 2 and 7 to see "
         "the genre or song behind each point.", 10, INK, False),
        ("Data: Kaggle Spotify Tracks Dataset (114,000 tracks) and Most Streamed Spotify Songs 2023 (953 songs).", 8, "#5A5A5A", False)],
        bg="#FFFFFF"))
    return vs


def page_genres():
    vs = header("genres", "1  Genres", "Which genres have the most songs and the highest average popularity?")
    vs += [
        slicer(1040, 104, 216, 70, F_CONTENT, "Lyrics"),
        card(24, 110, 196, 76, "Genres", "Genres"),
        card(232, 110, 196, 76, "Track Rows", "Track x genre rows"),
        card(440, 110, 196, 76, "Avg Popularity", "Average popularity", GREEN),
        card(648, 110, 196, 76, "Hit Rate", "Tracks with popularity 70+", GREEN),
        answer_box(856, 104, 176, 82, "Pop-film, K-pop and pop are the most popular."),
        bar(24, 196, 400, 512, "Pop-film, K-pop and pop have the highest average popularity", F_GENRE,
            [(mea("Avg Popularity"), "Avg popularity")], sort=(mea("Avg Popularity"), "Descending"),
            filters=[measure_filter("TopPop", "Genre Popularity Rank", 4, 15)], single_color=GREEN,
            subtitle="Top 15 of 114 genres by average popularity (0-100)"),
        bar(436, 196, 400, 512, "Most genres have close to 1,000 songs (the data was sampled per genre)", F_GENRE,
            [(mea("Track Rows"), "Songs")], sort=(mea("Track Rows"), "Descending"),
            filters=[measure_filter("TopSize", "Genre Size Rank", 4, 15)], single_color=INK,
            subtitle="Top 15 genres by number of songs; jazz has the fewest (318) after cleaning"),
        scatter(848, 196, 408, 512, "Having more songs does not make a genre more popular", (F_GENRE, "Genre"),
                (mea("Track Rows"), "Songs"), (mea("Avg Popularity"), "Avg popularity"),
                subtitle="Each dot is a genre (114). Hover a dot to see the genre"),
    ]
    return vs


def page_features():
    vs = header("features", "2  Audio features", "How are danceability, energy, valence, tempo and acousticness linked to popularity?")
    vs += [slicer(1040, 104, 216, 70, F_GENRE, "Genre")]
    x = 24
    for m, label in [("Corr Danceability", "Danceability r"), ("Corr Energy", "Energy r"), ("Corr Valence", "Valence r"),
                     ("Corr Acousticness", "Acousticness r"), ("Corr Tempo", "Tempo r")]:
        vs.append(card(x, 110, 196, 76, m, label, INK))
        x += 202
    vs += [
        line(24, 196, 400, 250, "Mid-range danceability (0.5-0.7) is the most popular", col("FactTrack", "DanceabilityBin"),
             [(mea("Avg Popularity"), "Avg popularity")], colors=[{"properties": {"fill": color(GREEN)}}],
             subtitle="Average popularity by danceability (0 = not danceable, 1 = very danceable)"),
        line(436, 196, 400, 250, "Very high energy songs are less popular", col("FactTrack", "EnergyBin"),
             [(mea("Avg Popularity"), "Avg popularity")], colors=[{"properties": {"fill": color(INK)}}],
             subtitle="Average popularity by energy (0-1)"),
        line(24, 458, 400, 250, "Fully acoustic songs are the least popular", col("FactTrack", "AcousticnessBin"),
             [(mea("Avg Popularity"), "Avg popularity")], colors=[{"properties": {"fill": color(GOLD)}}],
             subtitle="Average popularity by acousticness (0-1)"),
        line(436, 458, 400, 250, "Tempo hardly matters: every tempo band scores 35-40", col("FactTrack", "TempoBand"),
             [(mea("Avg Popularity"), "Avg popularity")], colors=[{"properties": {"fill": color(NAVY)}}],
             subtitle="Average popularity by tempo band (beats per minute)"),
        scatter(848, 196, 408, 512, "Genres that are more danceable are only a little more popular", (F_GENRE, "Genre"),
                (mea("Avg Danceability"), "Avg danceability"), (mea("Avg Popularity"), "Avg popularity"),
                subtitle="Each dot is a genre. Correlations above are all close to 0 (|r| < 0.1)"),
    ]
    return vs


def page_artists():
    vs = header("artists", "3  Artists", "Who are the top 10 artists by streams and by number of hits? Do a few artists get most of the streams?")
    vs += [
        card(24, 110, 196, 76, "Top 10 Artists Share", "Streams of the top 10 artists", GREEN),
        card(232, 110, 196, 76, "Artists for Half of Streams", "Artists that earn 50% of streams", GREEN),
        card(440, 110, 196, 76, "Artists with Streams", "Main artists in the list", INK),
        answer_box(648, 104, 608, 82, "The Weeknd and Bad Bunny lead in streams (23.9 bn and 23.8 bn), Bad Bunny has the most "
                   "hits (40 songs). Yes, streams are concentrated: 40 of 458 artists earn half of all streams."),
        bar(24, 196, 400, 512, "The Weeknd and Bad Bunny each have almost 24 bn streams", F_ARTIST,
            [(mea("Credited Streams"), "Streams")], sort=(mea("Credited Streams"), "Descending"),
            filters=[measure_filter("Top10Streams", "Artist Rank by Streams", 4, 10)], single_color=GREEN,
            subtitle="Top 10 artists by streams of all songs they are credited on"),
        bar(436, 196, 400, 512, "Bad Bunny, Taylor Swift and The Weeknd have the most hits", F_ARTIST,
            [(mea("Hits"), "Songs in the list")], sort=(mea("Hits"), "Descending"),
            filters=[measure_filter("Top10Hits", "Artist Rank by Hits", 4, 10)], single_color=INK,
            subtitle="Top 10 artists by number of songs in the 2023 most-streamed list"),
        line(848, 196, 408, 512, "A few artists get most of the streams: the top 46 (10%) earn 53%", col("DimArtist", "StreamsRank"),
             [(mea("Cumulative Streams Share"), "Share of all streams")], colors=[{"properties": {"fill": color(GREEN)}}],
             filters=[column_filter("RankLimit", "DimArtist", "StreamsRank", 4, 200)],
             subtitle="Running total of the share of streams, artists ranked 1, 2, 3 ... by streams"),
    ]
    return vs


CONTENT_COLOURS = {"Explicit": GREEN, "Clean": INK}


def page_explicit():
    vs = header("explicit", "4  Explicit songs", "Do explicit songs do better or worse than clean songs?")
    vs += [
        card(24, 110, 196, 76, "Avg Popularity Explicit", "Avg popularity, explicit", GREEN),
        card(232, 110, 196, 76, "Avg Popularity Clean", "Avg popularity, clean", INK),
        card(440, 110, 196, 76, "Hit Rate Explicit", "Hit rate, explicit", GREEN),
        card(648, 110, 196, 76, "Hit Rate Clean", "Hit rate, clean", INK),
        answer_box(856, 104, 400, 82, "Better on average: 42.1 vs 38.4 popularity, and twice the hit rate (10.5% vs 5.1%). "
                   "But it depends on the genre: in hip-hop and K-pop clean songs do better."),
        bar(24, 196, 300, 512, "Explicit songs score about 4 points higher", F_CONTENT, [(mea("Avg Popularity"), "Avg popularity")],
            kind="clusteredColumnChart", colors=series_colors(F_CONTENT, CONTENT_COLOURS)),
        donut(336, 196, 300, 250, "Only 1 song in 12 is explicit", F_CONTENT, (mea("Track Rows"), "Songs"),
              colors=series_colors(F_CONTENT, CONTENT_COLOURS)),
        bar(336, 458, 300, 250, "Explicit songs are twice as likely to be hits", F_CONTENT, [(mea("Hit Rate"), "Hit rate")],
            kind="clusteredColumnChart", colors=series_colors(F_CONTENT, CONTENT_COLOURS)),
        bar(648, 196, 608, 512, "Within genres the result changes: explicit wins in pop and R&B, loses in hip-hop and K-pop",
            F_GENRE, [(mea("Avg Popularity"), "Avg popularity")], kind="clusteredBarChart", series=(F_CONTENT, "Lyrics"),
            filters=[flt("SomeGenres", col("DimGenre", "GenreKey"), ["pop", "hip-hop", "dance", "rock", "latin", "edm", "r-n-b", "k-pop"])],
            colors=series_colors(F_CONTENT, CONTENT_COLOURS), subtitle="Average popularity in 8 big genres"),
    ]
    return vs


COLLAB_COLOURS = {"Solo": INK, "With featured artists": GREEN}


def page_featured():
    vs = header("featured", "5  Featured artists", "Do songs with featured artists get more streams or higher popularity than solo songs?")
    vs += [
        slicer(1040, 104, 216, 70, F_DECADE, "Release decade (streams)"),
        card(24, 110, 196, 76, "Avg Popularity Featured", "Avg popularity, featured", GREEN),
        card(232, 110, 196, 76, "Avg Popularity Solo", "Avg popularity, solo", INK),
        card(440, 110, 196, 76, "Median Streams Featured", "Median streams, featured", GREEN),
        card(648, 110, 196, 76, "Median Streams Solo", "Median streams, solo", INK),
        answer_box(856, 104, 176, 82, "Higher popularity, but fewer streams."),
        bar(24, 196, 400, 512, "Featured songs are slightly more popular (40.5 vs 38.1)", F_COLLAB,
            [(mea("Avg Popularity"), "Avg popularity")], kind="clusteredColumnChart", colors=series_colors(F_COLLAB, COLLAB_COLOURS),
            subtitle="Tracks dataset, popularity 0-100"),
        bar(436, 196, 400, 512, "...but solo hits get more streams (median 334 M vs 237 M)", F_COLLAB,
            [(mea("Avg Streams"), "Average streams"), (mea("Median Streams"), "Median streams")], kind="clusteredColumnChart",
            subtitle="Most-streamed 2023 list (952 songs)"),
        bar(848, 196, 408, 512, "Featured songs are mostly recent: collaborations took off after 2020", F_DECADE,
            [(mea("Songs"), "Songs")], kind="clusteredColumnChart", series=(F_COLLAB, "Type"),
            colors=series_colors(F_COLLAB, COLLAB_COLOURS), subtitle="Most-streamed songs by release decade"),
    ]
    return vs


def page_hits():
    vs = header("hits", "6  Hit songs", "How is a typical top-100 song different from an average song?")
    vs += [
        slicer(1040, 104, 216, 70, F_COLLAB, "Solo / featured"),
        card(24, 110, 196, 76, "Top 100 Avg Streams", "Top 100: average streams", GREEN),
        card(232, 110, 196, 76, "All Songs Avg Streams", "All 952: average streams", INK),
        card(440, 110, 196, 76, "Top 100 Avg Playlists", "Top 100: playlists per song", GREEN),
        card(648, 110, 196, 76, "Top 100 Avg Release Year", "Top 100: average release year", GREEN),
        answer_box(856, 104, 176, 82, "Older, in 4x more playlists; the sound is almost the same."),
        table(24, 196, 520, 512, "Top songs: most of the top 100 are older hits (2012 on average)",
              [(col("FactStream", "Rank"), "Rank"), (col("FactStream", "Track"), "Song"), (F_ARTIST, "Main artist"),
               (agg("FactStream", "Streams"), "Streams"), (col("FactStream", "ReleaseYear"), "Year"),
               (agg("FactStream", "SpotifyPlaylists"), "Playlists")], sort=(agg("FactStream", "Streams"), "Descending"),
              subtitle="Right-click an artist > Drill through > 3 Artists"),
        bar(556, 196, 360, 512, "Top-100 songs sound like the others: same energy, mood and acousticness", F_HITGROUP,
            [(mea("Avg Danceability %"), "Danceability"), (mea("Avg Energy %"), "Energy"), (mea("Avg Valence %"), "Valence"),
             (mea("Avg Acousticness %"), "Acousticness"), (mea("Avg Speechiness %"), "Speechiness")], kind="clusteredBarChart",
            subtitle="Average audio features (%), top 100 vs other songs"),
        decomp(928, 196, 328, 512, "Where the streams come from", (mea("Total Streams"), "Streams"),
               [(F_HITGROUP, "Group"), (F_COLLAB, "Solo / featured"), (F_MODE, "Mode")]),
    ]
    return vs


def page_extra():
    vs = header("extra", "7  Our questions", "Joining the datasets, playlists and song length")
    vs += [
        card(24, 110, 220, 76, "Matched Songs", "Songs found in both datasets", GREEN),
        card(256, 110, 220, 76, "Match Rate", "Match rate", GREEN),
        card(488, 110, 220, 76, "Corr Playlists and Streams", "Playlists vs streams (r)", INK),
        answer_box(720, 104, 536, 82, "Q7a: 302 of 952 songs (31.7%) matched on title + main artist. Q7b: playlists are the strongest "
                   "link to streams (r = 0.79). Q7c: songs of 3-4 minutes are the most popular."),
        scatter(24, 196, 520, 512, "Songs in more playlists get many more streams (r = 0.79)", (col("FactStream", "Track"), "Song"),
                (agg("FactStream", "SpotifyPlaylists"), "Spotify playlists"), (agg("FactStream", "Streams"), "Streams"),
                colors=[{"properties": {"fill": color(GREEN)}}],
                subtitle="Each dot is a most-streamed song. Hover to see the song"),
        bar(556, 196, 340, 512, "Songs of 3-4 minutes are the most popular", col("FactTrack", "DurationBand"),
            [(mea("Avg Popularity"), "Avg popularity")], kind="clusteredColumnChart", single_color=INK,
            sort=(col("FactTrack", "DurationBand"), "Ascending"), subtitle="Tracks dataset, average popularity by length"),
        scatter(908, 196, 348, 512, "Matched songs: more streams goes with higher popularity, but loosely",
                (col("FactStream", "Track"), "Song"), (agg("FactStream", "MatchedPopularity", 1), "Popularity (tracks dataset)"),
                (agg("FactStream", "Streams"), "Streams"), filters=[column_filter("OnlyMatched", "FactStream", "Matched", 0, 1)],
                colors=[{"properties": {"fill": color(INK)}}], subtitle="302 songs found in both datasets"),
    ]
    return vs


BUILDERS = {"home": page_home, "genres": page_genres, "features": page_features, "artists": page_artists,
            "explicit": page_explicit, "featured": page_featured, "hits": page_hits, "extra": page_extra}


def add_tooltips(v, fields):
    v["visual"]["query"]["queryState"]["Tooltips"] = roles(Tooltips=fields)["Tooltips"]
    return v


def page_json(key, display):
    p = {"$schema": f"{SCHEMA}/page/{V_PAGE}/schema.json", "name": pid(key), "displayName": display,
         "displayOption": "FitToPage", "height": H, "width": W,
         "objects": {"background": [{"properties": {"color": color(PAPER), "transparency": lit(0.0)}}],
                     "outspace": [{"properties": {"color": color(PAPER)}}]}}
    filters = []
    if key == "artists":
        # Drill-through target: right-click an artist (e.g. in the table on page 6) > Drill through > 3 Artists
        p["pageBinding"] = {"name": "ArtistDrill", "type": "Drillthrough",
                            "parameters": [{"name": "ArtistParam", "boundFilter": "ArtistDrillFilter", "fieldExpr": F_ARTIST}],
                            "acceptsFilterContext": "None"}
        filters.append({"name": "ArtistDrillFilter", "field": F_ARTIST, "type": "Categorical", "howCreated": "Drillthrough"})
    if filters:
        p["filterConfig"] = {"filters": filters}
    return p


def build_page(key):
    vs = BUILDERS[key]()
    # custom tooltips (extra fields shown when hovering)
    for v in vs:
        t = v["visual"].get("visualContainerObjects", {}).get("title", [{}])[0].get("properties", {}).get("text", {})
        text = t.get("expr", {}).get("Literal", {}).get("Value", "")
        if v["visual"]["visualType"] == "scatterChart" and "playlists" in text:
            add_tooltips(v, [(col("FactStream", "Artists"), "Artists"), (col("FactStream", "ReleaseYear"), "Year"),
                             (col("FactStream", "Rank"), "Rank")])
        if v["visual"]["visualType"] == "scatterChart" and "danceable" in text:
            add_tooltips(v, [(mea("Track Rows"), "Songs"), (mea("Hit Rate"), "Hit rate"), (mea("Avg Energy"), "Avg energy")])
    return vs


def write():
    pages_dir = DEFN / "pages"
    keep = {}
    if pages_dir.exists():
        for vj in pages_dir.glob("*/visuals/*/visual.json"):
            if json.loads(vj.read_text(encoding="utf-8"))["visual"]["visualType"] in ("bookmarkNavigator",):
                keep[vj.parent.relative_to(pages_dir)] = vj.read_text(encoding="utf-8")
        shutil.rmtree(pages_dir)
    pages_dir.mkdir(parents=True)
    count, types = 0, set()
    for key, display in PAGES:
        pdir = pages_dir / pid(key)
        (pdir / "visuals").mkdir(parents=True)
        (pdir / "page.json").write_text(json.dumps(page_json(key, display), indent=2), encoding="utf-8")
        for i, v in enumerate(build_page(key)):
            name = nid(key, str(i))
            v = {"$schema": f"{SCHEMA}/visualContainer/{V_VISUAL}/schema.json", "name": name, **v}
            v["position"]["tabOrder"] = i
            vdir = pdir / "visuals" / name
            vdir.mkdir()
            (vdir / "visual.json").write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8")
            if v["visual"]["visualType"] not in ("shape", "textbox", "actionButton"):
                count += 1
                types.add(v["visual"]["visualType"])
    for rel, txt in keep.items():
        (pages_dir / rel).mkdir(parents=True, exist_ok=True)
        (pages_dir / rel / "visual.json").write_text(txt, encoding="utf-8")
    (pages_dir / "pages.json").write_text(json.dumps({
        "$schema": f"{SCHEMA}/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [pid(k) for k, _ in PAGES], "activePageName": pid("home")}, indent=2), encoding="utf-8")
    print(f"{len(PAGES)} pages, {count} data visuals, types: {sorted(types)}")


if __name__ == "__main__":
    write()

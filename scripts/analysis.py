"""Recompute every headline number of the Spotify report from the raw files.

1. An independent check of the Power BI measures (numbers must match).
2. Writes docs/data.json used by the study-guide website.
Run:  python scripts/analysis.py
"""
import csv
import json
import math
import re
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def norm(s):
    """Same as the Power Query function fnMatchKey: lower case, cut at " (", " [" or " - ",
    then keep only the letters a-z and the digits 0-9."""
    s = s.lower()
    for d in (" (", " [", " - "):
        s = s.split(d)[0]
    return "".join(c for c in s if "a" <= c <= "z" or "0" <= c <= "9")


def pearson(xs, ys):
    mx, my = st.mean(xs), st.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else 0


# ---------- tracks (Kaggle Spotify Tracks Dataset) ----------
rows = list(csv.DictReader(open(RAW / "spotify_tracks.csv", encoding="utf-8")))
raw_rows = len(rows)
seen, tg = set(), []
for r in rows:
    # cleaning (same as Power Query): drop rows without id/artist and popularity 0, remove duplicate track+genre rows
    if not r["track_id"] or not r["artists"] or int(r["popularity"]) == 0:
        continue
    k = (r["track_id"], r["track_genre"])
    if k in seen:
        continue
    seen.add(k)
    tg.append(r)
T = tg  # every analysis uses the track x genre rows (a song in two genres counts once in each)
for r in T:
    r["pop"] = int(r["popularity"])
    r["artists_list"] = [a.strip() for a in r["artists"].split(";") if a.strip()]
    r["featured"] = len(r["artists_list"]) > 1
    r["exp"] = r["explicit"] == "True"
FEATS = ["danceability", "energy", "valence", "acousticness", "speechiness", "instrumentalness", "liveness"]

out = {"counts": {"raw_rows": raw_rows, "track_genre_rows": len(tg), "unique_tracks": len({r["track_id"] for r in T}), "genres": len({r['track_genre'] for r in tg})}}

# Q1 genres (track x genre rows)
g = defaultdict(list)
for r in tg:
    g[r["track_genre"]].append(int(r["popularity"]))
genres = sorted(({"genre": k, "songs": len(v), "avg_pop": round(st.mean(v), 2), "hit_rate": round(sum(p >= 70 for p in v) / len(v), 4)}
                 for k, v in g.items()), key=lambda x: -x["avg_pop"])
out["genres"] = genres

# Q2 audio features vs popularity (unique tracks, songs with popularity > 0 to avoid unlisted duplicates)
listed = T
corr = {f: round(pearson([float(r[f]) for r in listed], [r["pop"] for r in listed]), 3) for f in FEATS + ["tempo", "loudness", "duration_ms"]}
bins = {}
for f in ["danceability", "energy", "valence", "acousticness"]:
    b = defaultdict(list)
    for r in listed:
        b[min(9, int(float(r[f]) * 10))].append(r["pop"])
    bins[f] = [{"bin": i / 10, "avg_pop": round(st.mean(b[i]), 2), "n": len(b[i])} for i in range(10) if b[i]]
tb = defaultdict(list)
for r in listed:
    t = float(r["tempo"])
    if t > 0:
        tb[min(200, int(t // 20) * 20)].append(r["pop"])
bins["tempo"] = [{"bin": k, "avg_pop": round(st.mean(v), 2), "n": len(v)} for k, v in sorted(tb.items()) if len(v) > 50]
out["features"] = {"corr": corr, "bins": bins, "n": len(listed)}

# ---------- most streamed 2023 ----------
S = []
for r in csv.DictReader(open(RAW / "spotify_2023_most_streamed.csv", encoding="utf-8-sig")):
    if not r["streams"].isdigit():
        continue  # one corrupted row
    r["streams"] = int(r["streams"])
    r["artists_list"] = [a.strip() for a in r["artist(s)_name"].split(",") if a.strip()]
    r["primary"] = r["artists_list"][0]
    r["featured"] = int(r["artist_count"]) > 1
    S.append(r)
S.sort(key=lambda r: -r["streams"])
for i, r in enumerate(S):
    r["rank"] = i + 1
total = sum(r["streams"] for r in S)

# Q3 artists: streams credited to every credited artist (an artist's songs incl. features) and to the primary artist
art_streams, art_hits = defaultdict(int), Counter()
for r in S:
    for a in r["artists_list"]:
        art_streams[a] += r["streams"]
        art_hits[a] += 1
prim = defaultdict(int)
for r in S:
    prim[r["primary"]] += r["streams"]
top_streams = sorted(art_streams.items(), key=lambda x: -x[1])[:10]
top_hits = art_hits.most_common(10)
ps = sorted(prim.values(), reverse=True)
cum, pareto = 0, []
for i, v in enumerate(ps):
    cum += v
    pareto.append(round(cum / total, 4))
n_art = len(ps)
share_top10 = pareto[9]
artists_for_half = next(i + 1 for i, p in enumerate(pareto) if p >= 0.5)
out["artists"] = {"top_streams": [{"artist": a, "streams": v} for a, v in top_streams],
                  "top_hits": [{"artist": a, "hits": v} for a, v in top_hits],
                  "n_primary_artists": n_art, "top10_share": share_top10, "artists_for_half": artists_for_half,
                  "top10pct_share": pareto[max(0, round(n_art * 0.1) - 1)],
                  "pareto": [pareto[i] for i in range(0, n_art, max(1, n_art // 100))]}

# Q4 explicit (tracks dataset)
ex = {k: [r["pop"] for r in listed if r["exp"] == k] for k in (True, False)}
out["explicit"] = {"explicit": {"n": len(ex[True]), "avg_pop": round(st.mean(ex[True]), 2), "hit_rate": round(sum(p >= 70 for p in ex[True]) / len(ex[True]), 4)},
                   "clean": {"n": len(ex[False]), "avg_pop": round(st.mean(ex[False]), 2), "hit_rate": round(sum(p >= 70 for p in ex[False]) / len(ex[False]), 4)}}
ex_g = []
for gname in ["pop", "hip-hop", "dance", "rock", "latin", "edm", "r-n-b", "k-pop"]:
    rr = [r for r in tg if r["track_genre"] == gname]
    e = [int(r["popularity"]) for r in rr if r["explicit"] == "True"]
    c = [int(r["popularity"]) for r in rr if r["explicit"] != "True"]
    if e and c:
        ex_g.append({"genre": gname, "explicit": round(st.mean(e), 1), "clean": round(st.mean(c), 1), "n_exp": len(e)})
out["explicit"]["by_genre"] = ex_g

# Q5 featured vs solo
fs = {k: [r["pop"] for r in listed if r["featured"] == k] for k in (True, False)}
ss = {k: [r["streams"] for r in S if r["featured"] == k] for k in (True, False)}
out["featured"] = {"popularity": {"featured": round(st.mean(fs[True]), 2), "solo": round(st.mean(fs[False]), 2), "n_featured": len(fs[True]), "n_solo": len(fs[False])},
                   "streams": {"featured_avg": round(st.mean(ss[True])), "solo_avg": round(st.mean(ss[False])),
                               "featured_median": round(st.median(ss[True])), "solo_median": round(st.median(ss[False])),
                               "n_featured": len(ss[True]), "n_solo": len(ss[False])}}

# Q6 hits: top 100 by streams vs all 953
F2 = ["danceability_%", "energy_%", "valence_%", "acousticness_%", "speechiness_%", "bpm", "in_spotify_playlists"]
def avg(rs, f):
    return round(st.mean(float(str(r[f]).replace(",", "")) for r in rs), 1)
top100 = S[:100]
out["hits"] = {"streams": {f: {"top100": avg(top100, f), "all": avg(S, f)} for f in F2},
               "top100_avg_streams": round(st.mean(r["streams"] for r in top100)), "all_avg_streams": round(st.mean(r["streams"] for r in S)),
               "top100_avg_year": round(st.mean(int(r["released_year"]) for r in top100), 1), "all_avg_year": round(st.mean(int(r["released_year"]) for r in S), 1)}
tp = sorted(listed, key=lambda r: -r["pop"])[:100]
out["hits"]["popularity"] = {f: {"top100": round(st.mean(float(r[f]) for r in tp), 3), "all": round(st.mean(float(r[f]) for r in listed), 3)}
                             for f in ["danceability", "energy", "valence", "acousticness", "speechiness"]}
out["hits"]["popularity"]["explicit_share"] = {"top100": round(sum(r["exp"] for r in tp) / 100, 2), "all": round(sum(r["exp"] for r in listed) / len(listed), 3)}

# Join: title + primary artist
idx = defaultdict(list)
for r in T:
    idx[(norm(r["track_name"]), norm(r["artists_list"][0]))].append(r)
matched = []
for r in S:
    k = (norm(r["track_name"]), norm(r["primary"]))
    if k in idx:
        best = max(idx[k], key=lambda x: x["pop"])
        matched.append((r, best))
out["join"] = {"most_streamed": len(S), "matched": len(matched), "rate": round(len(matched) / len(S), 3),
               "corr_streams_popularity": round(pearson([math.log10(a["streams"]) for a, b in matched], [b["pop"] for a, b in matched]), 3)}

# Q7 own: playlists vs streams, song length
out["extra"] = {"corr_playlists_streams": round(pearson([int(r["in_spotify_playlists"]) for r in S], [r["streams"] for r in S]), 3),
                "corr_duration_pop": corr["duration_ms"]}
db = defaultdict(list)
for r in listed:
    m = int(r["duration_ms"]) / 60000
    db[min(7, max(1, int(m)))].append(r["pop"])
out["extra"]["duration_bins"] = [{"minutes": k, "avg_pop": round(st.mean(v), 2), "n": len(v)} for k, v in sorted(db.items())]
yb = Counter(int(r["released_year"]) // 5 * 5 for r in S)
out["extra"]["release_5y"] = sorted(yb.items())
out["top_songs"] = [{"rank": r["rank"], "track": r["track_name"], "artist": r["artist(s)_name"], "streams": r["streams"], "year": r["released_year"]} for r in S[:15]]
out["total_streams"] = total

(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "data.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")

print("counts", out["counts"])
print("top genres by pop", [(x["genre"], x["avg_pop"], x["songs"]) for x in genres[:8]])
print("bottom genres", [(x["genre"], x["avg_pop"]) for x in genres[-5:]])
print("songs per genre min/max", min(x["songs"] for x in genres), max(x["songs"] for x in genres))
print("corr", corr)
print("artists top streams", top_streams[:10])
print("artists top hits", top_hits)
print("primary artists", n_art, "top10 share", share_top10, "artists for half", artists_for_half, "top10% share", out["artists"]["top10pct_share"])
print("explicit", out["explicit"])
print("featured", out["featured"])
print("hits", out["hits"])
print("join", out["join"])
print("extra", {k: v for k, v in out["extra"].items()})

"""Model definition for the Spotify report: tables (columns + Power Query), relationships and DAX measures.
Used by build_model.py."""
S, I, D, F, B = "string", "int64", "dateTime", "double", "boolean"

TABLES = {}

TABLES["FactTrack"] = dict(
    description="Fact table. One row per track per genre (Spotify Tracks Dataset after cleaning, 97,706 rows).",
    columns=[
        ("TrackRowKey", I, dict(hidden=True, summarizeBy="none")), ("TrackID", S, {}), ("Track", S, {}), ("Album", S, {}),
        ("Artists", S, {}), ("ArtistKey", S, dict(hidden=True)), ("GenreKey", S, dict(hidden=True)),
        ("KeyKey", S, dict(hidden=True)), ("Collab", S, dict(hidden=True)), ("Content", S, dict(hidden=True)),
        ("MatchKey", S, dict(hidden=True)),
        ("Popularity", I, dict(summarizeBy="average")), ("IsHit", I, {}), ("ArtistCount", I, dict(summarizeBy="average")),
        ("DurationMin", F, dict(formatString="0.00", summarizeBy="average")),
        ("DurationBand", S, dict(sortByColumn="DurationBandOrder")), ("DurationBandOrder", I, dict(hidden=True, summarizeBy="none")),
        ("Danceability", F, dict(formatString="0.000", summarizeBy="average")), ("Energy", F, dict(formatString="0.000", summarizeBy="average")),
        ("Valence", F, dict(formatString="0.000", summarizeBy="average")), ("Acousticness", F, dict(formatString="0.000", summarizeBy="average")),
        ("Speechiness", F, dict(formatString="0.000", summarizeBy="average")), ("Instrumentalness", F, dict(formatString="0.000", summarizeBy="average")),
        ("Liveness", F, dict(formatString="0.000", summarizeBy="average")), ("Loudness", F, dict(formatString="0.0", summarizeBy="average")),
        ("Tempo", F, dict(formatString="0.0", summarizeBy="average")),
        ("DanceabilityBin", F, dict(formatString="0.0", summarizeBy="none")), ("EnergyBin", F, dict(formatString="0.0", summarizeBy="none")),
        ("ValenceBin", F, dict(formatString="0.0", summarizeBy="none")), ("AcousticnessBin", F, dict(formatString="0.0", summarizeBy="none")),
        ("TempoBand", I, dict(summarizeBy="none")),
    ],
    m="""
let
    Source = Tracks_Clean,
    Renamed = Table.RenameColumns(Source, {{"track_id", "TrackID"}, {"track_name", "Track"}, {"album_name", "Album"}, {"artists", "Artists"}, {"track_genre", "GenreKey"}, {"popularity", "Popularity"}, {"danceability", "Danceability"}, {"energy", "Energy"}, {"valence", "Valence"}, {"acousticness", "Acousticness"}, {"speechiness", "Speechiness"}, {"instrumentalness", "Instrumentalness"}, {"liveness", "Liveness"}, {"loudness", "Loudness"}, {"tempo", "Tempo"}}),
    Kept = Table.SelectColumns(Renamed, {"TrackID", "Track", "Album", "Artists", "ArtistKey", "GenreKey", "KeyKey", "Collab", "Content", "MatchKey", "Popularity", "IsHit", "ArtistCount", "DurationMin", "DurationBand", "DurationBandOrder", "Danceability", "Energy", "Valence", "Acousticness", "Speechiness", "Instrumentalness", "Liveness", "Loudness", "Tempo", "DanceabilityBin", "EnergyBin", "ValenceBin", "AcousticnessBin", "TempoBand"}),
    AddedKey = Table.AddIndexColumn(Kept, "TrackRowKey", 1, 1, Int64.Type)
in
    AddedKey""")

TABLES["FactStream"] = dict(
    description="Fact table. One row per song in the 2023 most-streamed list (952 songs after cleaning).",
    columns=[
        ("Rank", I, dict(summarizeBy="none")), ("Track", S, {}), ("Artists", S, {}), ("ArtistKey", S, dict(hidden=True)),
        ("KeyKey", S, dict(hidden=True)), ("Collab", S, dict(hidden=True)), ("MatchKey", S, dict(hidden=True)),
        ("ArtistCount", I, dict(summarizeBy="average")), ("ReleaseDate", D, dict(formatString="dd mmm yyyy")),
        ("ReleaseYear", I, dict(summarizeBy="none")), ("Streams", I, dict(formatString="#,0")),
        ("SpotifyPlaylists", I, dict(formatString="#,0")), ("SpotifyCharts", I, {}), ("ApplePlaylists", I, {}),
        ("DeezerPlaylists", I, {}), ("ShazamCharts", I, {}), ("BPM", I, dict(summarizeBy="average")),
        ("Danceability", I, dict(summarizeBy="average")), ("Energy", I, dict(summarizeBy="average")),
        ("Valence", I, dict(summarizeBy="average")), ("Acousticness", I, dict(summarizeBy="average")),
        ("Speechiness", I, dict(summarizeBy="average")), ("HitGroup", S, {}),
        ("MatchedPopularity", I, dict(summarizeBy="average")), ("Matched", I, {}),
    ],
    m="""
let
    Source = Streams_Clean,
    // join to the tracks dataset on song title + main artist (there is no shared ID); keep the highest popularity per key
    TrackKeys = Table.Group(Tracks_Clean, {"MatchKey"}, {{"MatchedPopularity", each List.Max([popularity]), Int64.Type}}),
    Merged = Table.NestedJoin(Source, {"MatchKey"}, TrackKeys, {"MatchKey"}, "T", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Merged, "T", {"MatchedPopularity"}),
    AddedMatched = Table.AddColumn(Expanded, "Matched", each if [MatchedPopularity] = null then 0 else 1, Int64.Type),
    Kept = Table.SelectColumns(AddedMatched, {"Rank", "Track", "Artists", "ArtistKey", "KeyKey", "Collab", "MatchKey", "ArtistCount", "ReleaseDate", "ReleaseYear", "Streams", "SpotifyPlaylists", "SpotifyCharts", "ApplePlaylists", "DeezerPlaylists", "ShazamCharts", "BPM", "Danceability", "Energy", "Valence", "Acousticness", "Speechiness", "HitGroup", "MatchedPopularity", "Matched"}),
    Typed = Table.TransformColumnTypes(Kept, {{"MatchedPopularity", Int64.Type}})
in
    Typed""")

TABLES["FactSongArtist"] = dict(
    description="Fact table. One row per credited artist per most-streamed song (a song with 3 artists gives 3 rows).",
    columns=[("SongArtistKey", I, dict(hidden=True, summarizeBy="none")), ("Rank", I, dict(summarizeBy="none")), ("Track", S, {}),
             ("ArtistName", S, {}), ("ArtistKey", S, dict(hidden=True)), ("ReleaseYear", I, dict(summarizeBy="none")),
             ("Streams", I, dict(formatString="#,0"))],
    m="""
let
    Source = Table.SelectColumns(Streams_Clean, {"Rank", "Track", "Artists", "ReleaseYear", "Streams"}),
    AddedList = Table.AddColumn(Source, "ArtistName", each List.Transform(Text.Split([Artists], ","), Text.Trim)),
    Expanded = Table.ExpandListColumn(AddedList, "ArtistName"),
    RemovedEmpty = Table.SelectRows(Expanded, each [ArtistName] <> null and [ArtistName] <> ""),
    AddedKey = Table.AddColumn(RemovedEmpty, "ArtistKey", each let k = fnMatchKey([ArtistName]) in if k = "" then Text.Lower([ArtistName]) else k, type text),
    Removed = Table.RemoveColumns(AddedKey, {"Artists"}),
    Typed = Table.TransformColumnTypes(Removed, {{"ArtistName", type text}}),
    AddedIndex = Table.AddIndexColumn(Typed, "SongArtistKey", 1, 1, Int64.Type)
in
    AddedIndex""")

TABLES["DimArtist"] = dict(
    description="Dimension. One row per artist (both datasets), with the artist's rank by total streams as main artist.",
    columns=[("ArtistKey", S, {}), ("Artist", S, {}), ("StreamsRank", I, dict(summarizeBy="none"))],
    m="""
let
    FromStreams = Table.RenameColumns(Table.SelectColumns(FactSongArtist, {"ArtistKey", "ArtistName"}), {{"ArtistName", "Artist"}}),
    FromStreamsMain = Table.RenameColumns(Table.SelectColumns(Streams_Clean, {"ArtistKey", "PrimaryArtist"}), {{"PrimaryArtist", "Artist"}}),
    FromTracks = Table.RenameColumns(Table.SelectColumns(Tracks_Clean, {"ArtistKey", "PrimaryArtist"}), {{"PrimaryArtist", "Artist"}}),
    // streams names first so their spelling wins when both datasets have the artist
    Combined = Table.Combine({FromStreams, FromStreamsMain, FromTracks}),
    Grouped = Table.Group(Combined, {"ArtistKey"}, {{"Artist", each List.First([Artist]), type text}}),
    MainStreams = Table.Group(Streams_Clean, {"ArtistKey"}, {{"MainStreams", each List.Sum([Streams]), Int64.Type}}),
    SortedStreams = Table.Sort(MainStreams, {{"MainStreams", Order.Descending}}),
    Ranked = Table.AddIndexColumn(SortedStreams, "StreamsRank", 1, 1, Int64.Type),
    Merged = Table.ExpandTableColumn(Table.NestedJoin(Grouped, {"ArtistKey"}, Ranked, {"ArtistKey"}, "R", JoinKind.LeftOuter), "R", {"StreamsRank"}),
    Typed = Table.TransformColumnTypes(Merged, {{"StreamsRank", Int64.Type}})
in
    Typed""")

TABLES["DimGenre"] = dict(
    description="Dimension. The 114 genres of the tracks dataset.",
    columns=[("GenreKey", S, {}), ("Genre", S, {})],
    m="""
let
    Source = Table.Distinct(Table.SelectColumns(Tracks_Clean, {"track_genre"})),
    Renamed = Table.RenameColumns(Source, {{"track_genre", "GenreKey"}}),
    AddedName = Table.AddColumn(Renamed, "Genre", each Text.Proper(Text.Replace([GenreKey], "-", " ")), type text)
in
    AddedName""")

TABLES["DimKey"] = dict(
    description="Dimension. Musical key and mode (shared by both datasets).",
    columns=[("KeyKey", S, {}), ("Note", S, {}), ("Mode", S, {}), ("KeyOrder", I, dict(hidden=True, summarizeBy="none"))],
    m="""
let
    Notes = {"C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"},
    Rows = List.Combine(List.Transform({0..11}, (i) => {{Notes{i} & "-Major", Notes{i}, "Major", i * 2 + 1}, {Notes{i} & "-Minor", Notes{i}, "Minor", i * 2 + 2}})),
    AsTable = #table(type table [KeyKey = text, Note = text, Mode = text, KeyOrder = Int64.Type], Rows & {{"Unknown", "Unknown", "Unknown", 99}})
in
    AsTable""")

TABLES["DimCollab"] = dict(
    description="Dimension. Solo song or song with featured artists (shared by both datasets).",
    columns=[("Collab", S, dict(sortByColumn="CollabOrder")), ("CollabOrder", I, dict(hidden=True, summarizeBy="none"))],
    m="""
let
    Source = #table(type table [Collab = text, CollabOrder = Int64.Type], {{"Solo", 1}, {"With featured artists", 2}})
in
    Source""")

TABLES["DimContent"] = dict(
    description="Dimension. Explicit or clean lyrics (tracks dataset).",
    columns=[("Content", S, {})],
    m="""
let
    Source = #table(type table [Content = text], {{"Clean"}, {"Explicit"}})
in
    Source""")

TABLES["DimReleaseYear"] = dict(
    description="Dimension. Release years of the most-streamed songs, with the decade.",
    columns=[("ReleaseYear", I, dict(summarizeBy="none")), ("Decade", S, dict(sortByColumn="DecadeOrder")),
             ("DecadeOrder", I, dict(hidden=True, summarizeBy="none"))],
    m="""
let
    Source = Table.FromList({1930..2023}, Splitter.SplitByNothing(), type table [ReleaseYear = Int64.Type]),
    AddedDecadeOrder = Table.AddColumn(Source, "DecadeOrder", each Number.RoundDown([ReleaseYear] / 10) * 10, Int64.Type),
    AddedDecade = Table.AddColumn(AddedDecadeOrder, "Decade", each Text.From([DecadeOrder]) & "s", type text)
in
    AddedDecade""")

RELATIONSHIPS = [
    ("FactTrack", "GenreKey", "DimGenre", "GenreKey"),
    ("FactTrack", "ArtistKey", "DimArtist", "ArtistKey"),
    ("FactTrack", "KeyKey", "DimKey", "KeyKey"),
    ("FactTrack", "Collab", "DimCollab", "Collab"),
    ("FactTrack", "Content", "DimContent", "Content"),
    ("FactStream", "ArtistKey", "DimArtist", "ArtistKey"),
    ("FactStream", "KeyKey", "DimKey", "KeyKey"),
    ("FactStream", "Collab", "DimCollab", "Collab"),
    ("FactStream", "ReleaseYear", "DimReleaseYear", "ReleaseYear"),
    ("FactSongArtist", "ArtistKey", "DimArtist", "ArtistKey"),
    ("FactSongArtist", "ReleaseYear", "DimReleaseYear", "ReleaseYear"),
]


def corr(col, other="Popularity", table="FactTrack"):
    return f"""
VAR MeanX = AVERAGE ( {table}[{col}] )
VAR MeanY = AVERAGE ( {table}[{other}] )
VAR Cov = SUMX ( {table}, ( {table}[{col}] - MeanX ) * ( {table}[{other}] - MeanY ) )
VAR SdX = SQRT ( SUMX ( {table}, ( {table}[{col}] - MeanX ) ^ 2 ) )
VAR SdY = SQRT ( SUMX ( {table}, ( {table}[{other}] - MeanY ) ^ 2 ) )
RETURN
    DIVIDE ( Cov, SdX * SdY )"""


MEASURES = [
    # ---- tracks ----
    ("1 Tracks", "Track Rows", "#,0", "COUNTROWS ( FactTrack )", "Track x genre rows (a song in two genres counts once in each)."),
    ("1 Tracks", "Unique Tracks", "#,0", "DISTINCTCOUNT ( FactTrack[TrackID] )", "Different songs (Spotify track IDs)."),
    ("1 Tracks", "Genres", "0", "DISTINCTCOUNT ( FactTrack[GenreKey] )", ""),
    ("1 Tracks", "Avg Popularity", "0.0", "AVERAGE ( FactTrack[Popularity] )", "Spotify popularity score, 0-100."),
    ("1 Tracks", "Median Popularity", "0", "MEDIAN ( FactTrack[Popularity] )", ""),
    ("1 Tracks", "Hit Rows", "#,0", "CALCULATE ( [Track Rows], FactTrack[IsHit] = 1 ) + 0", "Tracks with popularity 70 or more."),
    ("1 Tracks", "Hit Rate", "0.0%", "DIVIDE ( [Hit Rows], [Track Rows] )", "Share of tracks with popularity 70+."),
    ("1 Tracks", "Genre Popularity Rank", "0", """
IF (
    HASONEVALUE ( DimGenre[GenreKey] ),
    RANKX ( ALL ( DimGenre ), [Avg Popularity], , DESC, DENSE )
)""", "Ranking: 1 = genre with the highest average popularity."),
    ("1 Tracks", "Genre Size Rank", "0", """
IF (
    HASONEVALUE ( DimGenre[GenreKey] ),
    RANKX ( ALL ( DimGenre ), [Track Rows], , DESC, DENSE )
)""", "Ranking: 1 = genre with the most songs."),
    ("1 Tracks", "Avg Duration (min)", "0.00", "AVERAGE ( FactTrack[DurationMin] )", ""),
    # ---- audio features ----
    ("2 Audio features", "Avg Danceability", "0.000", "AVERAGE ( FactTrack[Danceability] )", ""),
    ("2 Audio features", "Avg Energy", "0.000", "AVERAGE ( FactTrack[Energy] )", ""),
    ("2 Audio features", "Avg Valence", "0.000", "AVERAGE ( FactTrack[Valence] )", "Valence = how happy/positive a song sounds (0-1)."),
    ("2 Audio features", "Avg Acousticness", "0.000", "AVERAGE ( FactTrack[Acousticness] )", ""),
    ("2 Audio features", "Avg Tempo", "0.0", "AVERAGE ( FactTrack[Tempo] )", "Beats per minute."),
    ("2 Audio features", "Corr Danceability", "+0.000;-0.000;0.000", corr("Danceability"), "Pearson correlation with popularity (-1 to +1)."),
    ("2 Audio features", "Corr Energy", "+0.000;-0.000;0.000", corr("Energy"), ""),
    ("2 Audio features", "Corr Valence", "+0.000;-0.000;0.000", corr("Valence"), ""),
    ("2 Audio features", "Corr Acousticness", "+0.000;-0.000;0.000", corr("Acousticness"), ""),
    ("2 Audio features", "Corr Tempo", "+0.000;-0.000;0.000", corr("Tempo"), ""),
    ("2 Audio features", "Corr Instrumentalness", "+0.000;-0.000;0.000", corr("Instrumentalness"), ""),
    # ---- streams and artists ----
    ("3 Streams and artists", "Songs", "#,0", "COUNTROWS ( FactStream )", "Songs in the 2023 most-streamed list."),
    ("3 Streams and artists", "Total Streams", "#,0", "SUM ( FactStream[Streams] )", "Total Spotify streams."),
    ("3 Streams and artists", "Avg Streams", "#,0", "AVERAGE ( FactStream[Streams] )", "Average streams per song."),
    ("3 Streams and artists", "Median Streams", "#,0", "MEDIAN ( FactStream[Streams] )", ""),
    ("3 Streams and artists", "Credited Streams", "#,0", "SUM ( FactSongArtist[Streams] )", "Streams of every song an artist is credited on (main or featured)."),
    ("3 Streams and artists", "Hits", "0", "COUNTROWS ( FactSongArtist )", "Number of most-streamed songs the artist is credited on."),
    ("3 Streams and artists", "Artist Rank by Streams", "0", """
IF (
    HASONEVALUE ( DimArtist[ArtistKey] ) && NOT ISBLANK ( [Credited Streams] ),
    RANKX ( FILTER ( ALL ( DimArtist ), NOT ISBLANK ( [Credited Streams] ) ), [Credited Streams], , DESC, SKIP )
)""", "Ranking of artists by credited streams."),
    ("3 Streams and artists", "Artist Rank by Hits", "0", """
IF (
    HASONEVALUE ( DimArtist[ArtistKey] ) && NOT ISBLANK ( [Credited Streams] ),
    RANKX ( FILTER ( ALL ( DimArtist ), NOT ISBLANK ( [Credited Streams] ) ), [Hits], , DESC, SKIP )
)""", ""),
    ("3 Streams and artists", "Streams Share", "0.0%", "DIVIDE ( [Total Streams], CALCULATE ( [Total Streams], ALL ( DimArtist ) ) )", "Share of all streams (main artist)."),
    ("3 Streams and artists", "Cumulative Streams Share", "0%", """
VAR CurrentRank = MAX ( DimArtist[StreamsRank] )
VAR Upto =
    CALCULATE (
        [Total Streams],
        FILTER ( ALL ( DimArtist ), DimArtist[StreamsRank] <= CurrentRank )
    )
RETURN
    IF ( NOT ISBLANK ( CurrentRank ), DIVIDE ( Upto, CALCULATE ( [Total Streams], ALL ( DimArtist ) ) ) )""",
     "Running total: share of all streams earned by the artists ranked 1 to N (Pareto curve)."),
    ("3 Streams and artists", "Top 10 Artists Share", "0%", """
DIVIDE (
    CALCULATE ( [Total Streams], FILTER ( ALL ( DimArtist ), DimArtist[StreamsRank] <= 10 ) ),
    CALCULATE ( [Total Streams], ALL ( DimArtist ) )
)""", "Share of streams earned by the 10 biggest main artists."),
    ("3 Streams and artists", "Artists with Streams", "0", "CALCULATE ( DISTINCTCOUNT ( FactStream[ArtistKey] ), ALL ( DimArtist ) )", "Number of different main artists."),
    ("3 Streams and artists", "Artists for Half of Streams", "0", """
MINX (
    FILTER ( ALL ( DimArtist ), NOT ISBLANK ( DimArtist[StreamsRank] ) && [Cumulative Streams Share] >= 0.5 ),
    DimArtist[StreamsRank]
)""", "How many main artists together earn 50% of all streams."),
    # ---- explicit ----
    ("4 Explicit", "Avg Popularity Explicit", "0.0", 'CALCULATE ( [Avg Popularity], DimContent[Content] = "Explicit" )', ""),
    ("4 Explicit", "Avg Popularity Clean", "0.0", 'CALCULATE ( [Avg Popularity], DimContent[Content] = "Clean" )', ""),
    ("4 Explicit", "Explicit Popularity Gap", "+0.0;-0.0;0.0", "[Avg Popularity Explicit] - [Avg Popularity Clean]", "Positive = explicit songs are more popular."),
    ("4 Explicit", "Hit Rate Explicit", "0.0%", 'CALCULATE ( [Hit Rate], DimContent[Content] = "Explicit" )', ""),
    ("4 Explicit", "Hit Rate Clean", "0.0%", 'CALCULATE ( [Hit Rate], DimContent[Content] = "Clean" )', ""),
    ("4 Explicit", "Explicit Share", "0.0%", 'DIVIDE ( CALCULATE ( [Track Rows], DimContent[Content] = "Explicit" ), [Track Rows] )', ""),
    # ---- featured ----
    ("5 Featured artists", "Avg Popularity Solo", "0.0", 'CALCULATE ( [Avg Popularity], DimCollab[Collab] = "Solo" )', ""),
    ("5 Featured artists", "Avg Popularity Featured", "0.0", 'CALCULATE ( [Avg Popularity], DimCollab[Collab] = "With featured artists" )', ""),
    ("5 Featured artists", "Avg Streams Solo", "#,0", 'CALCULATE ( [Avg Streams], DimCollab[Collab] = "Solo" )', ""),
    ("5 Featured artists", "Avg Streams Featured", "#,0", 'CALCULATE ( [Avg Streams], DimCollab[Collab] = "With featured artists" )', ""),
    ("5 Featured artists", "Median Streams Solo", "#,0", 'CALCULATE ( [Median Streams], DimCollab[Collab] = "Solo" )', ""),
    ("5 Featured artists", "Median Streams Featured", "#,0", 'CALCULATE ( [Median Streams], DimCollab[Collab] = "With featured artists" )', ""),
    ("5 Featured artists", "Featured Share of Songs", "0%", 'DIVIDE ( CALCULATE ( [Songs], DimCollab[Collab] = "With featured artists" ), [Songs] )', ""),
    # ---- hits ----
    ("6 Hit songs", "Avg Release Year", "0", "AVERAGE ( FactStream[ReleaseYear] )", ""),
    ("6 Hit songs", "Avg Playlists", "#,0", "AVERAGE ( FactStream[SpotifyPlaylists] )", "Average number of Spotify playlists a song is in."),
    ("6 Hit songs", "Avg Danceability %", "0.0", "AVERAGE ( FactStream[Danceability] )", ""),
    ("6 Hit songs", "Avg Energy %", "0.0", "AVERAGE ( FactStream[Energy] )", ""),
    ("6 Hit songs", "Avg Valence %", "0.0", "AVERAGE ( FactStream[Valence] )", ""),
    ("6 Hit songs", "Avg Acousticness %", "0.0", "AVERAGE ( FactStream[Acousticness] )", ""),
    ("6 Hit songs", "Avg Speechiness %", "0.0", "AVERAGE ( FactStream[Speechiness] )", ""),
    ("6 Hit songs", "Avg BPM", "0.0", "AVERAGE ( FactStream[BPM] )", ""),
    ("6 Hit songs", "Top 100 Avg Streams", "#,0", 'CALCULATE ( [Avg Streams], FactStream[HitGroup] = "Top 100" )', ""),
    ("6 Hit songs", "All Songs Avg Streams", "#,0", "CALCULATE ( [Avg Streams], ALL ( FactStream[HitGroup] ) )", ""),
    ("6 Hit songs", "Top 100 Avg Playlists", "#,0", 'CALCULATE ( [Avg Playlists], FactStream[HitGroup] = "Top 100" )', ""),
    ("6 Hit songs", "Top 100 Avg Release Year", "0", 'CALCULATE ( [Avg Release Year], FactStream[HitGroup] = "Top 100" )', ""),
    # ---- join and our questions ----
    ("7 Join and extra", "Matched Songs", "0", "CALCULATE ( [Songs], FactStream[Matched] = 1 ) + 0", "Most-streamed songs found in the tracks dataset (title + main artist)."),
    ("7 Join and extra", "Match Rate", "0.0%", "DIVIDE ( [Matched Songs], [Songs] )", ""),
    ("7 Join and extra", "Avg Matched Popularity", "0.0", "AVERAGE ( FactStream[MatchedPopularity] )", ""),
    ("7 Join and extra", "Corr Playlists and Streams", "+0.00;-0.00;0.00", corr("SpotifyPlaylists", "Streams", "FactStream"), "Pearson correlation between playlist count and streams."),
    ("9 Labels", "Song Label", None, 'SELECTEDVALUE ( FactStream[Track] ) & " - " & SELECTEDVALUE ( FactStream[Artists] )', "Used in tooltips."),
]

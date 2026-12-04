"""Writes the Power BI report pages and visuals (PBIR format) of Spotify_DataVizProject_PowerBI.

Each page below lists its visuals. A visual is a dict made by one of the helpers (card, line, bar, ...).
Every chart title states the finding, not just the field name (project rule 5.2).
Run:  python scripts/build_report.py
"""
import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "powerbi" / "Spotify_DataVizProject_PowerBI.Report"
DEFN = REPORT / "definition"
NS = uuid.UUID("7e21c0b4-5a9d-4e3f-8b61-2f4c9d0a6e15")
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
V_VISUAL = "2.4.0"
V_PAGE = "2.1.0"

RED, INK, PAPER, GOLD, GREY, NAVY, SKY = "#1DB954", "#191414", "#F4F4F1", "#F59B23", "#B3B3B3", "#1E3264", "#509BF5"  # RED = accent (Spotify green)
W, H = 1280, 720


def nid(*parts):
    return uuid.uuid5(NS, "/".join(parts)).hex[:20]


# ---------- expression helpers ----------
def lit(v):
    if isinstance(v, bool):
        return {"expr": {"Literal": {"Value": "true" if v else "false"}}}
    if isinstance(v, int):
        return {"expr": {"Literal": {"Value": f"{v}L"}}}
    if isinstance(v, float):
        return {"expr": {"Literal": {"Value": f"{v}D"}}}
    return {"expr": {"Literal": {"Value": "'" + str(v).replace("'", "''") + "'"}}}


def color(hexv):
    return {"solid": {"color": lit(hexv)}}


def col(table, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": prop}}


def mea(prop, table="_Measures"):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": prop}}


def agg(table, prop, fn=0):
    return {"Aggregation": {"Expression": col(table, prop), "Function": fn}}


def ref(field):
    if "Measure" in field:
        f = field["Measure"]
        return f"{f['Expression']['SourceRef']['Entity']}.{f['Property']}", f["Property"]
    if "Column" in field:
        f = field["Column"]
        return f"{f['Expression']['SourceRef']['Entity']}.{f['Property']}", f["Property"]
    c = field["Aggregation"]["Expression"]["Column"]
    name = {0: "Sum", 1: "Avg", 3: "Min", 4: "Max", 5: "CountNonNull"}[field["Aggregation"]["Function"]]
    return f"{name}({c['Expression']['SourceRef']['Entity']}.{c['Property']})", f"{name} of {c['Property']}"


def proj(field, display=None, active=None):
    qr, native = ref(field)
    p = {"field": field, "queryRef": qr, "nativeQueryRef": native}
    if display:
        p["displayName"] = display
    if active is not None:
        p["active"] = active
    return p


def roles(**kw):
    state = {}
    for role, fields in kw.items():
        if fields:
            state[role] = {"projections": [proj(*f) if isinstance(f, tuple) else proj(f) for f in fields]}
    return state


def cond_in(field, values):
    """Categorical filter field IN (values)."""
    table = field["Column"]["Expression"]["SourceRef"]["Entity"]
    prop = field["Column"]["Property"]
    return {
        "Version": 2,
        "From": [{"Name": "t", "Entity": table, "Type": 0}],
        "Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": prop}}],
            "Values": [[{"Literal": {"Value": "'" + v + "'" if isinstance(v, str) else f"{v}L"}}] for v in values]}}}]}


def flt(name, field, values):
    return {"name": name, "field": field, "type": "Categorical", "filter": cond_in(field, values)}


def title_obj(text, size=13, subtitle=None):
    o = {"title": [{"properties": {"show": lit(True), "text": lit(text), "fontSize": lit(float(size)),
                                   "fontColor": color(INK), "bold": lit(True), "fontFamily": lit("Segoe UI Semibold")}}],
         "background": [{"properties": {"show": lit(True), "color": color("#FFFFFF"), "transparency": lit(0.0)}}],
         "border": [{"properties": {"show": lit(True), "color": color("#DDDDD6"), "radius": lit(10.0)}}],
         "dropShadow": [{"properties": {"show": lit(False)}}],
         "padding": [{"properties": {"top": lit(6.0), "bottom": lit(6.0), "left": lit(10.0), "right": lit(10.0)}}]}
    if subtitle:
        o["subTitle"] = [{"properties": {"show": lit(True), "text": lit(subtitle), "fontColor": color("#5A5A5A"),
                                         "fontSize": lit(10.0)}}]
    return o


def visual(kind, pos, query=None, objects=None, title=None, subtitle=None, filters=None, sort=None, container=None, extra=None):
    v = {"visualType": kind}
    if query:
        v["query"] = {"queryState": query}
        if sort:
            v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
    if objects:
        v["objects"] = objects
    vco = title_obj(title, subtitle=subtitle) if title else {}
    if container:
        vco.update(container)
    if vco:
        v["visualContainerObjects"] = vco
    v["drillFilterOtherVisuals"] = True
    if extra:
        v.update(extra)
    out = {"position": pos, "visual": v}
    if filters:
        out["filterConfig"] = {"filters": filters}
    return out


def P(x, y, w, h, z=0):
    return {"x": x, "y": y, "z": z, "width": w, "height": h}


# ---------- visual builders ----------
def card(x, y, w, h, measure, label, color_hex=INK, ars=False, filters=None):
    fl = list(filters or [])
    if ars:
        pass
    return visual("card", P(x, y, w, h, 1000), roles(Values=[(mea(measure), label)]), filters=fl or None, objects={
        "labels": [{"properties": {"color": color(color_hex), "fontSize": lit(20.0 if h > 80 else 16.0), "fontFamily": lit("Segoe UI Semibold")}}],
        "categoryLabels": [{"properties": {"show": lit(True), "color": color("#5A5A5A"), "fontSize": lit(10.0 if h > 80 else 9.0)}}]},
        container={"background": [{"properties": {"show": lit(True), "color": color("#FFFFFF")}}],
                   "border": [{"properties": {"show": lit(True), "color": color("#DDDDD6"), "radius": lit(10.0)}}]})


def textbox(x, y, w, h, runs, bg=None):
    paragraphs = []
    for r in runs:
        text, size, colr, bold = r
        paragraphs.append({"textRuns": [{"value": text, "textStyle": {"fontSize": f"{size}pt", "color": colr,
                                                                     "fontWeight": "bold" if bold else "normal",
                                                                     "fontFamily": "Segoe UI"}}]})
    cont = {"background": [{"properties": {"show": lit(bool(bg)), "color": color(bg or "#FFFFFF")}}],
            "border": [{"properties": {"show": lit(bool(bg)), "color": color("#DDDDD6"), "radius": lit(10.0)}}]}
    return visual("textbox", P(x, y, w, h, 2000), objects={"general": [{"properties": {"paragraphs": paragraphs}}]}, container=cont)


def shape(x, y, w, h, fill, radius=0):
    return visual("shape", P(x, y, w, h, 0), objects={
        "shape": [{"properties": {"tileShape": lit("rectangle"), "roundEdge": lit(float(radius))}}],
        "fill": [{"properties": {"show": lit(True)}},
                 {"properties": {"fillColor": color(fill), "transparency": lit(0.0)}, "selector": {"id": "default"}}],
        "outline": [{"properties": {"show": lit(False)}}]},
        container={"background": [{"properties": {"show": lit(False)}}], "border": [{"properties": {"show": lit(False)}}]})


def nav_button(x, y, w, h, text, target_page, active=False):
    fill = RED if active else "#FFFFFF"
    fc = "#FFFFFF" if active else INK
    return visual("actionButton", P(x, y, w, h, 3000), objects={
        "icon": [{"properties": {"show": lit(False)}}, {"properties": {"shapeType": lit("blank")}, "selector": {"id": "default"}}],
        "text": [{"properties": {"show": lit(True)}},
                 {"properties": {"text": lit(text), "fontColor": color(fc), "fontSize": lit(10.0),
                                 "fontFamily": lit("Segoe UI Semibold"), "horizontalAlignment": lit("center")}, "selector": {"id": "default"}}],
        "fill": [{"properties": {"show": lit(True)}},
                 {"properties": {"fillColor": color(fill), "transparency": lit(0.0)}, "selector": {"id": "default"}}],
        "outline": [{"properties": {"show": lit(True)}},
                    {"properties": {"lineColor": color(RED if active else "#CFCFC8"), "transparency": lit(0.0)}, "selector": {"id": "default"}}],
        "shape": [{"properties": {"roundEdge": lit(14.0)}, "selector": {"id": "default"}}]},
        container={"visualLink": [{"properties": {"show": lit(True), "type": lit("PageNavigation"),
                                                  "navigationSection": lit(target_page)}}],
                   "background": [{"properties": {"show": lit(False)}}], "border": [{"properties": {"show": lit(False)}}]})


def slicer(x, y, w, h, field, label, mode="Dropdown", default=None, single=False):
    objs = {"data": [{"properties": {"mode": lit(mode)}}],
            "header": [{"properties": {"show": lit(True), "text": lit(label), "fontColor": color(INK), "fontSize": lit(10.0)}}],
            "items": [{"properties": {"fontColor": color(INK), "fontSize": lit(10.0)}}]}
    if single:
        objs["selection"] = [{"properties": {"singleSelect": lit(True)}}]
    if default:
        objs["general"] = [{"properties": {"filter": {"filter": cond_in(field, default)}}}]
    return visual("slicer", P(x, y, w, h, 4000), roles(Values=[(field, label)]), objects=objs,
                  container={"background": [{"properties": {"show": lit(True), "color": color("#FFFFFF")}}],
                             "border": [{"properties": {"show": lit(True), "color": color("#DDDDD6"), "radius": lit(10.0)}}]})


def series_colors(field, mapping, default=None):
    out = [{"properties": {"fill": color(default)}}] if default else []
    for value, hexv in mapping.items():
        out.append({"properties": {"fill": color(hexv)},
                    "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": field,
                                                                      "Right": {"Literal": {"Value": f"'{value}'"}}}}}]}})
    return out


def line(x, y, w, h, title, cat, values, series=None, filters=None, colors=None, subtitle=None, y_reverse=False, labels=False,
         tooltips=None):
    objs = {"lineStyles": [{"properties": {"strokeWidth": lit(3)}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit(True), "gridlineShow": lit(False)}}],
            "valueAxis": [{"properties": {"showAxisTitle": lit(True), "gridlineStyle": lit("dotted")}}],
            "legend": [{"properties": {"show": lit(True), "position": lit("Top")}}]}
    if y_reverse:
        objs["valueAxis"][0]["properties"].update({"invertAxis": lit(True), "start": lit(1.0), "end": lit(20.0)})
    if labels:
        objs["labels"] = [{"properties": {"show": lit(True)}}]
    if colors:
        objs["dataPoint"] = colors
    q = roles(Category=[cat], Y=values, Series=[series] if series else None, Tooltips=tooltips)
    return visual("lineChart", P(x, y, w, h, 500), q, objects=objs, title=title, subtitle=subtitle, filters=filters)


def bar(x, y, w, h, title, cat, values, kind="clusteredBarChart", series=None, filters=None, sort=None, colors=None,
        subtitle=None, single_color=None, labels=True):
    objs = {"labels": [{"properties": {"show": lit(labels), "fontSize": lit(9.0)}}],
            "legend": [{"properties": {"show": lit(bool(series) or len(values) > 1), "position": lit("Top")}}],
            "valueAxis": [{"properties": {"gridlineStyle": lit("dotted")}}]}
    if colors:
        objs["dataPoint"] = colors
    elif single_color:
        objs["dataPoint"] = [{"properties": {"fill": color(single_color)}}]
    q = roles(Category=[cat], Y=values, Series=[series] if series else None)
    return visual(kind, P(x, y, w, h, 500), q, objects=objs, title=title, subtitle=subtitle, filters=filters, sort=sort)


def scatter(x, y, w, h, title, details, xm, ym, filters=None, subtitle=None, legend=None, colors=None):
    objs = {"categoryLabels": [{"properties": {"show": lit(True), "fontSize": lit(8.0)}}],
            "bubbles": [{"properties": {"bubbleSize": lit(4)}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit(True), "gridlineStyle": lit("dotted")}}],
            "valueAxis": [{"properties": {"showAxisTitle": lit(True), "gridlineStyle": lit("dotted")}}]}
    if colors:
        objs["dataPoint"] = colors
    q = roles(Category=[details], X=[xm], Y=[ym], Series=[legend] if legend else None)
    return visual("scatterChart", P(x, y, w, h, 500), q, objects=objs, title=title, subtitle=subtitle, filters=filters)


def table(x, y, w, h, title, fields, filters=None, sort=None, subtitle=None):
    objs = {"grid": [{"properties": {"gridHorizontal": lit(True), "rowPadding": lit(3)}}],
            "columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(INK), "fontSize": lit(9.0)}}],
            "values": [{"properties": {"fontSize": lit(9.0)}}]}
    return visual("tableEx", P(x, y, w, h, 500), roles(Values=fields), objects=objs, title=title, subtitle=subtitle,
                  filters=filters, sort=sort)


def matrix(x, y, w, h, title, rows, cols, values, filters=None, subtitle=None):
    objs = {"columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(INK), "fontSize": lit(9.0)}}],
            "rowHeaders": [{"properties": {"fontSize": lit(9.0)}}], "values": [{"properties": {"fontSize": lit(9.0)}}],
            "subTotals": [{"properties": {"rowSubtotals": lit(True), "columnSubtotals": lit(True)}}]}
    return visual("pivotTable", P(x, y, w, h, 500), roles(Rows=rows, Columns=cols, Values=values), objects=objs,
                  title=title, subtitle=subtitle, filters=filters)


def donut(x, y, w, h, title, cat, value, filters=None, colors=None, subtitle=None):
    objs = {"labels": [{"properties": {"show": lit(True), "labelStyle": lit("Category, percent of total")}}],
            "legend": [{"properties": {"show": lit(False)}}]}
    if colors:
        objs["dataPoint"] = colors
    return visual("donutChart", P(x, y, w, h, 500), roles(Category=[cat], Y=[value]), objects=objs, title=title,
                  subtitle=subtitle, filters=filters)


def treemap(x, y, w, h, title, group, value, filters=None, subtitle=None):
    objs = {"labels": [{"properties": {"show": lit(True)}}], "categoryLabels": [{"properties": {"show": lit(True)}}],
            "legend": [{"properties": {"show": lit(False)}}]}
    return visual("treemap", P(x, y, w, h, 500), roles(Group=[group], Values=[value]), objects=objs, title=title,
                  subtitle=subtitle, filters=filters)


def gauge(x, y, w, h, title, value, maxv, subtitle=None, filters=None):
    objs = {"dataPoint": [{"properties": {"fill": color(RED), "target": color(INK)}}],
            "calloutValue": [{"properties": {"color": color(INK)}}]}
    return visual("gauge", P(x, y, w, h, 500), roles(Y=[value], MaxValue=[maxv]), objects=objs, title=title,
                  subtitle=subtitle, filters=filters)


def decomp(x, y, w, h, title, value, explain, filters=None, subtitle=None):
    return visual("decompositionTreeVisual", P(x, y, w, h, 500), roles(Analyze=[value], ExplainBy=explain),
                  title=title, subtitle=subtitle, filters=filters)



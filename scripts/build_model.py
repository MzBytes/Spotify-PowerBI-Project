"""Writes the TMDL table, relationship and measure files of the Spotify semantic model.
The model itself (tables + Power Query, relationships, measures) is defined in model_spec.py.
Run:  python scripts/build_model.py
"""
from pathlib import Path
import textwrap
import uuid
from model_spec import TABLES, RELATIONSHIPS, MEASURES, S, I, D, F, B

ROOT = Path(__file__).resolve().parents[1]
DEF = ROOT / "powerbi" / "Spotify_DataVizProject_PowerBI.SemanticModel" / "definition"
NS = uuid.UUID("2b8f4c1e-7d3a-4f6b-9c2e-8a1d5e7f3b40")


def tag(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


def q(name):
    return f"'{name}'" if any(c in name for c in " -/()%&") else name


def column_block(table, name, dtype, extra):
    lines = [f"\tcolumn {q(name)}", f"\t\tdataType: {dtype}"]
    if extra.get("isKey"):
        lines.append("\t\tisKey")
    if "formatString" in extra:
        lines.append(f"\t\tformatString: {extra['formatString']}")
    if extra.get("hidden"):
        lines.append("\t\tisHidden")
    lines.append(f"\t\tlineageTag: {tag(table, name)}")
    summarize = extra.get("summarizeBy", "sum" if dtype in (I, F) else "none")
    lines.append(f"\t\tsummarizeBy: {summarize}")
    lines.append(f"\t\tsourceColumn: {name}")
    if "sortByColumn" in extra:
        lines.append(f"\t\tsortByColumn: {q(extra['sortByColumn'])}")
    lines.append("")
    lines.append("\t\tannotation SummarizationSetBy = Automatic")
    lines.append("")
    return "\n".join(lines)


def m_block(m):
    body = textwrap.dedent(m).strip("\n")
    return "\n".join("\t\t\t\t" + ln if ln.strip() else "" for ln in body.splitlines())


def write_table(name, spec):
    out = []
    if spec.get("description"):
        out.append(f"/// {spec['description']}")
    out.append(f"table {name}")
    out.append(f"\tlineageTag: {tag(name)}")
    if spec.get("data_category"):
        out.append(f"\tdataCategory: {spec['data_category']}")
    out.append("")
    for c, t, e in spec["columns"]:
        out.append(column_block(name, c, t, e))
    out.append(f"\tpartition {name} = m")
    out.append("\t\tmode: import")
    out.append("\t\tsource =")
    out.append(m_block(spec["m"]))
    out.append("")
    out.append("\tannotation PBI_ResultType = Table")
    out.append("")
    (DEF / "tables" / f"{name}.tmdl").write_text("\n".join(out), encoding="utf-8")


def write_measures():
    out = ["/// Home of every DAX measure, grouped by question in display folders.", "table _Measures",
           f"\tlineageTag: {tag('_Measures')}", ""]
    for folder, name, fmt, dax, desc in MEASURES:
        if desc:
            out.append(f"\t/// {desc}")
        dax = textwrap.dedent(dax).strip("\n")
        if "\n" in dax:
            out.append(f"\tmeasure {q(name)} =")
            out.extend("\t\t\t" + ln if ln.strip() else "" for ln in dax.splitlines())
        else:
            out.append(f"\tmeasure {q(name)} = {dax}")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        out.append(f"\t\tdisplayFolder: {folder}")
        out.append(f"\t\tlineageTag: {tag('_Measures', name)}")
        out.append("")
    out += ["\tcolumn Placeholder", "\t\tdataType: string", "\t\tisHidden", f"\t\tlineageTag: {tag('_Measures', 'Placeholder')}",
            "\t\tsummarizeBy: none", "\t\tsourceColumn: Placeholder", "", "\t\tannotation SummarizationSetBy = Automatic", "",
            "\tpartition _Measures = m", "\t\tmode: import", "\t\tsource =",
            '\t\t\t\t#table(type table [Placeholder = text], {})', "", "\tannotation PBI_ResultType = Table", ""]
    (DEF / "tables" / "_Measures.tmdl").write_text("\n".join(out), encoding="utf-8")


def write_relationships():
    out = []
    for ft, fc, tt, tc in RELATIONSHIPS:
        out.append(f"relationship {tag('rel', ft, fc, tt, tc)}")
        out.append(f"\tfromColumn: {ft}.{q(fc)}")
        out.append(f"\ttoColumn: {tt}.{q(tc)}")
        out.append("")
    (DEF / "relationships.tmdl").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    (DEF / "tables").mkdir(parents=True, exist_ok=True)
    for n, s in TABLES.items():
        write_table(n, s)
    write_measures()
    write_relationships()
    # list of measures for the written report / study guide
    import json
    (ROOT / "docs").mkdir(parents=True, exist_ok=True)
    (ROOT / "docs" / "measures.json").write_text(json.dumps(
        [dict(folder=f, name=n, format=fm, dax=textwrap.dedent(d).strip(), description=ds) for f, n, fm, d, ds in MEASURES],
        indent=1), encoding="utf-8")
    print(len(TABLES), "tables,", len(MEASURES), "measures,", len(RELATIONSHIPS), "relationships written")

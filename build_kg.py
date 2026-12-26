import sqlite3
import sys

import pyoxigraph as ox

from prompts import DATABASE, DOMAIN, GRAPH_STORES, HERE, ONTOLOGY

NS = "http://example.org/himalaya#"
XSD = "http://www.w3.org/2001/XMLSchema#"
RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
CODED_COLUMNS = {
    "season": "Season", "mseason": "Season", "pseason": "Season", "host": "Host",
    "phost": "PHost", "pstatus": "PStatus", "termreason": "Term", "deathtype": "Cause",
    "injurytype": "Cause", "himal": "Himal", "region": "Region",
}
TABLES = {
    "peaks": ("Peak", ["peakid"]),
    "exped": ("Expedition", ["expid", "year"]),
    "members": ("Member", ["expid", "myear", "membid"]),
}
ROW_LINKS = {
    "exped": [("expPeak", "peaks", ["peakid"])],
    "members": [("memberExpedition", "exped", ["expid", "myear"]), ("memberPeak", "peaks", ["peakid"])],
}


def main(condition):
    with_ontology = condition == "kg"
    triples_file = HERE / "data" / f"himalaya{'' if with_ontology else '_plain'}.nt"
    count = write_triples(triples_file, with_ontology)
    store = ox.Store(str(GRAPH_STORES[condition]))
    store.clear()
    store.bulk_load(path=str(triples_file), format=ox.RdfFormat.N_TRIPLES)
    if with_ontology:
        store.bulk_load(path=str(DOMAIN / ONTOLOGY), format=ox.RdfFormat.TURTLE)
    store.flush()
    print(f"{count} data triples -> {GRAPH_STORES[condition]} ({len(store)} quads)")


def write_triples(path, link_codes):
    con = sqlite3.connect(DATABASE)
    count = 0
    with path.open("w") as fh:
        for table, (cls, key_columns) in TABLES.items():
            cur = con.execute(f"SELECT * FROM {table}")
            names = [d[0] for d in cur.description]
            for values in cur:
                row = dict(zip(names, values))
                for triple in row_triples(table, cls, key_columns, row, link_codes):
                    fh.write(triple)
                    count += 1
    return count


def row_triples(table, cls, key_columns, row, link_codes):
    subject = iri(table, *(row[k] for k in key_columns))
    yield f"{subject} <{RDF_TYPE}> <{NS}{cls}> .\n"
    for column, value in row.items():
        if value is not None:
            yield f"{subject} <{NS}{column}> {column_object(column, value, link_codes)} .\n"
    for prop, target, columns in ROW_LINKS.get(table, []):
        if all(row[c] is not None for c in columns):
            yield f"{subject} <{NS}{prop}> {iri(target, *(row[c] for c in columns))} .\n"


def column_object(column, value, link_codes):
    if link_codes and column in CODED_COLUMNS:
        return f"<{NS}{CODED_COLUMNS[column]}{int(value)}>"
    return literal(value)


def iri(table, *keys):
    return f"<{NS}{table}_{'_'.join(str(k) for k in keys)}>"


def literal(value):
    if isinstance(value, int):
        return f'"{value}"^^<{XSD}integer>'
    if isinstance(value, float):
        return f'"{value}"^^<{XSD}decimal>'
    text = str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "")
    return f'"{text}"'


if __name__ == "__main__":
    main(sys.argv[1])

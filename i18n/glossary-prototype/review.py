# /// script
# requires-python = ">=3.10"
# dependencies = ["polib==1.2.0"]
# ///

import argparse
import csv
from pathlib import Path
import re

import polib


def read_glossary(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if rows.fieldnames != ["source", "preferred", "note"]:
            raise ValueError(f"{path}: expected source,preferred,note columns")

        glossary = {}
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{rows.line_num}: expected three columns")

            source = row["source"].strip().lower()
            preferred = row["preferred"].strip()
            if not source or not preferred or source in glossary:
                raise ValueError(
                    f"{path}:{rows.line_num}: expected a unique term and a translation"
                )

            pattern = re.compile(rf"\b{re.escape(source)}\b", re.IGNORECASE)
            glossary[source] = (pattern, preferred, row["note"].strip())

    return glossary


def read_catalog(path):
    catalog = polib.pofile(str(path), check_for_duplicates=True)
    if catalog.metadata.get("Language") != "ja":
        raise ValueError(f"{path}: expected a Japanese catalog (Language: ja)")

    return {
        (entry.msgctxt, entry.msgid): entry
        for entry in catalog.translated_entries()
        if (
            entry.msgid
            and not entry.msgid_plural
            and "{" not in entry.msgid
            and "<" not in entry.msgid
        )
    }


def main():
    parser = argparse.ArgumentParser(
        description="Flag terminology for human review in changed Japanese PO entries."
    )
    parser.add_argument("base", type=Path)
    parser.add_argument("head", type=Path)
    args = parser.parse_args()

    try:
        glossary = read_glossary(Path(__file__).with_name("ja.csv"))
        base = read_catalog(args.base)
        head = read_catalog(args.head)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))

    for key, entry in head.items():
        previous = base.get(key)
        if previous is not None and previous.msgstr == entry.msgstr:
            continue

        for source, (pattern, preferred, note) in glossary.items():
            if pattern.search(entry.msgid) and preferred not in entry.msgstr:
                print(f'{args.head}:{entry.linenum}: review "{source}" → "{preferred}"')
                print(f"  {entry.msgid} → {entry.msgstr}")
                print(f"  {note}")


if __name__ == "__main__":
    main()

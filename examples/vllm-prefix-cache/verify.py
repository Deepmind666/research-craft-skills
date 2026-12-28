"""Verify this public worked example, including the editable data behind each chart."""
import csv
import io
from math import isclose
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from pathlib import Path
from example import evaluate, table

ROOT = Path(__file__).resolve().parent


def check(ok, what):
    if not ok:
        raise ValueError(what)


def values_agree(actual, expected, title):
    check(len(actual) == len(expected), (title, "different lengths"))
    check(all(isclose(a, b, rel_tol=0, abs_tol=1e-9) for a, b in zip(actual, expected)), title)


def check_chart(z, index, expected):
    path = "ppt/slides/charts/"
    root = ET.fromstring(z.read(path + f"chart{index}.xml"))
    series = root.findall(".//{*}ser")
    check(len(series) == len(expected), (index, "series count"))
    filename = "package" + (str(index) if index > 1 else "") + ".xlsx"
    with ZipFile(io.BytesIO(z.read(path + "embeddings/" + filename))) as book:
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        numeric = {c.get("r"): float(c.findtext("{*}v")) for c in sheet.findall(".//{*}c") if c.get("t") == "n"}
        for j, (s, target) in enumerate(zip(series, expected)):
            ys = [float(v.text) for v in s.findall(".//{*}val//{*}v")]
            values_agree(ys, target, (index, j, "chart cache"))
            column = chr(ord("B") + 2 * j)
            workbook_values = [numeric[f"{column}{i+2}"] for i in range(len(target))]
            values_agree(workbook_values, target, (index, j, "embedded sheet"))


def main():
    d = evaluate()
    with (ROOT / "synthetic.tsv").open(encoding="utf-8", newline="") as f:
        check(list(csv.reader(f, delimiter="\t")) == [list(map(str, row)) for row in table(d)], "TSV")
    expected = [[d["remaining"]], [d["turns"]], [[r[i] for r in d["times"]] for i in range(1, 4)],
                [[r[-1] for r in d["duration"]]]]
    with ZipFile(ROOT / "vllm-prefix-cache.pptx") as z:
        check(z.testzip() is None, "PPTX archive")
        for i, values in enumerate(expected, 1):
            check_chart(z, i, values)
        for slide in range(1, 9):
            notes = ET.fromstring(z.read(f"ppt/notesSlides/notesSlide{slide}.xml"))
            check(any(p.text for p in notes.findall(".//{*}t")), (slide, "notes"))
    print("OK: synthetic TSV, 4 native charts, 4 workbooks and 8 notes pages")


if __name__ == "__main__":
    main()

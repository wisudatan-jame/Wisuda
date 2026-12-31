#!/usr/bin/env python3
"""Build the single-file judging app.

usage: python3 build.py DATA.json SOURCE_PDF_DIR OUTPUT.html EXCELJS_MIN_JS
       python3 build.py DATA.json SOURCE_PDF_DIR OUTPUT.html --web

--web builds the page for a claude.ai artifact: ExcelJS from cdnjs and no
embedded PDFs (declare the "downloads" capability after publishing).

DATA.json and the source PDFs hold students' personal data: keep them,
and the built HTML, outside this repository. Needs pdftoppm (poppler).
"""
import base64, json, pathlib, subprocess, sys, tempfile


def pages(pdf, dpi=120):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-jpeg", "-jpegopt", "quality=80",
                        str(pdf), f"{tmp}/p"], check=True)
        return ["data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode()
                for f in sorted(pathlib.Path(tmp).glob("p*.jpg"))]


def document(src, name, web):
    path = src / name
    doc = {"pages": pages(path)}
    if not web:
        doc["pdf"] = base64.b64encode(path.read_bytes()).decode()
    return doc


def main():
    data_file, src, out = map(pathlib.Path, sys.argv[1:4])
    web = sys.argv[4] == "--web"
    data = json.loads(data_file.read_text(encoding="utf-8"))
    for project in data["projects"]:
        project["docs"] = {lang: document(src, name, web) for lang, name in project.pop("files").items()}
    data["criteriaDoc"] = document(src, data.pop("criteriaFile"), web)
    data["formDoc"] = document(src, data.pop("formFile"), web)
    data["formXlsx"] = base64.b64encode((src / data.pop("formXlsxFile")).read_bytes()).decode()

    template = (pathlib.Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    if web:
        script = '<script src="https://cdnjs.cloudflare.com/ajax/libs/exceljs/4.4.0/exceljs.min.js"></script>'
    else:
        library = pathlib.Path(sys.argv[4]).read_text(encoding="utf-8")
        script = "<script>" + library.replace("</script", "<\\/script") + "</script>"
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out.write_text(template.replace("__EXCELJS_TAG__", script)
                           .replace("__DATA__", payload), encoding="utf-8")
    print(out, f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

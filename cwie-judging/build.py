#!/usr/bin/env python3
"""Build the single-file judging app.

usage: python3 build.py DATA.json SOURCE_PDF_DIR OUTPUT.html EXCELJS_MIN_JS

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


def document(src, name):
    path = src / name
    return {"pages": pages(path), "pdf": base64.b64encode(path.read_bytes()).decode()}


def main():
    data_file, src, out, exceljs = map(pathlib.Path, sys.argv[1:5])
    data = json.loads(data_file.read_text(encoding="utf-8"))
    for project in data["projects"]:
        project["docs"] = {lang: document(src, name) for lang, name in project.pop("files").items()}
    data["criteriaDoc"] = document(src, data.pop("criteriaFile"))
    data["formDoc"] = document(src, data.pop("formFile"))
    data["formXlsx"] = base64.b64encode((src / data.pop("formXlsxFile")).read_bytes()).decode()

    template = (pathlib.Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    library = exceljs.read_text(encoding="utf-8").replace("</script", "<\\/script")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out.write_text(template.replace("/*__EXCELJS__*/", library)
                           .replace("__DATA__", payload), encoding="utf-8")
    print(out, f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

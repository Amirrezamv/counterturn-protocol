#!/usr/bin/env python3
"""Mechanical pre-delivery checks on client-facing files.
Exit 0 = PASS, 1 = FAIL, 2 = INCOMPLETE (something was not or could not be checked)."""
import argparse, html, pathlib, re, shutil, subprocess, sys, unicodedata, zipfile

PLAIN = {".txt", ".md", ".html", ".htm", ".csv", ".json", ".srt", ".svg"}
CODE = {".py", ".js", ".ts", ".php", ".css", ".env", ".yml", ".yaml", ".toml", ".ini"}
OFFICE = {".docx", ".pptx", ".xlsx"}
FA = r"\u0621-\u064A\u066E-\u06D3\u06D5"
LEAK = r"counterturn|⚙|wheel turns?|adapted #\d"
PLACEHOLDER = (r"lorem ipsum|\bTODO\b|\bFIXME\b|\bXXX+\b|\{\{[^}]*\}\}|<[" + FA + r"][^<>]{0,30}>|"
               r"\[\s*(?:[" + FA + r"][" + FA + r"\u200c ]{0,30}|name|date|price|amount|your [^\]]*)\]")
SECRET = (r"sk-[A-Za-z0-9_-]{20,}|\b\d{8,10}:[A-Za-z0-9_-]{35}\b|-----BEGIN [A-Z ]*PRIVATE KEY|"
          r"(?:password|passwd|pwd|secret|token|api[_-]?key|رمز عبور|گذرواژه|پسورد)[\"']?\s*[:=]\s*[\"']?[^\s\"'()\[\]{}]{4,}")
DASH = r"[\u2010-\u2015\u2212]|(?<=\s)-(?=\s)|(?<=[" + FA + r"])-|-(?=[" + FA + r"])"

def norm(s):
    """Ignore diacritics, ZWNJ/bidi marks, tatweel and Arabic/Persian letter variants."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c) and unicodedata.category(c) != "Cf" and c != "ـ")
    return s.translate(str.maketrans("يىك", "ییک")).casefold()

def read_office(path):
    """All text parts: body, comments, notes, headers, footers, properties."""
    out = []
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if not n.endswith((".xml", ".rels")) or re.search(r"theme|styles|fontTable|settings|numbering|slideMaster|slideLayout|\[Content_Types\]", n):
                continue
            x = z.read(n).decode("utf-8", "replace")
            if n.endswith(".rels"):
                out += re.findall(r'Target="((?:https?|mailto|file):[^"]*)"', x)
                continue
            authors = re.findall(r'(?:w:author|\bauthor|displayName)="([^"]*)"', x)
            x = re.sub(r"</(w:p|a:p|si|row|dc:\w+|cp:\w+)>", "\n", x)
            out += authors + [html.unescape(re.sub(r"<[^>]+>", "", x))]
    return "\n".join(out)

def read(path):
    """Return (text or None, note explaining what still needs a human look)."""
    ext = path.suffix.lower()
    if ext in PLAIN | CODE or path.name.startswith(".env"):
        return path.read_text(encoding="utf-8-sig"), ""
    if ext in OFFICE:
        return read_office(path), "layout not checked: render and inspect"
    if ext == ".pdf":
        if not shutil.which("pdftotext"):
            return None, "pdftotext missing: PDF text and layout unchecked"
        r = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True, check=True)
        return r.stdout, "PDF layout not checked: render and inspect every page"
    return None, "cannot read this type: render and inspect"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--forbid", action="append", default=[], help="studio name etc; repeat for every spelling")
    p.add_argument("--seen", action="append", default=[], help="file you rendered and visually inspected")
    a = p.parse_args()
    bad = open_ = 0
    seen = {pathlib.Path(f).resolve() for f in a.seen}
    for name in a.files:
        path = pathlib.Path(name)
        try:
            if not path.stat().st_size:
                raise ValueError("empty file")
            text, note = read(path)
        except Exception as e:
            print(f"FAIL {name}: {e}"); bad += 1; continue
        if note and path.resolve() not in seen:
            print(f"UNCHECKED {name}: {note}, then pass --seen {name}"); open_ += 1
        if text is None:
            continue
        ext = path.suffix.lower()
        is_code = ext in CODE or path.name.startswith(".env")
        checks = [("persona leak", LEAK), ("placeholder", PLACEHOLDER), ("secret", SECRET)]
        if not is_code and ext not in {".json", ".csv", ".xlsx"}:
            checks.append(("dash", DASH))
        checks += [("forbidden", re.escape(norm(w))) for w in a.forbid]
        for i, raw in enumerate([path.name] + text.splitlines()):
            line = raw
            if i == 0:  # file name: hyphens are normal there
                active = [c for c in checks if c[0] in ("persona leak", "forbidden")]
            else:
                active = checks
                if ext == ".md":
                    line = re.sub(r"^\s*(-{3,}\s*$|-\s)", "", line)
            for label, rx in active:
                target = norm(line) if label in ("forbidden", "persona leak") else line
                m = re.search(norm(rx) if label == "persona leak" else rx, target, re.I)
                if m:
                    shown = "***" if label == "secret" else m.group(0)
                    print(f"FAIL {name}:{i or 'filename'} {label}: {shown!r}"); bad += 1
    if bad:
        print(f"RESULT: FAIL ({bad})"); sys.exit(1)
    if open_:
        print(f"RESULT: INCOMPLETE ({open_}) - this is not a PASS"); sys.exit(2)
    print("RESULT: PASS (mechanical only)")

if __name__ == "__main__":
    main()

"""Regenerate the OverLap reference and check local links with the standard library."""
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import shutil
import sys
from reference import dependency_graph, python_inputs, report, scan
from guide import generate
import re
import subprocess
from urllib.parse import urlsplit, unquote

DOCS = Path(__file__).resolve().parents[1]
ROOT = DOCS.parent / "image_blending_pbl4"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.anchors = set()
        self.links = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value:
                continue
            if key == "id" or (tag == "a" and key == "name"):
                self.anchors.add(value)
            if key in ("href", "src") or (tag == "object" and key == "data"):
                self.links.append(value)


def verify_template():
    theme = DOCS / "doxygen/theme"
    expected = json.loads((theme.parent / "template-sha256.json").read_text(encoding="utf8"))
    actual = {x.name: hashlib.sha256(x.read_bytes()).hexdigest()
              for x in theme.iterdir() if x.is_file() and not x.name.startswith(".")}
    changed = sorted(k for k in expected.keys() | actual.keys() if actual.get(k) != expected.get(k))
    if changed:
        sys.exit("Team template differs from the supplied files: " + ", ".join(changed))
    print(f"Team template verified ({len(expected)} files).")


def offline_fonts(site):
    vendor = DOCS / "doxygen/vendor"
    for file in [*vendor.glob("*.ttf"), *vendor.glob("*-OFL.txt")]:
        shutil.copyfile(file, site / file.name)
    (site / "local-fonts.css").write_text(
        '@font-face{font-family:Inter;src:url("Inter_400Regular.ttf");font-weight:400 500;font-display:swap}\n'
        '@font-face{font-family:Inter;src:url("Inter_700Bold.ttf");font-weight:600 900;font-display:swap}\n'
        '@font-face{font-family:"Space Grotesk";src:url("SpaceGrotesk_700Bold.ttf");font-weight:500 900;font-display:swap}\n',
        encoding="utf8")


def check_links(site):
    pages = {}
    links = []
    for path in site.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        # Localise generated pages only. The team's source HTML and CSS stay intact.
        text = re.sub(r'<link rel="preconnect" href="https://fonts\.[^>]*>', '', text)
        text = re.sub(r'href="https://fonts\.googleapis\.com/[^"]+"', 'href="local-fonts.css"', text)
        if re.search(r'(?:src|data)="https?://|<link [^>]*href="https?://', text):
            raise SystemExit(f"External resource required by {path.name}")
        # Doxygen 1.18 encodes the underscore in the target but omits 5F in the link.
        if path.name.startswith("functions") and 'id="index__5F"' in text and 'href="#index__"' in text:
            text = text.replace('href="#index__"', 'href="#index__5F"')
        path.write_text(text, encoding="utf-8")
        page = Page(text)
        pages[path] = page.anchors
        links.extend((path, url) for url in page.links)
    # Navigation and search populate additional links at runtime.
    for path in list(site.glob("*.js")) + list((site / "search").glob("*_*.js")):
        for url in re.findall(r"""['"]((?:\.\./)?[\w.-]+\.html(?:#[\w.-]+)?)['"]""", path.read_text(encoding="utf-8")):
            links.append((path, url))
    for path in site.glob("*.svg"):
        for url in re.findall(r'xlink:href="([^"]+)"', path.read_text(encoding="utf-8")):
            links.append((path, url))
    for path in site.glob("*.css"):
        for url in re.findall(r"""url\(["']?([^)'"]+)["']?\)""", path.read_text(encoding="utf-8")):
            links.append((path,url))
    failures = set()
    for origin, link in links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        dest = (origin.parent / unquote(url.path)).resolve() if url.path else origin
        if not dest.is_relative_to(site) or not dest.is_file() or (url.fragment and dest in pages and unquote(url.fragment) not in pages[dest]):
            failures.add(f"{origin.name} -> {link}")
    if failures:
        raise SystemExit("Unresolved local links:\n" + "\n".join(sorted(failures)))
    print(f"Checked local links in {len(pages)} HTML files, navigation and search.")


def main():
    if not shutil.which('doxygen'):
        sys.exit("Install Doxygen 1.18.0 and add doxygen to PATH.")
    verify_template()
    config = (DOCS / "doxygen/Doxyfile").read_text(encoding="utf8")
    edition = re.search(r'^PROJECT_NUMBER\s*=\s*"([^"]+)"', config, re.M)[1]
    if not (ROOT / "main.py").is_file() or not (DOCS.parent / "uml_diagrams").is_dir():
        sys.exit("Place documentation, image_blending_pbl4 and uml_diagrams side by side. See Writing docs.")
    print("Application folder:", ROOT.name)
    sources = python_inputs(ROOT)
    if not {"main.py", "pbl4_g2/__init__.py"}.issubset(sources):
        sys.exit("Run the build with main.py and the full pbl4_g2 package present.")
    graph = DOCS / 'doxygen/figures/dependencies.svg'
    if shutil.which("dot"):
        dependency_graph(sources, graph)
    elif not graph.exists():
        sys.exit("Install Graphviz to generate the module diagram.")
    log = DOCS / 'doxygen-warnings.log'
    # Build in isolation. A failed run leaves the previous site usable.
    with TemporaryDirectory(prefix="build-", dir=DOCS) as tmp:
        stage = Path(tmp)
        site = stage / "html"
        settings = config + f'\nOUTPUT_DIRECTORY = {stage.name}\nGENERATE_XML = YES\nHAVE_DOT = NO\nWARN_AS_ERROR = NO\n'
        subprocess.run(["doxygen", "-"], input=settings, cwd=DOCS, text=True, check=True)
        warnings = log.read_text(encoding='utf8')
        info, entries = scan(ROOT, sources, stage/'xml', site, edition, warnings)
        for group, data in info["coverage"].items():
            print(f"{group}: {data['documented']}/{data['total']}")
        if warnings.strip() or info["missing"]:
            print(warnings, file=sys.stderr)
            for gap in info["missing"]:
                print("Missing:", gap, file=sys.stderr)
            sys.exit("Documentation checks failed. See doxygen-warnings.log and the messages above.")
        report(site, info)
        generate(DOCS, site/'OverLap-Guide.pdf',info,entries)
        offline_fonts(site)
        check_links(site)
        destination = DOCS / "html"
        if destination.is_symlink():
            sys.exit("Refusing to replace a symlink at html.")
        backup = stage/"previous"
        if destination.exists():
            destination.rename(backup)
        try:
            site.rename(destination)
        except OSError:
            if backup.exists():
                backup.rename(destination)
            raise
    print(f"OverLap {edition} · {info['python_source_sha256'][:12]} · Open html/index.html")


if __name__ == "__main__":
    main()

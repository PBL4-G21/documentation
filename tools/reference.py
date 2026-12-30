"""Compare the Python API to what reached Doxygen's XML and HTML."""
import ast
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET


def python_inputs(root):
    paths = [root / "main.py", *sorted((root / "pbl4_g2").rglob("*.py"))]
    return {p.relative_to(root).as_posix(): ast.parse(p.read_text(encoding="utf8"), str(p)) for p in paths}


def dependency_graph(sources, path):
    modules = {name[:-3].replace("/", "."): tree for name, tree in sources.items()
               if not name.endswith("__init__.py")}
    lines = ['digraph imports {',
             'graph [rankdir=LR, bgcolor="white", pad=0.23, nodesep=0.25, ranksep=0.55];',
             'node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=12, '
             'color="#b2c7f9", fontcolor="#15346d", fillcolor="#eff4ff", margin="0.15,0.09"];',
             'edge [color="#758bbc", arrowsize=0.68, penwidth=1.25];']
    for name, tree in modules.items():
        color = ''
        if name == 'main' or name.endswith('.blending_app'):
            color = ', fillcolor="#2457e6", fontcolor="white", color="#2457e6"'
        elif name.endswith('_output'):
            color = ', fillcolor="#e4f8f6", fontcolor="#0d5752", color="#84c6be"'
        lines.append(f'"{name}" [label="{name.split(".")[-1]}"{color}];')
        deps = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    base = ".".join(name.split(".")[:-node.level] + ([base] if base else []))
                deps.add(base)
                deps.update(base+"."+alias.name for alias in node.names)
            elif isinstance(node, ast.Import):
                deps.update(alias.name for alias in node.names)
        for dep in sorted(deps.intersection(modules)):
            lines.append(f'"{name}" -> "{dep}";')
    svg = subprocess.check_output(["dot", "-Tsvg"], input=("\n".join(lines)+"\n}").encode())
    path.write_bytes(svg)


def content(node):
    return " ".join("".join(node.itertext()).split()) if node is not None else ""


def read_xml(directory):
    entries = {}
    for item in ET.parse(directory / "index.xml").findall("compound"):
        if item.get("kind") not in ("file", "class", "namespace"):
            continue
        ref = item.get("refid")
        record = ET.parse(directory / (ref+".xml")).find("compounddef")
        if item.get("kind") == "file":
            name = record.find('location').get('file')
        else:
            name = item.findtext("name").replace("::", ".")
        entries[name] = record
        for elem in record.findall("./sectiondef/memberdef"):
            entries[name+"."+elem.findtext("name")] = elem
    return entries


def scan(root, sources, xml, site, version, log):
    entries = read_xml(xml)
    counts = {}
    gaps = []
    files = {}
    digest = hashlib.sha256()
    groups = {"Files": [], "Classes": [], "Methods": [], "Module functions": [],
              "Parameters": [], "Return values": [], "Attributes": [], "Module constants": []}

    def mark(group, name, ok):
        groups[group].append(bool(ok))
        if not ok:
            gaps.append(f"{group} — {name}")

    def documented(group, name):
        item = entries.get(name)
        ok = False
        if item is not None:
            ref = item.get("id")
            parent, fragment = (ref.rsplit("_1", 1) if item.tag == 'memberdef' else (ref, None))
            target = site / (parent + ".html")
            if target.exists():
                if parent not in files:
                    files[parent] = target.read_text(encoding='utf8')
                ok = content(item.find('briefdescription')) and (
                    not fragment or f'id="{fragment}"' in files[parent])
        mark(group, name, ok)
        return item

    def function(name, fn, method):
        item = documented("Methods" if method else "Module functions", name)
        params = set()
        if item is not None:
            for field in item.findall('.//parameterlist[@kind="param"]/parameteritem'):
                if content(field.find('parameterdescription')):
                    params.update(content(n) for n in field.findall('.//parametername'))
        args = fn.args
        for arg in [*args.posonlyargs, *args.args, *args.kwonlyargs, args.vararg, args.kwarg]:
            if arg and not (method and arg.arg in ("self", "cls")):
                mark("Parameters", f"{name}({arg.arg})", arg.arg in params)
        # Ignore return statements in nested functions.
        todo = list(fn.body)
        while todo:
            node = todo.pop()
            if isinstance(node, ast.Return) and node.value is not None:
                mark("Return values", name, item is not None and content(item.find('.//simplesect[@kind="return"]')))
                break
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                todo.extend(ast.iter_child_nodes(node))

    def assigned(node):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            return [n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]
        return []

    for path, tree in sources.items():
        digest.update(path.encode()+b'\0'+(root/path).read_bytes()+b'\0')
        documented("Files", path)
        module = path[:-3].replace("/", ".").removesuffix(".__init__")
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                cls = module+"."+node.name
                documented('Classes', cls)
                attrs = set()
                for sub in node.body:
                    attrs.update(assigned(sub))
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        function(cls+"."+sub.name, sub, True)
                        for n in ast.walk(sub):
                            if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id == "self":
                                attrs.add(n.attr)
                for attr in sorted(attrs):
                    documented('Attributes', cls+"."+attr)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                function(module+"."+node.name, node, False)
            for const in assigned(node):
                if const.isupper():
                    documented("Module constants", module+"."+const)
    for group, flags in groups.items():
        counts[group] = {"documented":sum(flags), "total":len(flags)}
    result = dict(edition=version, built_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  python_source_sha256=digest.hexdigest(), coverage=counts, missing=gaps,
                  doxygen_warnings=len(re.findall(r"warning:", log, re.I)))
    return result, entries


def report(site, info):
    rows = []
    for group, item in info["coverage"].items():
        n, total = item["documented"], item["total"]
        pct = f"{100*n/total:g}%" if total else "—"
        rows.append(f'<tr><td>{group}</td><td>{n}</td><td>{total}</td><td>{pct}</td></tr>')
    panel = f"""<section id="coverage-summary">
<p class="ol-kicker">Edition {html.escape(info['edition'])} &nbsp; / &nbsp; Source {info['python_source_sha256'][:12]}</p>
<p>Built {info['built_utc'][:16].replace("T"," ")} UTC · {info['doxygen_warnings']} Doxygen warnings · {len(info['missing'])} missing descriptions</p>
<table class="markdownTable"><thead><tr><th>Category</th><th>Documented</th><th>Total</th><th>Covered</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<div ><a class="primary" href="coverage.json" download>Download JSON</a> &nbsp; · &nbsp; 
<a href="OverLap-Guide.pdf" download>Download PDF ↓</a></div></section>"""
    target = site/"coverage.html"
    text = target.read_text(encoding="utf8")
    text, n = re.subn(r'<div id="coverage-summary">.*?</div>', lambda _: panel, text)
    if n != 1:
        raise ValueError("Coverage page template missing")
    target.write_text(text, encoding="utf8")
    (site/"coverage.json").write_text(json.dumps(info, indent=2)+"\n", encoding="utf8")

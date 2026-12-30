"""Build the site and publish a portable ZIP only after every check passes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    subprocess.run([sys.executable, "-B", "tools/build.py"], check=True, cwd=ROOT)
    html = ROOT / "html"
    target = ROOT.parent / "2-Documentation"
    target.mkdir(exist_ok=True)
    if target.is_symlink():
        sys.exit("Use a regular directory for 2-Documentation.")
    final = target / "doxygen-html.zip"
    required = {"index.html", "coverage.html", "coverage.json", "OverLap-Guide.pdf",
                "search/search.js", "preview_1_no_blending.png", "preview_2_blended.png"}
    required.update({"Class_Overview.png", "Class_AppOutput.png", "Class_Geometry.png",
                     "Activity_ShowBlendedImage.png", "Communication_PrepareAndShow.png",
                     "Deployment.png", "UseCase.png", "local-fonts.css"})
    with TemporaryDirectory(dir=target) as tmp:
        path = Path(tmp) / final.name
        with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=9) as archive:
            for file in sorted(html.rglob("*")):
                if file.is_symlink():
                    sys.exit(f"Unexpected symbolic link: {file}")
                if file.is_file() and not file.name.startswith("."):
                    archive.write(file, file.relative_to(html))
        with ZipFile(path) as archive:
            missing = required.difference(archive.namelist())
            if missing or archive.testzip() is not None:
                sys.exit(f"ZIP validation failed. Missing files: {sorted(missing)}")
            print(f"Verified {len(archive.namelist())} files in {final.name}.")
        path.replace(final)
    print("Ready to extract:", final.relative_to(ROOT.parent))


if __name__ == "__main__":
    main()

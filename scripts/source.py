"""Package only editable inputs and their documented deliverables."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, re
from archive import verify_zip, digest

root = Path(__file__).resolve().parents[1]
read = lambda file: json.loads((root / file).read_text(encoding="utf-8"))
version = read("package.json")["version"]
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    raise ValueError("Expected numeric release version")
name = "Orbit-" + version + "-source"
output = root / "release"
output.mkdir(exist_ok=True)
members = {}

def include(path):
    file = root / path
    if not file.is_file() or file.resolve() != file or not file.resolve().is_relative_to(root):
        raise ValueError("Invalid source input: " + str(file))
    members[name + "/" + file.relative_to(root).as_posix()] = file

for path in (
    "AGENTS.md README.md STATUS.md ANIMATION-STATE-DESIGN.md BLENDER-RIG-PLAN.md CHARACTER-PACK-SPEC.md "
    "DELIVERY-QUALITY-GATES.md PET-EVENTS-V1.md PET-PLUGIN-SPEC.md package.json package-lock.json "
    "companion/README.md companion/vite.config.js companion/package.json companion/package-lock.json "
    "companion/index.html companion/desktop/orbit.png companion/desktop/orbit.ico "
    "plugin/package.json plugin/README.md plugin/cordis.patch.yml plugin/install.ps1 "
    "characters/registry.json characters/ASSET-INTAKE.md blender/studio.py blender/atelier.py blender/surfaces.py "
    "ORBIT-3.0-BRIEF.md blender/collection_v3.py blender/parts.py blender/finish.py blender/expression.py "
    "previews/Orbit-motion.mp4 previews/Orbit-motion.jpg previews/Orbit-desktop.png previews/Orbit-live.mp4 previews/index.html "
    "previews/Orbit-arrival.mp4 previews/Orbit-eclipse.mp4 previews/helio/transmission.mp4 previews/helio/transmission.jpg "
    "previews/helio/silhouette.png previews/helio/colors.png previews/helio/portrait.png previews/helio/exploded.png "
    "previews/helio/assembly.png evidence/helio-transmission.json evidence/gallery.json evidence/gallery-helio.png evidence/gallery-mobile.png"
).split():
    include(path)
for folder in ("src","test","plugin","plugin/test","companion/src","companion/desktop","studies/31","studies/helio","studies/pip",
               "scripts","scripts/film","scripts/release-qa","scripts/installer"):
    for path in sorted((root / folder).iterdir()):
        if path.suffix in {".cjs",".mjs",".js",".css",".py",".html",".ps1",".cs",".manifest"}:
            include(path.relative_to(root))
for folder, extensions in [("test/fixtures/pip-classic",{".json",".png",".glb"}),("docs",{".md"}),
                           ("previews",{".jpg",".png",".mp4"}),("evidence",{".json",".md",".csv",".png",".jpg"})]:
    for path in sorted((root / folder).rglob("*")):
        if path.relative_to(root).as_posix() in {"evidence/gallery-mochi.png","evidence/resident-90.json"}:
            continue  # historical 3.0 measurements are in that release's source archive
        if path.is_file() and path.suffix in extensions:
            include(path.relative_to(root))

for entry in read("characters/registry.json")["characters"]:
    code = entry["id"]
    if not re.fullmatch("[a-z0-9_-]+", code) or entry["manifest"] != code + "/character.manifest.json":
        raise ValueError("Unexpected character path")
    manifest = "characters/" + entry["manifest"]
    include(manifest)
    character = read(manifest)
    runtime = character["runtime"]
    include("previews/blender/" + code + ".png")
    include("docs/motions/" + code + ".md")
    for page in range(1, (len(character["motions"]) + 14) // 15 + 1):
        for folder in ("motions", "detail"):
            include("previews/" + folder + "/" + code + "-" + str(page) + ".jpg")
    for item, suffix in [("model",".glb"),("preview",".png")]:
        filename = runtime[item]
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", filename) or not filename.endswith(suffix):
            raise ValueError("Unexpected character file")
        include("characters/" + code + "/" + filename)
    for ext in [".blend",".py"]:
        file = "blender/" + code + ext
        if code in ("pip","forge","luma","beat","fold","ink","mochi","nova","mio","zip","helio") or (root / file).is_file():
            include(file)
for file in (root / 'blender').glob('helio*.py'):
    include(file.relative_to(root))

with TemporaryDirectory(dir=output) as stage:
    archive = Path(stage) / (name + ".zip")
    verify_zip(members, archive)
    checksum = digest(archive.open("rb")).hex()
    receipt = archive.with_suffix(".zip.sha256")
    receipt.write_text(checksum + "  " + archive.name + "\n",encoding="ascii",newline="\n")
    for file in [archive,receipt]:
        file.replace(output / file.name)
    print(checksum, archive.name)

"""Export only the locked Windows x64 tarballs and the verified Electron runtime."""
from pathlib import Path
from tempfile import TemporaryDirectory
import base64, hashlib, json, os, re, subprocess, tarfile
from archive import digest, verify_zip

root = Path(__file__).resolve().parents[1]
version = json.loads((root / "package.json").read_text("utf-8"))["version"]
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    raise ValueError("Invalid Orbit version")
name = f"Orbit-{version}-build-kit-win-x64"
output = root / "release"
output.mkdir(exist_ok=True)
npm = Path(subprocess.check_output(["npm.cmd", "config", "get", "cache"], cwd=root, encoding="utf-8").strip())
cache = Path(os.getenv("electron_config_cache") or Path(os.environ["LOCALAPPDATA"]) / "electron/Cache")
members, records = {}, []

def require(condition, message):
    if not condition:
        raise ValueError(message)

electron = None
for source in ("package-lock.json", "companion/package-lock.json"):
    for key, spec in json.loads((root / source).read_text("utf-8"))["packages"].items():
        if not key or "win32" not in spec.get("os", ["win32"]) or "x64" not in spec.get("cpu", ["x64"]):
            continue
        algo, sri = spec["integrity"].split("-", 1)
        require(algo == "sha512", "Expected sha512 integrity")
        code = base64.b64decode(sri, validate=True).hex()
        rel = Path("_cacache/content-v2/sha512") / code[:2] / code[2:4] / code[4:]
        file = npm / rel
        with file.open("rb") as f:
            require(hashlib.file_digest(f, "sha512").hexdigest() == code, key + " integrity mismatch")
        members[f"{name}/npm/{rel.as_posix()}"] = file
        records.append({"lock": source, "name": key, "version": spec["version"], "integrity": spec["integrity"]})
        if key == "node_modules/electron":
            electron = spec["version"]
            with tarfile.open(file) as tar:
                checksums = json.load(tar.extractfile("package/checksums.json"))

require(electron and re.fullmatch(r"\d+\.\d+\.\d+", electron), "Electron not locked")
binary = f"electron-v{electron}-win32-x64.zip"
runtime = next((f for f in cache.glob("*/" + binary) if digest(f.open("rb")).hex() == checksums[binary]), None)
require(runtime, "Missing verified Electron runtime")
location = f"https://github.com/electron/electron/releases/download/v{electron}"
folder = hashlib.sha256(location.encode()).hexdigest()
members[f"{name}/electron/{folder}/{binary}"] = runtime
members[f"{name}/README.md"] = root / "docs/offline-build.md"
with TemporaryDirectory(dir=output) as temp:
    meta = Path(temp) / "inventory.json"
    meta.write_text(json.dumps({"orbit": version, "npm": records, "runtime": binary,
                               "sha256": checksums[binary]}, indent=2) + "\n", encoding="utf-8")
    members[f"{name}/inventory.json"] = meta
    archive = Path(temp) / (name + ".zip")
    verify_zip(members, archive)
    checksum = digest(archive.open("rb")).hex()
    receipt = archive.with_suffix(".zip.sha256")
    receipt.write_text(f"{checksum}  {archive.name}\n", encoding="ascii", newline="\n")
    for item in (archive, receipt):
        item.replace(output / item.name)
    print(checksum, archive.name)

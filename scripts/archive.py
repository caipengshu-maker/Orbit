"""ZIP a portable build, test all entries, then compare to the staged tree."""
from pathlib import Path
from sys import argv
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib

def digest(stream):
    with stream:
        return hashlib.file_digest(stream, "sha256").digest()

def verify_zip(members, path):
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=6) as z:
        for name, file in members.items():
            z.write(file, name)
    with ZipFile(path) as z:
        if z.namelist() != list(members):
            raise ValueError("ZIP listing does not match staged files")
        for name, file in members.items():
            if digest(z.open(name)) != digest(file.open("rb")):
                raise ValueError("ZIP content mismatch: " + name)
    print("Verified",len(members),"entries,", path.stat().st_size, "bytes",flush=True)

if __name__ == "__main__":
    root = Path(argv[1])
    members = {file.relative_to(root.parent).as_posix(): file
               for file in sorted(root.rglob('*')) if file.is_file()}
    verify_zip(members, Path(argv[2]))

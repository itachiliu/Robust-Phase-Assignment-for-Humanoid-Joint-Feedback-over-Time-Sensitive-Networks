"""Check the archived inputs without overwriting locally generated results."""
import csv
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile


ROOT = Path(__file__).resolve().parent


def check():
    if not __debug__:
        raise RuntimeError("Run without -O to enable the numerical checks.")
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for subdir in (Path("."), Path("batch"), Path("inet")):
            target = work / subdir
            target.mkdir(exist_ok=True)
            for script in (ROOT / subdir).glob("*.py"):
                shutil.copyfile(script, target / script.name)
        for name in ("batch/selected.csv", "batch/omnetpp.ini"):
            shutil.copyfile(ROOT / name, work / name)

        with (ROOT / "batch/selected.csv").open(newline="") as stream:
            ids = [int(row["id"]) for row in csv.DictReader(stream)]
        files = {f"batch/logs/{i}.txt" for i in ids}
        files.update(["inet/completed.txt", "audit.csv", "layouts.csv",
                      "results.csv", "allocations.csv"])
        with tarfile.open(ROOT / "reference.tar.xz", "r:xz") as archive:
            for item in archive:
                if item.name not in files or not item.isfile():
                    raise ValueError(f"Unexpected reference file: {item.name}")
                files.remove(item.name)
                path = work / item.name
                path.parent.mkdir(exist_ok=True, parents=True)
                with archive.extractfile(item) as src, path.open("wb") as dest:
                    shutil.copyfileobj(src, dest)
        if files:
            raise FileNotFoundError(sorted(files))
        for script in ("verify.py", "batch/batch.py", "batch/assess.py", "batch/summary.py"):
            subprocess.run([sys.executable, script], cwd=work, check=True)


if __name__ == "__main__":
    check()

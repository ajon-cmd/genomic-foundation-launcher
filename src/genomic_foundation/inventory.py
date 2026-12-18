"""Read-only input discovery and optionally streamed fingerprints."""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from . import __version__

# Classification by filename only, not content validation.
SUFFIXES = (
    (".fastq.gz", "FASTQ"), (".fq.gz", "FASTQ"), (".fastq", "FASTQ"), (".fq", "FASTQ"),
    (".gvcf.gz", "GVCF"), (".g.vcf.gz", "GVCF"), (".gvcf", "GVCF"), (".g.vcf", "GVCF"),
    (".vcf.gz", "VCF"), (".vcf", "VCF"), (".bcf", "BCF"),
    (".bam", "BAM"), (".cram", "CRAM"), (".bai", "BAI"), (".crai", "CRAI"),
    (".tbi", "TBI"), (".csi", "CSI"), (".fai", "FAI"), (".gzi", "GZI"),
    (".fasta.gz", "FASTA"), (".fa.gz", "FASTA"), (".fasta", "FASTA"), (".fa", "FASTA"),
)


def file_type(path):
    name = Path(path).name.lower()
    return next((kind for suffix, kind in SUFFIXES if name.endswith(suffix)), None)


def _metadata(path):
    stat = path.stat()
    return (stat.st_size, stat.st_mtime_ns, stat.st_dev, stat.st_ino)


def fingerprint(path, block_size=8 * 1024 * 1024):
    if block_size <= 0:
        raise ValueError("block size must be positive")
    before = _metadata(path)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(block_size), b""):
            digest.update(block)
    if _metadata(path) != before:
        raise RuntimeError("Input changed while hashing")
    return digest.hexdigest()


def _walk_error(error):
    raise error


def _source_revision():
    root = Path(__file__).resolve().parents[2]
    if not (root / ".git").exists():
        return None
    try:
        result = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            text=True, stderr=subprocess.DEVNULL,
        ).strip()
        clean = not subprocess.check_output(
            ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"],
            text=True,
        ).strip()
        return {"commit": result, "tracked_files_clean": clean}
    except (OSError, subprocess.CalledProcessError):
        return None


def inventory(input_dir, *, hash_files=False):
    root = Path(input_dir).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Input must be a directory")
    entries = []
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=_walk_error):
        parent = Path(directory)
        dirs[:] = sorted(d for d in dirs if not (parent / d).is_symlink())
        for name in sorted(files):
            path = parent / name
            kind = file_type(path)
            if not kind or path.is_symlink() or not path.is_file():
                continue
            before = _metadata(path)
            digest = fingerprint(path) if hash_files else None
            if _metadata(path) != before:
                raise RuntimeError("Input changed during inventory")
            entries.append({
                "relative_path": path.relative_to(root).as_posix(),
                "filename_type": kind,
                "bytes": before[0],
                "sha256": digest,
                "status": "HASHED" if hash_files else "DISCOVERED_NOT_HASHED",
                "content_validation": "NOT_RUN",
            })
    return {
        "schema_version": 1, "software_version": __version__,
        "source_revision": _source_revision(), "python_version": platform.python_version(),
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "filename discovery and optional local file fingerprints only",
        "entries": sorted(entries, key=lambda item: item["relative_path"]),
    }


def _overlaps(a, b):
    return a == b or a in b.parents or b in a.parents


def write_inventory(input_dir, output_dir, *, hash_files=False):
    source = Path(input_dir).resolve(strict=True)
    destination = Path(output_dir).resolve()
    repo = Path(__file__).resolve().parents[2]
    if _overlaps(source, destination) or _overlaps(repo, destination) or _overlaps(repo, source):
        raise ValueError("Inputs and reports must be separate, outside the repository")
    report = inventory(source, hash_files=hash_files)
    destination.mkdir(parents=True, exist_ok=True)
    # Unique filename; publish via rename only after complete write.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination,
                                     prefix=".inventory-", suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    final = destination / (temporary.name[1:-4] + ".json")
    try:
        if final.exists():
            raise FileExistsError(final)
        os.replace(temporary, final)
    finally:
        temporary.unlink(missing_ok=True)
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--hash", action="store_true", help="Read complete files for SHA-256")
    args = parser.parse_args()
    result = write_inventory(args.input_dir, args.output_dir, hash_files=args.hash)
    print("Private inventory saved:", result.name)


if __name__ == "__main__":
    main()

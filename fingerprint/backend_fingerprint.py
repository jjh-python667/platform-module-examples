from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess

BACKEND_COMMIT_RE = re.compile(r"[A-Za-z0-9._-]{4,64}")

def _git_short_head(repo_root: Path) -> str:
    try:
        res = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--short=12", "HEAD"],
            capture_output=True, text=True, timeout=3, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if res.returncode == 0 and BACKEND_COMMIT_RE.fullmatch(res.stdout.strip()):
            return res.stdout.strip()
    except OSError:
        pass
    return ""

_BACKEND_SOURCE_ROOTS = ("core", "orchestrator", "worker", "tools", "guest_agent", "services")

_EXCLUDED_DIR_NAMES = frozenset({
    "__pycache__", ".pytest_cache", ".git", ".venv", "venv",
    "node_modules", "tests", "test", "tmp", "temp", "dist", "build",
})

def _collect_backend_source_files(root: Path) -> list[Path]:
    """Deterministically collect ALL backend runtime source files across the repo tree."""
    collected: dict[str, Path] = {}
    for dir_name in _BACKEND_SOURCE_ROOTS:
        base = root / dir_name
        if not base.is_dir():
            continue
        for cur_root, dirs, files in os.walk(base, followlinks=False):
            dirs[:] = sorted(
                d for d in dirs
                if not d.startswith(".") and d.casefold() not in _EXCLUDED_DIR_NAMES
            )
            cur_path = Path(cur_root)
            for fname in sorted(files):
                if not fname.endswith((".py", ".sql")):
                    continue
                fpath = cur_path / fname
                try:
                    rel = fpath.relative_to(root).as_posix()
                except ValueError:
                    continue
                collected[rel] = fpath
    # Include root-level Python, SQL and VBS files.
    if root.is_dir():
        for entry in sorted(root.iterdir()):
            if entry.is_file() and entry.suffix.lower() in (".vbs", ".py", ".sql") and not entry.name.startswith("."):
                try:
                    rel = entry.relative_to(root).as_posix()
                except ValueError:
                    continue
                collected[rel] = entry
    return [collected[k] for k in sorted(collected)]

def backend_build_id(*, repo_root: Path | None = None) -> str:
    """Compute deterministic full-tree backend build identity across core/, orchestrator/, worker/, tools/, and root *.vbs."""
    core_dir = (repo_root / "core") if repo_root is not None else Path(__file__).resolve().parent
    root = repo_root if repo_root is not None else core_dir.parent
    commit = _git_short_head(root)

    tracked_files = _collect_backend_source_files(root)

    hasher = sha256()
    for path in tracked_files:
        rel_label = path.relative_to(root).as_posix()
        data = path.read_bytes()
        hasher.update(rel_label.encode("utf-8"))
        hasher.update(b"\x00")
        hasher.update(str(len(data)).encode("ascii"))
        hasher.update(b"\x00")
        hasher.update(data)
        hasher.update(b"\n")

    fp = hasher.hexdigest()[:16]
    tag = f"{commit}-{fp}" if commit else f"fp-{fp}"
    return tag[:64]

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Compute a backend checkout fingerprint")
    parser.add_argument("repo_root", type=Path)
    root = parser.parse_args().repo_root.resolve()
    if not root.is_dir():
        parser.error("repo_root must be a directory")
    print(backend_build_id(repo_root=root))

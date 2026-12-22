"""Read retired documentation from the fixed pre-consolidation commit.

Only the original guides and submissions are eligible. Application assets,
source code, configurations and research evidence always use their live paths.
"""
import argparse
import hashlib
from functools import lru_cache
from pathlib import Path, PurePosixPath
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "5f161f2fb7b2fa08266c321530e68492330e4295"
N34 = "f32bdfe01d0b4f4b71ac367a1385c478622c5c34"
KEEP = {
    "README.md", "docs/reproducibility.md",
    "docs/proposal/Rahul_Thesis_Proposal.docx",
    "docs/proposal/Rahul_Thesis_Proposal_Final.docx",
}


def _git(root, *args):
    try:
        return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"Cannot read the documentation snapshot {SNAPSHOT}. "
            "Fetch the study-docs-pre-consolidation tag in a full Git checkout."
        ) from exc


@lru_cache(maxsize=4)
def retired(root):
    """Select only files retired by the consolidation, independent of later edits."""
    names = _git(root, "ls-tree", "-r", "--name-only", "-z", SNAPSHOT, "--",
                 "docs", "data/raw/real_damage/README.md", "tools/streamlit_scheduler/README.md",
                 "streamlit_assets/museum_visit/media/README.txt",
                 "streamlit_assets/rooms/archive_portraits/README.md").decode().split("\0")
    selected = frozenset(p for p in names if p not in KEEP and
                         p.endswith((".md", ".docx", ".pptx", ".pdf", "/README.txt")))
    if len(selected) != 70:
        raise ValueError(f"Unexpected historical document count: {len(selected)}")
    return selected


def _path(root, relative):
    root = Path(root).resolve()
    target = root / relative
    if not target.resolve().is_relative_to(root) or target.is_symlink():
        raise ValueError(f"Unsafe documentation path: {relative}")
    return target


@lru_cache(maxsize=128)
def _original(root, relative):
    if relative not in retired(root):
        raise FileNotFoundError(relative)
    raw = _git(root, "cat-file", "blob", f"{SNAPSHOT}:{relative}")
    if not raw or raw.startswith(b"version https://git-lfs.github.com/spec/v1"):
        raise ValueError(f"Missing original bytes: {relative}")
    return raw


def validation_bytes(root, relative):
    """Read the working file first, even if it differs from its expected hash."""
    path = _path(root, relative)
    if path.exists() or not relative.endswith(".md"):
        return path.read_bytes()
    # These are the only retired documents referenced by the museum checks.
    if not (PurePosixPath(relative).parent == PurePosixPath("docs/dashboard_design_finalists")
            or relative in {"docs/stability_lab_asset_checkpoint.md",
                            "docs/trustworthiness_asset_checkpoint.md",
                            "streamlit_assets/rooms/archive_portraits/README.md"}):
        raise FileNotFoundError(relative)
    return _original(Path(root).resolve(), relative)


def governing_contracts(root):
    """N34 pinned earlier versions of five documents which later gained notes."""
    import yaml

    config = root / "config/evaluation/dashboard_assets.yaml"
    policy = yaml.safe_load(config.read_text(encoding="utf-8-sig"))
    contracts = {}
    for spec in policy["dashboard_assets"]["governing_contracts"].values():
        path = spec["path"]
        if path not in retired(root):
            raise ValueError(f"Unknown N34 contract: {path}")
        raw = _git(root, "cat-file", "blob", f"{N34}:{path}")
        if hashlib.sha256(raw).hexdigest() != spec["sha256"]:
            raise ValueError(f"N34 contract checksum mismatch: {path}")
        contracts[path] = raw
    if len(contracts) != 5:
        raise ValueError("Expected five distinct N34 documents")
    return contracts


def check_documents(root, restore=False):
    """Verify every archived document before optionally restoring absent inputs."""
    root = Path(root).resolve()
    contracts = governing_contracts(root)
    missing = []
    for name in sorted(retired(root)):
        original = _original(root, name)
        # Always verify the checkpoint copy, but restore the exact N34 inputs.
        original = contracts.get(name, original)
        file = _path(root, name)
        if file.exists():
            current = file.read_bytes()
            if name not in contracts and name.endswith((".md", ".txt")):
                current = current.replace(b"\r\n", b"\n")
                original = original.replace(b"\r\n", b"\n")
            if current != original:
                raise ValueError(f"Conflicting local copy: {name}")
        else:
            missing.append((file, original))
    if restore:
        for path, raw in missing:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                handle.write(raw)
    return len(missing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["verify", "restore"],
                        help="restore adds the retired documents to a disposable checkout")
    args = parser.parse_args()
    restore = args.command == "restore"
    count = check_documents(ROOT, restore=restore)
    print(f"Verified {len(retired(ROOT))} archived files at {SNAPSHOT} and five N34 contract hashes.")
    if restore:
        print(f"Recovered {count} missing documents without overwriting existing files.")

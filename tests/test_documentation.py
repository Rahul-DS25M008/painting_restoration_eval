"""Protect the maintained guides from broken links and local-only evidence paths."""
import functools
from pathlib import Path
import posixpath
import re
import subprocess
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


@functools.lru_cache(maxsize=None)
def anchors(relative):
    text = (ROOT / relative).read_text(encoding="utf-8-sig")
    headings = re.findall(r"^#+ (.+)$", text, re.MULTILINE)
    ids = {re.sub(r"[^\w -]", "", h.strip().lower()).replace(" ", "-") for h in headings}
    return ids.union(re.findall(r'<a id="([^"]+)"', text))


class DocumentationTests(unittest.TestCase):
    @unittest.skipUnless((ROOT / ".git").exists(), "Requires a Git checkout")
    def test_local_links_and_sections(self):
        # Ignored bulk outputs can exist locally while being absent on GitHub.
        names = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, encoding="utf-8",
        ).split("\0")
        files = set(names)
        errors = []
        for source in sorted(files):
            if not source.endswith(".md") or source.startswith("outputs/"):
                continue
            text = (ROOT / source).read_text(encoding="utf-8-sig")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                url = urlsplit(link.strip("<>"))
                if url.scheme or url.netloc:
                    continue
                path = unquote(url.path)
                target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
                if target not in files:
                    if not any(f.startswith(target + "/") for f in files):
                        errors.append((source, link))
                elif not (ROOT / target).is_file():
                    errors.append((source, link))
                elif target.endswith(".md") and url.fragment and unquote(url.fragment) not in anchors(target):
                    errors.append((source, link))
        self.assertEqual(errors, [])

    def test_academy_document_references(self):
        source = (ROOT / "docs/academy/source.html").read_text(encoding="utf-8")
        for guide in set(re.findall(r"docs/[\w./-]+\.md\b", source)):
            self.assertTrue((ROOT / guide).is_file(), guide)

    def test_retired_inputs_are_recoverable(self):
        from tools import study_documents as history
        names = history.retired(ROOT)
        self.assertEqual(len(names), 70)
        self.assertFalse(names & history.KEEP)
        self.assertEqual(len(history.governing_contracts(ROOT)), 5)
        for directory in ("config/evaluation", "config/datasets", "config/experiments"):
            for config in (ROOT / directory).glob("*.yaml"):
                for name in re.findall(r"docs/[\w./-]+\.md\b", config.read_text(encoding="utf-8-sig")):
                    if config.stem in {"dashboard_assets", "supervisor_package"} and name in names:
                        self.assertTrue(history._original(ROOT, name))
                    else:
                        self.assertTrue((ROOT / name).is_file(), (config, name))

    def test_recovery_never_hides_local_edits_or_missing_assets(self):
        import tempfile
        from unittest.mock import patch
        from tools import study_documents as history
        name = "docs/dashboard_design_finalists/research_archive_steps_1_to_3.md"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / name
            path.parent.mkdir(parents=True)
            with patch.object(history, "_original", return_value=b"checkpoint") as read:
                self.assertEqual(history.validation_bytes(root, name), b"checkpoint")
                path.write_bytes(b"edited")
                self.assertEqual(history.validation_bytes(root, name), b"edited")
                for missing in ("docs/study.md", "README.md", "streamlit_app.py",
                                "streamlit_assets/museum_visit/controller.js", "image.png"):
                    with self.assertRaises(FileNotFoundError):
                        history.validation_bytes(root, missing)
                read.assert_called_once_with(root.resolve(), name)

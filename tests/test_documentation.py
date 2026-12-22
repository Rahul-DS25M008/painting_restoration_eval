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

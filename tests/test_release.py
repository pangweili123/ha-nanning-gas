"""Check that published installation links match the packaged release."""
import unittest

from build import PKG, ROOT, load


class ReleaseDocumentationTest(unittest.TestCase):
    def test_release_links_and_archive_name_match_manifest(self):
        version = load(PKG / "manifest.json")["version"]
        repository = "https://github.com/pangweili123/ha-nanning-gas"
        archive_name = f"nanning_gas-{version}.zip"
        release_tag_url = f"{repository}/releases/tag/v{version}"
        docs = (
            "README.md", "README.en.md", "docs/install.zh-Hans.md", "docs/install.en.md"
        )
        for filename in docs:
            with self.subTest(filename=filename):
                content = (ROOT / filename).read_text(encoding="utf-8")
                self.assertIn(f"]({release_tag_url})", content)
                self.assertIn(f"`{archive_name}`", content)

        release_notes = (ROOT / "RELEASE.md").read_text(encoding="utf-8")
        asset_url = f"{repository}/releases/download/v{version}"
        self.assertIn(f"]({asset_url}/{archive_name})", release_notes)
        self.assertIn(f"]({asset_url}/SHA256SUMS.txt)", release_notes)

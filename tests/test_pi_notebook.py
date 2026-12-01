"""Check that the Pi smoke notebook's bundle is part of the JupyterLite site."""

import json
import unittest
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
NOTEBOOK = CONTENT / "pi-coding-agent.ipynb"
BUNDLE = CONTENT / "pi-coding-agent" / "index.js"


class PiNotebookTest(unittest.TestCase):
    def test_notebook_uses_the_javascript_kernel(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        self.assertEqual(notebook["metadata"]["kernelspec"]["name"], "javascript")

    def test_notebook_loads_deployed_bundle_in_both_kernel_modes(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        import_cell = "".join(notebook["cells"][1]["source"])
        self.assertTrue(BUNDLE.is_file())
        self.assertTrue((BUNDLE.parent / "THIRD-PARTY-LICENSES.txt").is_file())
        self.assertIn("new URL('../files/pi-coding-agent/index.js', document.baseURI)", import_cell)
        self.assertIn(
            "new URL('../../../../files/pi-coding-agent/index.js', location.href)",
            import_cell,
        )

        iframe_url = urljoin(
            "https://example.test/a2ui-jupyterlite-demo/lab/index.html",
            "../files/pi-coding-agent/index.js",
        )
        worker_url = urljoin(
            "https://example.test/a2ui-jupyterlite-demo/extensions/"
            "@jupyterlite/javascript-kernel-extension/static/worker.js",
            "../../../../files/pi-coding-agent/index.js",
        )
        expected = "https://example.test/a2ui-jupyterlite-demo/files/pi-coding-agent/index.js"
        self.assertEqual(iframe_url, expected)
        self.assertEqual(worker_url, expected)

    def test_setup_registers_the_configured_agnes_provider(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        setup_cell = "".join(notebook["cells"][2]["source"])
        self.assertIn("baseURL: 'https://apihub.agnes-ai.com/v1'", setup_cell)
        self.assertIn("id: 'Agnes'", setup_cell)
        self.assertIn("model: 'agnes-3.0-flash'", setup_cell)
        self.assertIn("provider: 'generic'", setup_cell)
        self.assertIn("apiKey: 'no-ai-key'", setup_cell)
        self.assertIn("registerProvider(providerSettings.id", setup_cell)
        self.assertIn("api = 'openai-completions'", setup_cell)
        self.assertIn("InMemoryCredentialStore", setup_cell)

    def test_setup_uses_explicit_display_for_kernel_compatibility(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        setup_cell = "".join(notebook["cells"][2]["source"]).rstrip()
        self.assertIn("display({", setup_cell)
        self.assertTrue(setup_cell.endswith("});"))


if __name__ == "__main__":
    unittest.main()

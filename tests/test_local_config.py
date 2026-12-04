"""Safe configuration recovery tests with temporary files and fake values."""
import tempfile
import unittest
from pathlib import Path

from scripts.check_local_config import inspect_config, FIELDS


class TestLocalConfigInventory(unittest.TestCase):
    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            result = inspect_config(Path(directory) / ".env")
        self.assertEqual(len(result), len(FIELDS))
        self.assertEqual(result["GOOGLE_API_KEY"], "missing")

    def test_placeholders_and_present_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text(
                "DB_PASSWORD=your_database_password\n"
                "GOOGLE_API_KEY='local-test-only'\n"
                "OIDC_ISSUER=https://identity-provider.example\n"
                "DB_HOST=localhost\n"
                "# SPORTMONKS_API_TOKEN=unused\n",
                encoding="utf-8",
            )
            result = inspect_config(path)
        self.assertEqual(result["DB_PASSWORD"], "placeholder")
        self.assertEqual(result["GOOGLE_API_KEY"], "present")
        self.assertEqual(result["OIDC_ISSUER"], "placeholder")
        self.assertEqual(result["SPORTMONKS_API_TOKEN"], "missing")

    def test_does_not_return_secret_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text("DB_PASSWORD=topsecret-test-only\n", encoding="utf-8")
            result = inspect_config(path)
        self.assertEqual(result["DB_PASSWORD"], "present")
        self.assertNotIn("topsecret-test-only", str(result))


if __name__ == "__main__":
    unittest.main()

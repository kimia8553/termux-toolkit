import unittest
import main


class ToolkitTests(unittest.TestCase):

    def test_storage_has_expected_fields(self):
        result = main.storage_info(".")
        self.assertIn("Total", result)
        self.assertIn("Used", result)
        self.assertIn("Free", result)

    def test_network_info_has_expected_tools(self):
        result = main.network_info()
        self.assertEqual(
            set(result),
            {"ping", "curl", "wget", "ip"}
        )

    def test_report_contains_sections(self):
        report = main.build_report()
        self.assertIn("Diagnostic Report", report)
        self.assertIn("[Device]", report)
        self.assertIn("[CPU]", report)
        self.assertIn("[Memory]", report)
        self.assertIn("[Storage]", report)


if __name__ == "__main__":
    unittest.main()

import unittest
from parser import extract_domain, categorize_domain, parse_history


class TestExtractDomain(unittest.TestCase):

    def test_basic_url(self):
        self.assertEqual(extract_domain("https://www.youtube.com/watch?v=abc"), "youtube.com")

    def test_no_www(self):
        self.assertEqual(extract_domain("https://github.com/repo"), "github.com")

    def test_subdomain(self):
        self.assertEqual(extract_domain("https://docs.google.com/document"), "docs.google.com")

    def test_no_https(self):
        self.assertEqual(extract_domain("youtube.com"), "youtube.com")

    def test_empty(self):
        self.assertEqual(extract_domain(""), "")


class TestCategorizeDomain(unittest.TestCase):

    def test_entertainment(self):
        self.assertEqual(categorize_domain("youtube.com"), "Entertainment")

    def test_tracker(self):
        self.assertEqual(categorize_domain("doubleclick.net"), "Tracker / Ad Network")

    def test_social(self):
        self.assertEqual(categorize_domain("instagram.com"), "Social Media")

    def test_education(self):
        self.assertEqual(categorize_domain("github.com"), "Technology & Dev")

    def test_unknown(self):
        self.assertEqual(categorize_domain("randomsite12345.com"), "Uncategorized")


class TestParseHistory(unittest.TestCase):

    def test_chrome_json(self):
        sample = '{"Browser History": [{"url": "https://youtube.com", "title": "Test", "time_usec": 0}]}'
        result = parse_history("test.json", sample)
        self.assertEqual(result["total_visits"], 1)
        self.assertEqual(result["category_counts"]["Entertainment"], 1)

    def test_multiple_entries(self):
        sample = '{"Browser History": [{"url": "https://youtube.com", "title": "T", "time_usec": 0}, {"url": "https://github.com", "title": "G", "time_usec": 0}]}'
        result = parse_history("test.json", sample)
        self.assertEqual(result["total_visits"], 2)
        self.assertEqual(result["unique_domains"], 2)

    def test_tracker_detection(self):
        sample = '{"Browser History": [{"url": "https://doubleclick.net/pixel", "title": "", "time_usec": 0}]}'
        result = parse_history("test.json", sample)
        self.assertEqual(result["tracker_count"], 1)

    def test_empty_history(self):
        sample = '{"Browser History": []}'
        result = parse_history("test.json", sample)
        self.assertIn("error", result)


if __name__ == '__main__':
    unittest.main(verbosity=2)
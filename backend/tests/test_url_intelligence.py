import unittest

from core.url_intelligence import analyze_url, url_risk_score


class UrlIntelligenceTest(unittest.TestCase):
    def test_plain_domain_has_few_signals(self):
        report = analyze_url("example.com/help")
        self.assertEqual(report["domain"], "example.com")
        self.assertEqual(report["level"], "LOW SIGNALS")
        self.assertEqual(report["signals"], [])

    def test_deceptive_destination_flags_actual_host_without_retaining_secrets(self):
        report = analyze_url("https://trusted.example:secret@destination.invalid/?token=private")
        self.assertEqual(report["domain"], "destination.invalid")
        self.assertEqual(report["level"], "HIGH RISK")
        self.assertNotIn("secret", str(report))
        self.assertNotIn("private", str(report))

    def test_shortener_match_respects_domain_boundaries(self):
        self.assertEqual(analyze_url("bit.ly:443/example")["level"], "REVIEW")
        self.assertEqual(analyze_url("https://bit.ly.example.com")["level"], "LOW SIGNALS")

    def test_internationalized_domain_is_shown_in_ascii(self):
        report = analyze_url("https://faß.example")
        self.assertEqual(report["domain"], "xn--fa-hia.example")
        self.assertEqual(report["level"], "REVIEW")

    def test_embedded_links_keep_ipv6_brackets_and_decode_path(self):
        result = url_risk_score("Use (HTTPS://[2001:db8::8]/%6cogin) or www.example.com/help.")
        self.assertEqual([link["domain"] for link in result["links"]], ["2001:db8::8", "www.example.com"])
        self.assertEqual(result["url_risk"], 0.75)

    def test_invalid_urls_are_rejected(self):
        for url in ("javascript:alert(1)", "https://", "https://example.com:99999", "two words"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                analyze_url(url)


if __name__ == "__main__":
    unittest.main()

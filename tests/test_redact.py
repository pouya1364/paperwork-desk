import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plugins", "paperwork-desk", "skills", "paperwork-desk", "scripts"))
import redact as R  # noqa: E402


def make_tax_id(first10):
    """Append the ISO 7064 MOD 11,10 check digit to 10 fake digits."""
    product = 10
    for c in first10:
        total = (int(c) + product) % 10 or 10
        product = (total * 2) % 11
    check = 11 - product
    return first10 + str(0 if check == 10 else check)


FAKE_IBAN = "DE89 3704 0044 0532 0130 00"      # textbook example IBAN, not a real account
FAKE_CARD = "4111 1111 1111 1111"              # standard test card number
FAKE_TAX_ID = make_tax_id("6509574271")


class Validators(unittest.TestCase):
    def test_iban(self):
        self.assertTrue(R.iban_ok(FAKE_IBAN))
        self.assertTrue(R.iban_ok("GB82WEST12345698765432"))
        self.assertFalse(R.iban_ok("DE89 3704 0044 0532 0130 01"))

    def test_luhn(self):
        self.assertTrue(R.luhn_ok(FAKE_CARD))
        self.assertFalse(R.luhn_ok("4111 1111 1111 1112"))

    def test_tax_id(self):
        self.assertTrue(R.tax_id_de_ok(FAKE_TAX_ID))
        bad = FAKE_TAX_ID[:-1] + str((int(FAKE_TAX_ID[-1]) + 1) % 10)
        self.assertFalse(R.tax_id_de_ok(bad))
        self.assertFalse(R.tax_id_de_ok("0" + FAKE_TAX_ID[1:]))

    def test_uk_identifiers(self):
        out, _ = R.redact("NI number QQ 12 34 56 C, also QQ123456C; UTR 12345 67890 and 1234567890; dated 28/04/2026")
        for s in ("QQ 12 34 56 C", "QQ123456C", "12345 67890", "1234567890"):
            self.assertNotIn(s, out)
        self.assertIn("28/04/2026", out)

    def test_us_identifiers(self):
        out, _ = R.redact("SSN 123-45-6789, ITIN 912-70-1234, EIN 12-3456789, notice date 07/14/2026")
        for s in ("123-45-6789", "912-70-1234", "12-3456789"):
            self.assertNotIn(s, out)
        self.assertIn("07/14/2026", out)

    def test_bsn(self):
        self.assertTrue(R.bsn_nl_ok("111222333"))  # well-known test number, passes the eleven test
        self.assertFalse(R.bsn_nl_ok("111222334"))
        self.assertFalse(R.bsn_nl_ok("000000000"))
        out, _ = R.redact("BSN 111222333, aanslagnummer 1112.22.333.H.46.01, datum 20-02-2026, kenmerk 111222334")
        self.assertNotIn("111222333", out)
        self.assertNotIn("1112.22.333", out)
        self.assertIn("20-02-2026", out)
        self.assertIn("111222334", out)


class Redaction(unittest.TestCase):
    def test_masks_everything(self):
        text = (
            "IBAN: %s\nKarte %s\nSteuer-ID %s\nSteuernummer 27/123/45678\n"
            "SV-Nr. 12 150385 M 123\nVersichertennummer A123456789\nSSN 123-45-6789\n"
            "Personalausweis: T22000129\nTel. +49 30 1234567, 030/98765432\nMail max.muster@example.org\n"
            % (FAKE_IBAN, FAKE_CARD, FAKE_TAX_ID))
        out, mapping = R.redact(text)
        for raw in (FAKE_IBAN, FAKE_CARD, FAKE_TAX_ID, "27/123/45678", "12 150385 M 123", "A123456789",
                    "123-45-6789", "T22000129", "1234567", "98765432", "max.muster@example.org"):
            self.assertNotIn(raw, out, raw)
        for ph in ("[IBAN_1]", "[CARD_1]", "[TAX_ID_DE_1]", "[TAX_NUMBER_DE_1]", "[SVNR_DE_1]",
                   "[KVNR_DE_1]", "[SSN_US_1]", "[ID_DOCUMENT_1]", "[PHONE_1]", "[PHONE_2]", "[EMAIL_1]"):
            self.assertIn(ph, out, ph)
        self.assertEqual(mapping["[IBAN_1]"], FAKE_IBAN)

    def test_keeps_dates_amounts_and_references(self):
        text = "Bescheid vom 02.03.2026, Betrag 1.234,56 EUR, Az. 12 AB 345/26, 10115 Berlin, 01067 Dresden"
        out, mapping = R.redact(text)
        self.assertEqual(out, text)
        self.assertEqual(mapping, {})

    def test_invalid_checksums_not_masked(self):
        text = "Nummer 4111 1111 1111 1112 und DE89 3704 0044 0532 0130 01"
        out, _ = R.redact(text, skip={"phone"})
        self.assertIn("4111 1111 1111 1112", out)

    def test_same_value_same_placeholder(self):
        out, mapping = R.redact("%s ... %s" % (FAKE_IBAN, FAKE_IBAN))
        self.assertEqual(out.count("[IBAN_1]"), 2)
        self.assertEqual(len(mapping), 1)

    def test_skip(self):
        out, _ = R.redact("max@example.org", skip={"email"})
        self.assertEqual(out, "max@example.org")

    def test_cli_writes_nothing_but_stdout(self):
        import io
        import contextlib
        buf = io.StringIO()
        old = sys.stdin
        sys.stdin = io.StringIO("IBAN %s" % FAKE_IBAN)
        try:
            with contextlib.redirect_stdout(buf):
                R.main([])
        finally:
            sys.stdin = old
        self.assertEqual(buf.getvalue(), "IBAN [IBAN_1]")


if __name__ == "__main__":
    unittest.main()

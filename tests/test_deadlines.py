import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plugins", "paperwork-desk", "skills", "paperwork-desk", "scripts"))
import deadlines as D  # noqa: E402


def one(out, name):
    return next(r for r in out["deadlines"] if r["name"] == name)


class Calendar(unittest.TestCase):
    def test_easter(self):
        self.assertEqual(D.easter(2025), date(2025, 4, 20))
        self.assertEqual(D.easter(2026), date(2026, 4, 5))
        self.assertEqual(D.easter(2027), date(2027, 3, 28))
        self.assertEqual(D.easter(2030), date(2030, 4, 21))

    def test_add_months_clamps_to_month_end(self):
        self.assertEqual(D.add_months(date(2026, 1, 31), 1), date(2026, 2, 28))
        self.assertEqual(D.add_months(date(2024, 1, 31), 1), date(2024, 2, 29))
        self.assertEqual(D.add_months(date(2024, 2, 29), 12), date(2025, 2, 28))
        self.assertEqual(D.add_months(date(2026, 12, 15), 1), date(2027, 1, 15))
        self.assertEqual(D.add_months(date(2026, 9, 1), -2), date(2026, 7, 1))

    def test_berlin_holidays(self):
        with open(os.path.join(D.PACKS, "de", "holidays.json"), encoding="utf-8") as f:
            hol = D.Holidays(__import__("json").load(f), "BE")
        self.assertEqual(hol.holiday(date(2026, 3, 8)), "Frauentag")
        self.assertEqual(hol.holiday(date(2026, 4, 6)), "Ostermontag")
        self.assertEqual(hol.holiday(date(2026, 5, 14)), "Christi Himmelfahrt")
        self.assertEqual(hol.holiday(date(2026, 5, 25)), "Pfingstmontag")
        self.assertEqual(hol.holiday(date(2026, 10, 3)), "Tag der Deutschen Einheit")
        self.assertIsNone(hol.holiday(date(2026, 10, 31)))  # Reformationstag is not a Berlin holiday
        self.assertEqual(hol.warnings, [])

    def test_dutch_holidays(self):
        with open(os.path.join(D.PACKS, "nl", "holidays.json"), encoding="utf-8") as f:
            hol = D.Holidays(__import__("json").load(f))
        self.assertEqual(hol.holiday(date(2026, 4, 3)), "Goede Vrijdag")
        self.assertEqual(hol.holiday(date(2026, 4, 27)), "Koningsdag")
        self.assertEqual(hol.holiday(date(2027, 5, 5)), "Bevrijdingsdag (5 mei)")  # every year, not only lustrum years
        self.assertEqual(hol.holiday(date(2026, 5, 25)), "Tweede Pinksterdag")
        self.assertIsNone(hol.holiday(date(2026, 5, 1)))
        self.assertEqual(hol.warnings, [])  # national list only: no region needed

    def test_uk_dated_holidays_and_coverage(self):
        with open(os.path.join(D.PACKS, "uk", "holidays.json"), encoding="utf-8") as f:
            hol = D.Holidays(__import__("json").load(f))
        self.assertEqual(hol.holiday(date(2026, 12, 28)), "Boxing Day (substitute day)")
        self.assertEqual(hol.holiday(date(2027, 3, 29)), "Easter Monday")
        self.assertIsNone(hol.holiday(date(2026, 12, 26)))  # Saturday: the substitute day counts instead
        self.assertEqual(hol.warnings, [])
        hol.holiday(date(2031, 1, 1))  # outside the listed years: warn, never guess
        self.assertTrue(any("2031" in w for w in hol.warnings))

    def test_uk_counting(self):
        out = D.compute("uk", "council_tax_reminder", {"document_date": "2026-11-10"})
        self.assertEqual(one(out, "pay_instalments")["date"], "2026-11-16")  # "7 days beginning with"
        out = D.compute("uk", "county_court_claim", {"document_date": "2027-03-11"})
        self.assertIn("2 working days", one(out, "response")["how"][0])
        out = D.compute("uk", "county_court_claim", {"document_date": "2031-01-02"})
        self.assertTrue(one(out, "response")["warnings"])  # year outside the holiday list

    def test_us_observed_holidays(self):
        with open(os.path.join(D.PACKS, "us", "holidays.json"), encoding="utf-8") as f:
            hol = D.Holidays(__import__("json").load(f))
        self.assertEqual(hol.holiday(date(2026, 1, 19)), "Dr. Martin Luther King, Jr.'s Birthday")  # 3rd Monday
        self.assertEqual(hol.holiday(date(2026, 5, 25)), "Memorial Day")  # last Monday
        self.assertEqual(hol.holiday(date(2026, 7, 3)), "Independence Day (observed)")  # Saturday -> Friday
        self.assertEqual(hol.holiday(date(2028, 4, 17)), "District of Columbia Emancipation Day (observed)")  # Sunday -> Monday
        self.assertEqual(hol.holiday(date(2027, 12, 31)), "New Year's Day (observed)")  # crosses the year line
        self.assertEqual(hol.holiday(date(2026, 11, 26)), "Thanksgiving Day")

    def test_unknown_state_warns(self):
        hol = D.Holidays({"federal": [], "states": {"BE": {"holidays": []}}}, "XX")
        self.assertTrue(hol.warnings)

    def test_buss_und_bettag_rule(self):
        hol = D.Holidays({"federal": [{"name": "BuB", "rule": "wednesday_before", "month": 11, "day": 23}]})
        self.assertEqual(hol.holiday(date(2026, 11, 18)), "BuB")
        self.assertEqual(hol.holiday(date(2027, 11, 17)), "BuB")


class Rules(unittest.TestCase):
    def test_fiction_month_and_easter_rollover(self):
        out = D.compute("de", "steuerbescheid", {"document_date": "2026-03-02"}, "BE")
        r = one(out, "einspruch")
        self.assertEqual(r["date"], "2026-04-07")  # 06.03 + 1 month = 06.04 Easter Monday -> 07.04
        self.assertTrue(any("Ostermontag" in s for s in r["how"]))

    def test_without_state_falls_back_and_warns(self):
        r = one(D.compute("de", "steuerbescheid", {"document_date": "2026-03-02"}), "einspruch")
        self.assertEqual(r["date"], "2026-04-06")
        self.assertTrue(r["warnings"])

    def test_fiction_on_saturday_month_end_then_weekend(self):
        r = one(D.compute("de", "sozialbescheid", {"document_date": "2026-01-27"}, "BE"), "widerspruch")
        self.assertEqual(r["date"], "2026-03-02")  # deemed Sat 31.01 -> 28.02 (Sat) -> Mon 02.03

    def test_later_actual_receipt_warns_but_keeps_safe_date(self):
        r = one(D.compute("de", "sozialbescheid",
                          {"document_date": "2026-01-27", "receipt": "2026-02-05"}, "BE"), "widerspruch")
        self.assertEqual(r["date"], "2026-03-02")
        self.assertTrue(any("deemed" in w for w in r["warnings"]))

    def test_weeks_over_christmas(self):
        r = one(D.compute("de", "bussgeldbescheid", {"service": "2026-12-11"}, "BE"), "einspruch")
        self.assertEqual(r["date"], "2026-12-28")

    def test_unknown_receipt_range(self):
        out = D.compute("de", "betriebskostenabrechnung",
                        {"receipt_earliest": "2025-03-04", "receipt_latest": "2025-03-10",
                         "period_end": "2024-12-31"}, "BE")
        r = one(out, "einwendungen")
        self.assertEqual(r["date"], "2026-03-04")
        self.assertEqual(r["latest_date"], "2026-03-10")
        self.assertTrue(any("earliest" in w for w in r["warnings"]))

    def test_unknown_receipt_uses_document_date(self):
        r = one(D.compute("de", "bussgeldbescheid", {"document_date": "2026-06-01"}, "BE"), "einspruch")
        self.assertEqual(r["date"], "2026-06-15")

    def test_missing_input_is_reported_not_guessed(self):
        r = one(D.compute("de", "bussgeldbescheid", {}, "BE"), "einspruch")
        self.assertIsNone(r["date"])
        self.assertIn("service", r["missing"])

    def test_bad_range_raises(self):
        r = one(D.compute("de", "bussgeldbescheid",
                          {"receipt_earliest": "2026-06-05", "receipt_latest": "2026-06-01"}), "einspruch")
        self.assertIsNone(r["date"])

    def test_no_rollover_for_landlord_check(self):
        out = D.compute("de", "betriebskostenabrechnung",
                        {"receipt": "2025-03-08", "period_end": "2024-12-31"}, "BE")
        self.assertEqual(one(out, "einwendungen")["date"], "2026-03-09")  # Sun + Frauentag -> Mon
        self.assertEqual(one(out, "abrechnungsfrist_vermieter")["date"], "2025-12-31")

    def test_month_notice_and_before(self):
        out = D.compute("de", "kuendigung_vermieter",
                        {"receipt": "2026-03-04", "tenancy_start": "2019-06-01"}, "BE")
        self.assertEqual(one(out, "mietende")["date"], "2026-08-31")
        self.assertEqual(one(out, "widerspruch_haerte")["date"], "2026-06-30")

    def test_month_notice_easter_karenz(self):
        out = D.compute("de", "kuendigung_vermieter",
                        {"receipt": "2026-03-05", "tenancy_start": "2024-01-15"}, "BE")
        self.assertEqual(one(out, "mietende")["date"], "2026-06-30")
        self.assertEqual(one(out, "widerspruch_haerte")["date"], "2026-04-30")

    def test_month_notice_eight_years(self):
        out = D.compute("de", "kuendigung_vermieter",
                        {"receipt": "2026-01-02", "tenancy_start": "2015-01-01"}, "BE")
        self.assertEqual(one(out, "mietende")["date"], "2026-09-30")
        self.assertEqual(one(out, "widerspruch_haerte")["date"], "2026-07-31")

    def test_month_notice_needs_tenancy_start(self):
        out = D.compute("de", "kuendigung_vermieter", {"receipt": "2026-03-04"}, "BE")
        self.assertIsNone(one(out, "mietende")["date"])
        self.assertIsNone(one(out, "widerspruch_haerte")["date"])

    def test_fixed_date(self):
        r = one(D.compute("de", "inkasso_mahnung", {"stated_date": "2026-12-20"}, "BE"), "zahlungsziel")
        self.assertEqual(r["date"], "2026-12-20")

    def test_days_and_working_days(self):
        hol = D.Holidays({"federal": []})
        dl = {"rule": "days", "amount": 10}
        self.assertEqual(D.apply_rule(dl, date(2026, 1, 1), {}, hol, {})[0], date(2026, 1, 11))
        dl = {"rule": "working_days", "amount": 3}
        self.assertEqual(D.apply_rule(dl, date(2026, 1, 2), {}, hol, {})[0], date(2026, 1, 7))

    def test_no_pack_and_unknown_doctype(self):
        with self.assertRaises(D.InputError):
            D.compute("zz", "x", {})
        with self.assertRaises(D.InputError):
            D.compute("de", "nope", {})

    def test_cli(self):
        self.assertEqual(D.main(["--doctype", "mahnbescheid", "--service", "2026-04-17", "--state", "BE"]), 0)
        self.assertEqual(D.main(["--country", "zz", "--doctype", "x"]), 2)


if __name__ == "__main__":
    unittest.main()

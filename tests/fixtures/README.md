# Fixtures

Synthetic letters only. Every name, address, number and file reference is invented
(test IBAN DE89 3704 0044 0532 0130 00, test card 4111 1111 1111 1111, checksum-valid but
invented tax ID). Never add a real letter here, not even a redacted one.

`golden.json` lists, per fixture, the inputs a reader extracts from the letter and the deadlines
computed by hand from the cited law (see the `hand_check` text). `tests/test_golden.py` checks
that `deadlines.py` produces exactly those dates.

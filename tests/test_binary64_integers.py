"""Opt-in inspector tests. Run offline with python -m unittest discover -s tests."""
import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

import receiver

ROOT = Path(__file__).resolve().parents[1]
EXACT = "binary64_integer_outside_safe_range_exact"
ROUNDED = "binary64_integer_rounded"


class Binary64IntegerTests(unittest.TestCase):
    def findings(self, raw, opt_in=True):
        result = receiver.inspect_json(raw, binary64_integers=opt_in)
        self.assertIn(result["status"], ("clear", "review"))
        self.assertEqual(result["status"], "review" if result["findings"] else "clear")
        return {finding["kind"]: finding["count"] for finding in result["findings"]}

    def test_boundaries_both_signs(self):
        for sign in ("", "-"):
            for token, expected in (
                ("9007199254740991", {}),
                ("9007199254740992", {EXACT: 1}),
                ("9007199254740993", {ROUNDED: 1}),
                ("9007199254740994", {EXACT: 1}),
                ("9007199254740995", {ROUNDED: 1}),
            ):
                with self.subTest(sign=sign, token=token):
                    self.assertEqual(self.findings(sign + token), expected)

    def test_exact_decimal_and_exponent_spellings(self):
        for token in ("9007199254740992.0", "9.007199254740992e15",
                      "-9007199254740992000e-3", "1e20"):
            with self.subTest(token=token):
                self.assertEqual(self.findings(token), {EXACT: 1})
        for token in ("9007199254740993.000", "9.007199254740993e15",
                      "-9007199254740993000e-3", "1E23", "100000000000000000000001"):
            with self.subTest(token=token):
                self.assertEqual(self.findings(token), {ROUNDED: 1})

    def test_legitimate_integers_strings_exact_decimal_parser(self):
        text = '{"id":"9007199254740993","n":9007199254740993,"v":1e23}'
        values = json.loads(text, parse_int=Decimal, parse_float=Decimal)
        self.assertEqual(values["id"], "9007199254740993")
        self.assertEqual(values["n"], Decimal("9007199254740993"))
        self.assertEqual(values["v"], Decimal("1e23"))
        self.assertEqual(self.findings(text), {ROUNDED: 2})
        self.assertEqual(self.findings('["9007199254740993","1e400","NaN"]'), {})
        self.assertEqual(self.findings('9007199254740993', opt_in=False), {})

    def test_out_of_scope_fraction_controls(self):
        self.assertEqual(self.findings(
            '[0,1,-1,0.1,-0.1,9007199254740991.0,9007199254740991.5,'
            '9007199254740992.0000000000000001,1e-9999999999999999999999]'
        ), {})

    def test_duplicate_nested_and_overflow_independent(self):
        raw = '{"r":9007199254740993,"r":[1e400,NaN,-Infinity,9007199254740994]}'
        self.assertEqual(self.findings(raw), {
            "duplicate_names": 1, "nonfinite_literals": 2, "numeric_overflow": 1,
            EXACT: 1, ROUNDED: 1,
        })
        self.assertEqual(self.findings(raw, opt_in=False), {
            "duplicate_names": 1, "nonfinite_literals": 2, "numeric_overflow": 1,
        })

    def test_extreme_exponents_and_long_mantissa(self):
        self.assertEqual(self.findings('[1e99999999999999999999,-1e99999999999999999999,'
                                       '0e99999999999999999999]'), {"numeric_overflow": 2})
        # Decimal construction with a large yet bounded coefficient and exponent.
        raw = '9007199254740993' + ('0' * 100000) + 'e-100000'
        self.assertEqual(self.findings(raw), {ROUNDED: 1})

    def test_limits_and_invalid_input(self):
        for raw, status in (
            (b' ' * 1048577, 'incomplete'),
            (b'[' * 10000 + b'0' + b']' * 10000, 'incomplete'),
            (b'\xff', 'invalid'),
            (b'{"key":}', 'invalid'),
        ):
            with self.subTest(status=status):
                self.assertEqual(receiver.inspect_json(raw, binary64_integers=True)['status'],
                                 status)

    def test_findings_never_emit_payload_names_or_values(self):
        raw = '{"secret_example":9007199254740993,"second_secret":9007199254740994}'
        output = json.dumps(receiver.inspect_json(raw, binary64_integers=True))
        for private in ("secret_example", "second_secret", "9007199254740993",
                        "9007199254740994"):
            self.assertNotIn(private, output)

    def test_cli_legacy_and_opt_in(self):
        executable = [sys.executable, str(ROOT / 'receiver.py'), 'inspect-json']
        raw = b'{"x":9007199254740993}'
        default = subprocess.run(executable, input=raw, capture_output=True, check=True)
        self.assertEqual(default.stdout, b'{"status": "clear", "findings": []}\n')
        self.assertEqual(default.stderr, b'')
        enabled = subprocess.run(executable + ['--binary64-integers'],
                                 input=raw, capture_output=True)
        self.assertEqual(enabled.returncode, 1)
        self.assertEqual(json.loads(enabled.stdout)['findings'][0]['kind'], ROUNDED)
        self.assertEqual(enabled.stderr, b'')

    def test_cli_unknown_and_mixed_args_fail_closed(self):
        executable = [sys.executable, str(ROOT / 'receiver.py'), 'inspect-json']
        for args in (['--binary64-integer'], ['--binary64-integers','--unknown'],
                     ['--unknown','--binary64-integers'], ['--binary64-integers','--binary64-integers']):
            with self.subTest(args=args):
                result = subprocess.run(executable + args, input=b'9007199254740993',
                                        capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout),
                                 {'status': 'incomplete',
                                  'reason': 'unsupported_inspect_json_arguments'})
                self.assertEqual(result.stderr, b'')

    def test_mcp_contract_unchanged(self):
        self.assertEqual(receiver.call("inspect_json", {"raw": "9007199254740993"}),
                         {"status": "clear", "findings": []})
        with self.assertRaises(ValueError):
            receiver.call("inspect_json", {"raw": "9007199254740993", "binary64_integers": True})


if __name__ == '__main__':
    unittest.main()

"""Local tests for the Hermes Lab analysis scripts. Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

import contextlib
import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'skill' / 'scripts'))
sys.path.insert(0, str(ROOT / 'scripts'))

import analyze_auth_log as aal  # noqa: E402
import calc_risk as cr  # noqa: E402

AUTH_LOG = ROOT / 'runs' / 'task1' / 'auth.log'
VULNS = ROOT / 'runs' / 'task3' / 'vulnerabilities.csv'
RISK_CSV = ROOT / 'runs' / 'task3' / 'risk-analysis.csv'


def run_quiet(fn, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = fn(argv)
    return code, out.getvalue(), err.getvalue()


class AuthLogOnLabData(unittest.TestCase):
    """Expected values were counted independently (grep/awk) and match the lab README."""

    @classmethod
    def setUpClass(cls):
        cls.r = aal.analyze(AUTH_LOG.read_text().splitlines())

    def test_totals(self):
        self.assertEqual((self.r['total_lines'], self.r['failed'], self.r['accepted'], self.r['other']),
                         (29, 11, 5, 13))

    def test_failed_by_ip(self):
        self.assertEqual(self.r['failed_by_ip'], [('192.0.2.10', 5), ('192.0.2.20', 4), ('192.0.2.30', 2)])

    def test_brute_force_uses_five_or_more(self):
        self.assertEqual(self.r['brute_force'], ['192.0.2.10'])

    def test_suspicious_successful_logins(self):
        self.assertEqual(len(self.r['suspicious']), 1)
        s = self.r['suspicious'][0]
        self.assertEqual((s['ip'], s['count'], s['accounts']), ('192.0.2.40', 5, ['admin', 'guest', 'root', 'user']))
        self.assertEqual((s['first'], s['last']), ('Nov 25 12:00:20', 'Nov 25 12:00:28'))
        self.assertEqual(s['account_counts']['user'], 2)
        self.assertEqual(len(s['reasons']), 3)

    def test_report_file_is_deterministic_and_complete(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a.md', Path(d) / 'b.md'
            for path in (a, b):
                code, out, _ = run_quiet(aal.main, [str(AUTH_LOG), '--out', str(path)])
                self.assertEqual(code, 0)
                self.assertIn('placeholders=0', out)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            text = a.read_text()
        for heading in ['# SSH Authentication Log Security Report', '## Summary', '## Failed Logins by IP',
                        '## Brute-Force Candidates', '## Suspicious Successful Logins', '## Recommendations']:
            self.assertIn(heading, text)
        self.assertIn('**192.0.2.40**: 5 successful logins to 4 accounts', text)
        self.assertIn('PermitRootLogin no', text)
        self.assertNotIn('{{', text)


class AuthLogEdgeCases(unittest.TestCase):
    def test_variable_field_counts_do_not_break_ip_extraction(self):
        lines = ['Nov 25 12:00:02 sshd[1]: Failed password for invalid user admin from 192.0.2.10 port 22 ssh2',
                 'Nov 25 12:00:03 sshd[2]: Failed password for bob from 192.0.2.10 port 22 ssh2']
        self.assertEqual(aal.analyze(lines)['failed_by_ip'], [('192.0.2.10', 2)])

    def test_four_failures_is_not_brute_force(self):
        lines = [f'Nov 25 12:00:0{i} sshd[{i}]: Failed password for x from 192.0.2.9 port 22' for i in range(4)]
        self.assertEqual(aal.analyze(lines)['brute_force'], [])

    def test_single_root_login_is_flagged(self):
        r = aal.analyze(['Nov 25 12:00:01 sshd[1]: Accepted password for root from 192.0.2.7 port 22'])
        self.assertEqual([s['ip'] for s in r['suspicious']], ['192.0.2.7'])

    def test_one_normal_login_is_not_flagged_and_report_says_none(self):
        r = aal.analyze(['Nov 25 12:00:01 sshd[1]: Accepted password for alice from 192.0.2.7 port 22'])
        self.assertEqual(r['suspicious'], [])
        text = aal.render(r, 'x.log', '0' * 64)
        self.assertIn('## Suspicious Successful Logins', text)
        self.assertIn('None', text.split('## Suspicious Successful Logins')[1])

    def test_missing_log_and_overwriting_log_are_refused(self):
        self.assertEqual(run_quiet(aal.main, ['/nonexistent/auth.log'])[0], 2)
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / 'auth.log'
            log.write_text('x\n')
            self.assertEqual(run_quiet(aal.main, [str(log), '--out', str(log)])[0], 2)
            self.assertEqual(log.read_text(), 'x\n')


class RiskOnLabData(unittest.TestCase):
    def test_matches_lab_results(self):
        r = cr.calculate(VULNS.read_text())
        self.assertEqual(r['total'], 91)
        self.assertEqual(r['average'], 15.17)
        self.assertEqual(r['counts'], [('Critical', 2), ('High', 1), ('Medium', 2), ('Low', 1)])

    def test_csv_is_identical_to_lab_risk_analysis(self):
        r = cr.calculate(VULNS.read_text())
        self.assertEqual(cr.risk_csv(r), RISK_CSV.read_text())

    def test_report_contents(self):
        with tempfile.TemporaryDirectory() as d:
            rep = Path(d) / 'r.md'
            code, out, _ = run_quiet(cr.main, [str(VULNS), '--report', str(rep)])
            self.assertEqual(code, 0)
            text = rep.read_text()
        self.assertIn('total=91 average=15.17 critical=2 high=1 medium=2 low=1', out)
        self.assertIn('- Average risk score: 15.17', text)
        self.assertIn('| Web Server | SQL Injection | 5 | 5 | 25 | Critical | Use parameterized queries. |', text)


class RiskEdgeCases(unittest.TestCase):
    def test_class_boundaries(self):
        expected = {25: 'Critical', 20: 'Critical', 19: 'High', 15: 'High', 14: 'Medium', 8: 'Medium',
                    7: 'Low', 1: 'Low'}
        for score, name in expected.items():
            self.assertEqual(cr.classify(score), name, score)

    def test_invalid_values_are_rejected_not_guessed(self):
        for bad in ['6', '0', 'high', '', '2.5']:
            with self.subTest(bad=bad):
                with self.assertRaises(cr.InputError):
                    cr.calculate(f'Asset,Vulnerability,Impact,Likelihood\nA,B,{bad},3\n')

    def test_missing_column_is_rejected(self):
        with self.assertRaises(cr.InputError):
            cr.calculate('Asset,Vulnerability,Impact\nA,B,3\n')

    def test_cli_error_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / 'v.csv'
            bad.write_text('Asset,Vulnerability,Impact,Likelihood\nA,B,9,9\n')
            code, _, err = run_quiet(cr.main, [str(bad)])
        self.assertEqual(code, 1)
        self.assertIn('must be a whole number from 1 to 5', err)


class CommandLine(unittest.TestCase):
    def test_scripts_run_as_programs(self):
        for script, arg in [(ROOT / 'skill' / 'scripts' / 'analyze_auth_log.py', AUTH_LOG),
                            (ROOT / 'scripts' / 'calc_risk.py', VULNS)]:
            p = subprocess.run([sys.executable, '-I', str(script), str(arg)], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)


if __name__ == '__main__':
    unittest.main()

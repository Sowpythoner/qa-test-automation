"""
run_tests.py
Exécute la suite de tests (tests/test_api.py) et génère un rapport HTML
lisible - utile pour partager les résultats avec une équipe non technique
(chef de projet, product owner...).
"""

import time
import unittest
from datetime import datetime
from pathlib import Path

from tests import test_api

BASE_DIR = Path(__file__).parent
REPORT_FILE = BASE_DIR / "test_report.html"


class TimedResult(unittest.TextTestResult):
    def startTest(self, test):
        self._start_time = time.time()
        super().startTest(test)

    def stopTest(self, test):
        elapsed = time.time() - self._start_time
        self.timings = getattr(self, "timings", {})
        self.timings[test.id()] = elapsed
        super().stopTest(test)


def run():
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(test_api)

    runner = unittest.TextTestRunner(resultclass=TimedResult, verbosity=2)
    result = runner.run(suite)

    return result


def build_html_report(result) -> str:
    total = result.testsRun
    failed = len(result.failures)
    errored = len(result.errors)
    passed = total - failed - errored

    failed_ids = {t.id() for t, _ in result.failures}
    errored_ids = {t.id() for t, _ in result.errors}

    rows = []
    for test_id, duration in sorted(result.timings.items()):
        short_name = test_id.split(".")[-1]
        if test_id in failed_ids:
            status, color = "ÉCHEC", "#e07a5f"
        elif test_id in errored_ids:
            status, color = "ERREUR", "#e07a5f"
        else:
            status, color = "RÉUSSI", "#7ee7b8"
        rows.append(
            f'<tr><td>{short_name}</td><td style="color:{color};font-weight:600">{status}</td>'
            f'<td>{duration*1000:.1f} ms</td></tr>'
        )

    pass_rate = (passed / total * 100) if total else 0

    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><title>Rapport de tests</title>
<style>
  body{{ font-family:Inter,'Segoe UI',sans-serif; background:#0b1210; color:#eaf1ee; padding:40px; }}
  .wrap{{ max-width:760px; margin:0 auto; }}
  h1{{ font-size:1.4rem; margin-bottom:4px; }}
  .sub{{ color:#9fb3ac; margin-bottom:28px; font-size:.85rem; }}
  .kpis{{ display:flex; gap:14px; margin-bottom:28px; }}
  .kpi{{ flex:1; background:#141f1c; border:1px solid #22322d; border-radius:10px; padding:16px; text-align:center; }}
  .kpi .n{{ font-size:1.5rem; font-weight:700; }}
  .kpi .l{{ font-size:.75rem; color:#9fb3ac; margin-top:4px; }}
  table{{ width:100%; border-collapse:collapse; font-size:.88rem; }}
  th,td{{ text-align:left; padding:9px 8px; border-bottom:1px solid #22322d; }}
  th{{ color:#9fb3ac; font-weight:500; }}
</style></head>
<body><div class="wrap">
  <h1>Rapport de tests automatisés — Task API</h1>
  <div class="sub">Généré le {datetime.now():%d/%m/%Y à %H:%M}</div>
  <div class="kpis">
    <div class="kpi"><div class="n">{total}</div><div class="l">Tests exécutés</div></div>
    <div class="kpi"><div class="n" style="color:#7ee7b8">{passed}</div><div class="l">Réussis</div></div>
    <div class="kpi"><div class="n" style="color:#e07a5f">{failed + errored}</div><div class="l">Échoués</div></div>
    <div class="kpi"><div class="n">{pass_rate:.0f}%</div><div class="l">Taux de réussite</div></div>
  </div>
  <table>
    <thead><tr><th>Test</th><th>Résultat</th><th>Durée</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
</div></body></html>"""


def main():
    result = run()
    html = build_html_report(result)
    REPORT_FILE.write_text(html, encoding="utf-8")
    print(f"\nRapport généré -> {REPORT_FILE.name}")


if __name__ == "__main__":
    main()

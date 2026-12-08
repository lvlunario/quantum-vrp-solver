"""One bounded development audit; reserve output before any solver call."""
import copy
import hashlib
import json
import platform
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from classical_baselines import INSTANCE, certificate, digest, gap, run, score, timing_available

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / 'results/2026-12-08-classical-baselines.json'


def reserved_run(path, callback):
    # Exclusive creation is the reservation. A crash may leave an empty file,
    # which is intentionally not retried silently or treated as a completed run.
    with path.open('x') as stream:
        result = callback()
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    return result


def audit():
    checks = []
    def check(name, condition):
        checks.append(dict(name=name, passed=bool(condition)))
        if not condition:
            raise AssertionError(name)
    def rejected(callback):
        try:
            callback()
        except ValueError:
            return True
        return False

    attempts = {}
    attempts['exact'] = run('exact', 'enumeration')
    attempts['greedy'] = run('greedy', 'greedy')
    attempts['limited'] = run('limited', 'enumeration', cap=1)
    attempts['failure'] = run('failure', 'enumeration', fail_at=2)
    attempts['overloaded'] = run('overloaded', 'returned-control', returned=[1, 1, 1])
    attempts['malformed'] = run('malformed', 'returned-control', returned=[True, 0, 0])
    exact, greedy = attempts['exact'], attempts['greedy']
    check('complete coverage and all minimizers', exact['certificate']['minimizers'] == [[1, 1, 0]]
          and exact['certificate']['objective'] == 6 and exact['certificate_work']['rows_verified'] == 8
          and exact['optimality'] == 'EXHAUSTIVE_ORIGINAL_SPACE')
    check('greedy trace and no proof', greedy['incumbent']['decision'] == [1, 1, 0]
          and [r['item'] for r in greedy['trace']['construction']] == [1, 0, 2]
          and [r['accepted'] for r in greedy['trace']['construction']] == [True, True, False]
          and greedy['optimality'] == 'NOT_ESTABLISHED' and gap(greedy, exact['certificate']) == 0)
    limited = attempts['limited']
    check('work limit does not become proof', limited['termination']['status'] == 'WORK_LIMIT'
          and limited['incumbent']['objective'] == 14 and limited['certificate'] is None
          and limited['work']['attempted_candidates'] == 1)
    over = attempts['overloaded']
    check('overload visible but no incumbent', over['candidate']['load'] == 9
          and over['candidate']['physical_feasible'] is False and over['incumbent'] is None)
    bad = attempts['malformed']
    check('malformed output retained and rejected', bad['termination']['status'] == 'ERROR'
          and bad['candidate'] is None and bad['trace']['errors'][0]['raw_decision'] == [True, 0, 0])
    failure = attempts['failure']
    check('failed scoring consumes attempt and retains incumbent', failure['termination']['status'] == 'ERROR'
          and failure['work']['attempted_candidates'] == 2 and failure['work']['scored_candidates'] == 1
          and failure['incumbent']['objective'] == 14 and failure['certificate'] is None)
    missing = copy.deepcopy(greedy)
    missing['timing']['solver_seconds'] = None
    missing['timing']['missing_reason'] = 'Synthetic missing-measurement control'
    check('missing timing stays null and ineligible', not timing_available(missing)
          and missing['timing']['solver_seconds'] is None and timing_available(greedy))
    wrong = copy.deepcopy(exact['certificate'])
    wrong['instance_sha256'] = digest({**INSTANCE, 'capacity': 4})
    check('changed instance rejects truth comparison', rejected(lambda: gap(greedy, wrong)))
    duplicate = copy.deepcopy(exact['trace']['scores'])
    duplicate[-1] = duplicate[0]
    check('duplicate certificate row rejected', rejected(lambda: certificate(duplicate, INSTANCE)))
    altered = copy.deepcopy(exact['trace']['scores'])
    altered[0]['objective'] = 0
    check('contradictory certificate row rejected', rejected(lambda: certificate(altered, INSTANCE)))
    check('float bit rejected', rejected(lambda: score([0.0, 0, 0], INSTANCE)))
    check('boolean bit rejected', rejected(lambda: score([False, 0, 0], INSTANCE)))
    calls = []
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'existing.json'
        path.write_text('retained')
        refused = False
        try:
            reserved_run(path, lambda: calls.append('unexpected solver invocation'))
        except FileExistsError:
            refused = True
        check('collision refused before callback', refused and calls == [] and path.read_text() == 'retained')
    aggregate = {key: sum(r['work'][key] for r in attempts.values()) for key in exact['work']}
    paths = ['src/classical_baselines.py', 'src/verify_classical_baselines.py', 'docs/classical-result-contract-v1.md']
    return dict(status='EXECUTED_BOUNDED_CLASSICAL_DEVELOPMENT_AUDIT',
                executed_at_utc=datetime.now(timezone.utc).isoformat(),
                command='python src/verify_classical_baselines.py', python=platform.python_version(),
                source_snapshot='6d0c67520ea947192b3fdc636b8350e125dbc1ee',
                source_sha256={p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
                attempts=attempts, checks=checks, aggregate_work=aggregate,
                certificate_rows_verified=8,
                synthetic_controls=dict(missing_timing=missing['timing'], wrong_instance_certificate=wrong,
                                        duplicate_rows=duplicate, contradictory_rows=altered,
                                        malformed_bit_inputs=[[0.0, 0, 0], [False, 0, 0]], collision_callback_calls=calls),
                comparison=dict(greedy_original_objective_gap=gap(greedy, exact['certificate']),
                                timing_ranking='NOT_PERMITTED'),
                limitations=['One synthetic development fixture; no holdout or general greedy guarantee',
                             'Controls are development faults, not M01-M12 executions',
                             'No TIME_LIMIT implementation or full external-result schema validator yet',
                             'No crash recovery, hostile-file protection or distributed budget enforcement',
                             'Direct score and certificate rejection controls are separate from adapter work counters'],
                quantum_resources=dict(statevectors=0, search_evaluations=0, shots=0, hardware_jobs=0))


if __name__ == '__main__':
    result = reserved_run(OUTPUT, audit)
    print(json.dumps(dict(status=result['status'], checks_passed=len(result['checks']),
                          aggregate_work=result['aggregate_work'], output=str(OUTPUT)), indent=2))

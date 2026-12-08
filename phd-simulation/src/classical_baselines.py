"""Bounded original-space development adapters; no quantum dependencies."""
import hashlib
import json
import math
import platform
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from time import perf_counter


INSTANCE = dict(id='three-load-development-v1', demands=[2, 3, 4],
                priorities=[3, 5, 6], capacity=5, coordinate_order=[0, 1, 2],
                provenance='Synthetic fixed development fixture; no external data')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def score(bits, instance):
    """Independent original-space scoring; no solver-supplied metrics trusted."""
    if not isinstance(bits, list) or len(bits) != len(instance['demands']):
        raise ValueError('decision length/type')
    if any(type(b) is not int or b not in (0, 1) for b in bits):
        raise ValueError('decision must contain integer bits, excluding bool/float')
    load = sum(b*d for b, d in zip(bits, instance['demands']))
    loss = sum((1-b)*p for b, p in zip(bits, instance['priorities']))
    return dict(decision=bits.copy(), load=load, objective=loss,
                physical_feasible=load <= instance['capacity'])


def index(row):
    return sum(b << j for j, b in enumerate(row['decision']))


def best(rows):
    feasible = [r for r in rows if r['physical_feasible']]
    return min(feasible, key=lambda r: (r['objective'], index(r))) if feasible else None


def certificate(rows, instance):
    """Verify complete coverage and independently recalculate every raw row."""
    n = len(instance['demands'])
    if len(rows) != 2**n or sorted(index(r) for r in rows) != list(range(2**n)):
        raise ValueError('incomplete or duplicate original-space coverage')
    for r in rows:
        bits = r['decision']
        if any(type(b) is not int or b not in (0, 1) for b in bits):
            raise ValueError('certificate bit type')
        load = 0
        loss = 0
        for j in range(n):
            if bits[j]:
                load += instance['demands'][j]
            else:
                loss += instance['priorities'][j]
        if (r['load'], r['objective'], r['physical_feasible']) != (load, loss, load <= instance['capacity']):
            raise ValueError('certificate row contradiction')
    optimum = min(r['objective'] for r in rows if r['physical_feasible'])
    return dict(instance_sha256=digest(instance), objective=optimum,
                minimizers=[r['decision'] for r in rows if r['physical_feasible'] and r['objective'] == optimum],
                rows_verified=len(rows))


def run(attempt_id, algorithm, cap=8, fail_at=None, returned=None):
    """Fixed fixture only. Fault parameters are explicit development controls."""
    if algorithm not in ('enumeration', 'greedy', 'returned-control'):
        raise ValueError('unknown algorithm')
    if type(cap) is not int or not 0 <= cap <= 8:
        raise ValueError('candidate cap must be integer 0..8')
    total_start = perf_counter()
    utc_start = datetime.now(timezone.utc).isoformat()
    instance = json.loads(canonical(INSTANCE))
    trace = dict(scores=[], construction=[], errors=[])
    work = dict(attempted_candidates=0, scored_candidates=0, feasibility_checks=0,
                construction_items=0, validation_candidates=0)
    rows = []
    termination = dict(status='COMPLETED', reason='algorithm exhausted its prescribed work', error=None)
    candidate = None
    solver_start = perf_counter()

    def evaluate(bits):
        work['attempted_candidates'] += 1
        if fail_at == work['attempted_candidates']:
            trace['errors'].append(dict(raw_decision=bits, kind='INJECTED_SCORING_FAILURE'))
            raise RuntimeError('injected scoring failure')
        try:
            row = score(bits, instance)
        except ValueError as exc:
            trace['errors'].append(dict(raw_decision=bits, kind='INVALID_DECISION', reason=str(exc)))
            raise
        work['scored_candidates'] += 1
        work['feasibility_checks'] += 1
        rows.append(row)
        trace['scores'].append(row)
        return row

    try:
        if algorithm == 'enumeration':
            for k in range(8):
                if work['attempted_candidates'] == cap:
                    termination = dict(status='WORK_LIMIT', reason='candidate cap reached before complete coverage', error=None)
                    break
                evaluate([(k >> j) & 1 for j in range(3)])
            candidate = best(rows)
        elif algorithm == 'greedy':
            bits = [0, 0, 0]
            load = 0
            order = sorted(range(3), key=lambda j: (-Fraction(instance['priorities'][j], instance['demands'][j]), j))
            for j in order:
                work['construction_items'] += 1
                work['feasibility_checks'] += 1
                accepted = load + instance['demands'][j] <= instance['capacity']
                trace['construction'].append(dict(item=j, load_before=load, accepted=accepted))
                if accepted:
                    bits[j] = 1
                    load += instance['demands'][j]
            candidate = evaluate(bits)
        else:
            candidate = evaluate(returned)
    except (RuntimeError, ValueError) as exc:
        termination = dict(status='ERROR', reason='scoring failed; no retry', error=str(exc))
        candidate = None
    solver_seconds = perf_counter() - solver_start
    validation_start = perf_counter()
    incumbent = best(rows)
    # Recheck each distinct returned candidate/incumbent once, outside solver work.
    seen = set()
    for row in (candidate, incumbent):
        if row is not None and tuple(row['decision']) not in seen:
            seen.add(tuple(row['decision']))
            work['validation_candidates'] += 1
            if score(row['decision'], instance) != row:
                raise ValueError('post-solver validation contradiction')
    cert = None
    if algorithm == 'enumeration' and termination['status'] == 'COMPLETED':
        cert = certificate(rows, instance)
    validation_seconds = perf_counter() - validation_start
    total_seconds = perf_counter() - total_start
    source_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return dict(schema_version=1, run_id='classical-development-2026-12-08', attempt_id=attempt_id,
                instance={**instance, 'sha256':digest(instance)}, canonical_instance=canonical(instance),
                algorithm=dict(name=algorithm, implementation_sha256=source_sha, deterministic=True, seed=None,
                               configuration=dict(cap=cap if algorithm == 'enumeration' else 1, fail_at=fail_at, returned_control=returned)),
                role='TRUTH_REFERENCE' if algorithm == 'enumeration' else 'DEVELOPMENT_BASELINE',
                execution='EXECUTED', termination=termination, candidate=candidate, incumbent=incumbent,
                optimality='EXHAUSTIVE_ORIGINAL_SPACE' if cert else 'NOT_ESTABLISHED',
                certificate=cert, certificate_reference='#/attempts/'+attempt_id+'/certificate' if cert else None,
                budget=dict(candidate_attempts=cap if algorithm == 'enumeration' else 1,
                            construction_items=3 if algorithm == 'greedy' else 0,
                            enforcement='before enumeration scoring; fixed bounded greedy loop; one control request'),
                work=work, certificate_work=dict(rows_verified=cert['rows_verified'] if cert else 0),
                timing=dict(clock='time.perf_counter', solver_seconds=solver_seconds,
                            validation_seconds=validation_seconds, total_seconds=total_seconds,
                            exclusions=['source hashing and final record assembly', 'serialization and output write']),
                provenance=dict(start_utc=utc_start, end_utc=datetime.now(timezone.utc).isoformat(),
                                command='python src/verify_classical_baselines.py', python=platform.python_version(),
                                dependencies='Python standard library only', source_sha256=source_sha,
                                input_sha256=digest(instance), trace_path='#/attempts/'+attempt_id+'/trace', trace_sha256=digest(trace)),
                trace=trace)


def gap(record, reference):
    if record['instance']['sha256'] != reference['instance_sha256']:
        raise ValueError('reference belongs to another instance')
    if record['incumbent'] is None:
        return None
    value = record['incumbent']['objective'] - reference['objective']
    if value < 0:
        raise ValueError('negative gap contradicts reference')
    return value


def timing_available(record):
    return all(type(record['timing'].get(k)) in (int, float)
               and math.isfinite(record['timing'][k]) and record['timing'][k] >= 0
               for k in ('solver_seconds', 'validation_seconds', 'total_seconds'))

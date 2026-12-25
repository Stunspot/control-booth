#!/usr/bin/env python3
"""Analysis of supplied observations only; Python 3.10+, standard library."""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path


class InputError(ValueError):
    pass


def fail(message):
    raise InputError(message)


def obj(value, path, allowed, required=()):
    if not isinstance(value, dict):
        fail(f"{path}: expected object")
    missing = set(required) - value.keys()
    extra = value.keys() - set(allowed)
    if missing:
        fail(f"{path}: missing fields {', '.join(sorted(missing))}")
    if extra:
        fail(f"{path}: unknown fields {', '.join(sorted(extra))}")
    return value


def text(value, path, required=False):
    if value is None and not required:
        return None
    if not isinstance(value, str):
        fail(f"{path}: expected string" + (" or null" if not required else ""))
    result = value.strip()
    if not result:
        if required:
            fail(f"{path}: expected nonempty string")
        return None
    return result


def number(value, path, positive=False, nullable=False, integer=False):
    if value is None and nullable:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        fail(f"{path}: expected {'integer' if integer else 'number'}")
    if integer and not isinstance(value, int):
        fail(f"{path}: expected integer")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite or value < 0 or (positive and value == 0):
        fail(f"{path}: expected {'positive' if positive else 'nonnegative'} finite number representable as binary64")
    return value


def boolean(value, path):
    if value is not None and type(value) is not bool:
        fail(f"{path}: expected true, false, or null")
    return value


def enum(value, path, choices):
    if not isinstance(value, str) or value not in choices:
        fail(f"{path}: expected one of {', '.join(choices)}")
    return value


def root(value, allowed, required):
    obj(value, "input", allowed, required)
    if type(value['schema_version']) is not int or value['schema_version'] != 1:
        fail("schema_version: expected integer 1")


def labels(baseline, candidate):
    if baseline['label'] == candidate['label']:
        fail("baseline.label and candidate.label must be distinct")


def fraction(value):
    # Exact arithmetic on the supplied number's round-trip decimal representation.
    return Fraction(str(value))


def quantity(value=None, reason=None):
    if value is not None:
        try:
            converted = float(value)
        except (OverflowError, ValueError):
            converted = math.inf
        if not math.isfinite(converted) or (converted == 0 and value != 0):
            return {"value": None, "reason": "Result is outside the finite nonzero binary64 output range."}
        return {"value": converted, "reason": None}
    return {"value": None, "reason": reason}


def stats(values):
    ordered = sorted(values)
    size = len(ordered)
    if not size:
        return dict(count=0, median=None, minimum=None, maximum=None, range=None,
                    unavailable_reasons={key: 'No eligible observations.'
                                         for key in ('median', 'minimum', 'maximum', 'range')})
    middle = size // 2
    median = (dict(value=ordered[middle], reason=None) if size % 2 else quantity(
        (fraction(ordered[middle - 1]) + fraction(ordered[middle])) / 2))
    spread = quantity(fraction(ordered[-1]) - fraction(ordered[0]))
    reasons = {key: result['reason'] for key, result in (('median', median), ('range', spread))
               if result['reason'] is not None}
    return dict(count=size, median=median['value'], minimum=ordered[0], maximum=ordered[-1],
                range=spread['value'], unavailable_reasons=reasons)


def fields_match(left, right):
    fields = {}
    for key in left:
        a, b = left[key], right[key]
        status = 'unknown' if a is None or b is None else ('matched' if a == b else 'mismatch')
        fields[key] = dict(status=status, baseline=a, candidate=b)
    statuses = [field['status'] for field in fields.values()]
    status = 'mismatch' if 'mismatch' in statuses else ('unknown' if 'unknown' in statuses else 'matched')
    return dict(status=status, fields=fields)


CONDITIONS = ('workload', 'environment', 'metric', 'unit', 'boundary')


def compare_side(value, path):
    obj(value, path, ('label', 'conditions'), ('label',))
    conditions = value.get('conditions')
    if conditions is None:
        conditions = {}
    obj(conditions, path + '.conditions', CONDITIONS)
    return dict(label=text(value['label'], path + '.label', True), conditions={
        key: text(conditions.get(key), f'{path}.conditions.{key}') for key in CONDITIONS})


def observation_side(value, path):
    obj(value, path, ('status', 'value'), ('status', 'value'))
    status = enum(value['status'], path + '.status', ('ok', 'error', 'timeout'))
    if status == 'ok':
        result = number(value['value'], path + '.value', positive=True)
    else:
        if value['value'] is not None:
            fail(f'{path}.value: must be null for {status}')
        result = None
    return dict(status=status, value=result)


def compare(data):
    root(data, ('schema_version', 'baseline', 'candidate', 'direction', 'pairing_basis', 'data_use', 'observations'),
         ('schema_version', 'baseline', 'candidate', 'direction', 'observations'))
    baseline = compare_side(data['baseline'], 'baseline')
    candidate = compare_side(data['candidate'], 'candidate')
    labels(baseline, candidate)
    direction = enum(data['direction'], 'direction', ('lower', 'higher'))
    data_use = enum(data.get('data_use', 'unknown'), 'data_use', ('confirmation', 'exploration', 'selection', 'unknown'))
    basis = text(data.get('pairing_basis'), 'pairing_basis')
    match = fields_match(baseline['conditions'], candidate['conditions'])
    if not isinstance(data['observations'], list):
        fail('observations: expected array')
    counts = {side: dict(ok=0, error=0, timeout=0) for side in ('baseline', 'candidate')}
    values = {side: [] for side in counts}
    records, ratios, identifiers = [], [], set()
    for index, item in enumerate(data['observations']):
        path = f'observations[{index}]'
        obj(item, path, ('id', 'baseline', 'candidate'), ('id', 'baseline', 'candidate'))
        identifier = text(item['id'], path + '.id', True)
        if identifier in identifiers:
            fail(f'{path}.id: duplicate paired observation ID {identifier!r}')
        identifiers.add(identifier)
        record = dict(id=identifier)
        reasons = []
        if match['status'] != 'matched':
            reasons.append('Conditions are ' + match['status'] + '.')
        if basis is None:
            reasons.append('Pairing basis is unknown.')
        for side in counts:
            record[side] = observation_side(item[side], path + '.' + side)
            status = record[side]['status']
            counts[side][status] += 1
            if status == 'ok':
                values[side].append(record[side]['value'])
            else:
                reasons.append(f'{side} status is {status}.')
        ratio = None
        if not reasons:
            result = quantity(fraction(record['candidate']['value']) / fraction(record['baseline']['value']))
            ratio = result['value']
            if ratio is None:
                reasons.append(result['reason'])
            else:
                ratios.append(ratio)
        record.update(included_in_ratio=not reasons, candidate_over_baseline=ratio, exclusions=reasons)
        records.append(record)
    limitations = ['Records, conditions, pairing and data use are supplied assertions, not authenticated evidence.',
                   'Successful-value summaries omit failures; the sides can have different surviving observations.',
                   'Descriptive statistics do not establish correctness, causality, significance or an adoption decision.']
    if match['status'] != 'matched':
        limitations.append('Conditions are ' + match['status'] + '; paired ratios are withheld.')
    if basis is None:
        limitations.append('Pairing metadata is absent; paired ratios are withheld.')
    if any(counts[side]['error'] + counts[side]['timeout'] for side in counts):
        limitations.append('Failures/timeouts occurred; successful pairs alone can conceal reliability regressions.')
    if len(ratios) < 5:
        limitations.append('Sparse sample: fewer than five eligible pairs (a display heuristic, not a sufficiency threshold).')
    if data_use != 'confirmation':
        limitations.append(f'Data use is {data_use}; this is not declared fresh finalist confirmation.')
    return dict(schema_version=1, analysis='compare', direction=direction, data_use=data_use,
                comparability=match, pairing=dict(status='asserted' if basis else 'unknown', basis=basis, verified=False),
                baseline=dict(label=baseline['label'], counts=counts['baseline'], successful_values=stats(values['baseline'])),
                candidate=dict(label=candidate['label'], counts=counts['candidate'], successful_values=stats(values['candidate'])),
                ratios=dict(definition='candidate/baseline', interpretation=(
                    'Below 1 favors the candidate on this metric only.' if direction == 'lower' else
                    'Above 1 favors the candidate on this metric only.'), **stats(ratios)),
                observations=records, limitations=limitations)


SCOPE = ('workload', 'accepted_unit', 'period', 'boundary')


def cost_side(value, path):
    obj(value, path, ('label', 'currency', 'scope', 'quality_floor', 'recurring_cost', 'attempted', 'accepted'),
        ('label', 'recurring_cost', 'attempted', 'accepted'))
    scope = value.get('scope')
    if scope is None:
        scope = {}
    obj(scope, path + '.scope', SCOPE)
    quality = value.get('quality_floor')
    if quality is None:
        quality = {}
    obj(quality, path + '.quality_floor', ('definition', 'status'))
    recurring = value['recurring_cost']
    obj(recurring, path + '.recurring_cost', ('total', 'complete', 'includes_failures_and_retries', 'unknown_components'), ('total',))
    total = number(recurring['total'], path + '.recurring_cost.total', nullable=True)
    complete = boolean(recurring.get('complete'), path + '.recurring_cost.complete')
    inclusive = boolean(recurring.get('includes_failures_and_retries'), path + '.recurring_cost.includes_failures_and_retries')
    unknown = recurring.get('unknown_components', [])
    if not isinstance(unknown, list):
        fail(path + '.recurring_cost.unknown_components: expected array')
    unknown = [text(component, path + '.recurring_cost.unknown_components', True) for component in unknown]
    attempted = number(value['attempted'], path + '.attempted', nullable=True, integer=True)
    accepted = number(value['accepted'], path + '.accepted', nullable=True, integer=True)
    if attempted is not None and accepted is not None and accepted > attempted:
        fail(path + '.accepted: cannot exceed attempted')
    reasons = []
    if total is None:
        reasons.append('Recurring total is unknown.')
    if complete is not True:
        reasons.append('Cost completeness is not asserted.')
    if inclusive is not True:
        reasons.append('Inclusion of failures and retries is not asserted.')
    if unknown:
        reasons.append('Unknown cost components: ' + ', '.join(unknown) + '.')
    full = fraction(total) if not reasons else None
    denominator_reasons = reasons.copy()
    if attempted is None:
        denominator_reasons.append('Attempted count is unknown.')
    if accepted is None or accepted == 0:
        denominator_reasons.append('Accepted count is unknown or zero.')
    per_accepted = full / accepted if not denominator_reasons else None
    normalized = dict(label=text(value['label'], path + '.label', True), currency=text(value.get('currency'), path + '.currency'),
                      scope={key: text(scope.get(key), f'{path}.scope.{key}') for key in SCOPE},
                      quality_floor=dict(definition=text(quality.get('definition'), path + '.quality_floor.definition'),
                                         status=enum(quality.get('status', 'unknown'), path + '.quality_floor.status', ('met', 'not_met', 'unknown'))),
                      attempted=attempted, accepted=accepted,
                      recurring_cost=dict(supplied_total=total, complete=complete, includes_failures_and_retries=inclusive, unknown_components=unknown),
                      full_recurring_cost=quantity(full, ' '.join(reasons)),
                      cost_per_accepted=quantity(per_accepted, ' '.join(denominator_reasons)))
    return normalized, per_accepted if normalized['cost_per_accepted']['value'] is not None else None


def cost(data):
    root(data, ('schema_version', 'baseline', 'candidate', 'one_time_cost', 'future_accepted_volume'),
         ('schema_version', 'baseline', 'candidate'))
    baseline, base_per = cost_side(data['baseline'], 'baseline')
    candidate, cand_per = cost_side(data['candidate'], 'candidate')
    labels(baseline, candidate)
    left = dict(currency=baseline['currency'], **baseline['scope'], quality_floor=baseline['quality_floor']['definition'])
    right = dict(currency=candidate['currency'], **candidate['scope'], quality_floor=candidate['quality_floor']['definition'])
    match = fields_match(left, right)
    blockers = []
    if match['status'] != 'matched':
        blockers.append('Scenario conditions are ' + match['status'] + '.')
    for name, side, per in (('baseline', baseline, base_per), ('candidate', candidate, cand_per)):
        if side['quality_floor']['status'] != 'met':
            blockers.append(name + ' quality floor is not asserted met.')
        if per is None:
            blockers.append(name + ' cost per accepted outcome is unavailable.')
    saving = base_per - cand_per if not blockers else None
    upfront = data.get('one_time_cost')
    if upfront is None:
        upfront = {}
    obj(upfront, 'one_time_cost', ('currency', 'optimization', 'integration'))
    currency = text(upfront.get('currency'), 'one_time_cost.currency')
    optimization = number(upfront.get('optimization'), 'one_time_cost.optimization', nullable=True)
    integration = number(upfront.get('integration'), 'one_time_cost.integration', nullable=True)
    upfront_reasons = []
    if currency is None or baseline['currency'] is None or candidate['currency'] is None:
        upfront_reasons.append('One-time or recurring currency is unknown.')
    elif currency != baseline['currency'] or currency != candidate['currency']:
        upfront_reasons.append('One-time and recurring currencies differ.')
    if optimization is None or integration is None:
        upfront_reasons.append('Optimization or integration cost is unknown.')
    upfront_total = fraction(optimization) + fraction(integration) if not upfront_reasons else None
    future = number(data.get('future_accepted_volume'), 'future_accepted_volume', nullable=True, integer=True)
    net_reasons = blockers + upfront_reasons
    if future is None:
        net_reasons.append('Future accepted volume is unknown.')
    net = saving * future - upfront_total if not net_reasons else None
    break_reasons = blockers + upfront_reasons
    if saving is not None and saving <= 0:
        break_reasons.append('No positive recurring saving; there is no positive break-even.')
    break_even = None
    if not break_reasons:
        needed = upfront_total / saving
        break_even = (needed.numerator + needed.denominator - 1) // needed.denominator
    return dict(schema_version=1, analysis='cost', comparability=match,
                comparison_qualified=not blockers, comparison_blockers=blockers, baseline=baseline, candidate=candidate,
                one_time_cost=dict(currency=currency, optimization=optimization, integration=integration,
                                   total=quantity(upfront_total, ' '.join(upfront_reasons))),
                future_accepted_volume=future,
                recurring_saving_per_accepted=quantity(saving, ' '.join(blockers)),
                net_saving_at_future_volume=quantity(net, ' '.join(net_reasons)),
                break_even_accepted_outcomes=dict(value=break_even, reason=' '.join(break_reasons) or None),
                limitations=['Supplied-assumption arithmetic only; no bill reconciliation or current-price lookup.',
                             'Scope, quality, completeness and inclusion of failures/retries are unverified assertions.',
                             'One-period unit costs are assumed constant at the future volume; capacity and nonlinear effects are not modeled.',
                             'No route eligibility or adoption decision is made.'])


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            fail(f'Duplicate JSON key: {key!r}')
        result[key] = value
    return result


def load(path):
    def invalid_constant(value):
        fail('Non-finite JSON constant is not allowed: ' + value)
    def finite_float(raw):
        value = float(raw)
        if not math.isfinite(value) or (value == 0 and Fraction(raw) != 0):
            fail('JSON number is outside the finite nonzero binary64 range: ' + raw)
        return value
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object,
                      parse_constant=invalid_constant, parse_float=finite_float)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if len(argv) != 2 or argv[0] not in ('compare', 'cost'):
            fail('Usage: python analyze.py {compare|cost} INPUT.json')
        result = (compare if argv[0] == 'compare' else cost)(load(argv[1]))
        output = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (InputError, OSError, ValueError, OverflowError, RecursionError) as exc:
        print(json.dumps(dict(error=dict(type='invalid_input', message=str(exc))), ensure_ascii=True))
        return 2
    print(output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
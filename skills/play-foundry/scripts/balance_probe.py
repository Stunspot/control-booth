#!/usr/bin/env python3
"""Probe supplied game-design numbers. Stdlib only; no simulation or fun verdict."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import sys

MAX_INPUT_BYTES = 2_000_000
MAX_ROWS = 1_000
MAX_STEPS = 10_000
MAX_ATTEMPTS = 1_000_000


class ValidationError(ValueError):
    """The input cannot support the requested calculation."""


def fields(value, where, required=(), optional=()):
    if not isinstance(value, dict):
        raise ValidationError(f"{where}: expected an object")
    missing = set(required) - value.keys()
    unknown = value.keys() - set(required) - set(optional)
    if missing:
        raise ValidationError(f"{where}: missing {', '.join(sorted(missing))}")
    if unknown:
        raise ValidationError(f"{where}: unknown fields {', '.join(sorted(unknown))}")
    return value


def number(value, where, minimum=None, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{where}: expected a finite number, not a string or boolean")
    try:
        result = float(value)
    except (OverflowError, ValueError):
        raise ValidationError(f"{where}: number is outside finite arithmetic range") from None
    if not math.isfinite(result):
        raise ValidationError(f"{where}: expected a finite number")
    if minimum is not None and (result < minimum or (positive and result == minimum)):
        relation = 'greater than' if positive else 'at least'
        raise ValidationError(f"{where}: must be {relation} {minimum}")
    return result


def integer(value, where, maximum=None):
    if type(value) is not int or value < 1 or (maximum is not None and value > maximum):
        bound = f"1..{maximum}" if maximum is not None else 'at least 1'
        raise ValidationError(f"{where}: expected an integer {bound}")
    return value


def rows(value, where, maximum=MAX_ROWS):
    if not isinstance(value, list) or len(value) > maximum:
        raise ValidationError(f"{where}: expected an array of at most {maximum} rows")
    return value


def label(value, where):
    if not isinstance(value, str) or not value.strip() or len(value) > 200:
        raise ValidationError(f"{where}: expected a nonblank string of at most 200 characters")
    return value


def finite(value, where):
    """Reject arithmetic overflow rather than serialize Infinity or silently clamp it."""
    try:
        if math.isfinite(value):
            return value
    except OverflowError:
        pass
    raise ValidationError(f"{where}: supplied values exceed finite arithmetic range")


def weapons_report(value):
    output = []
    for i, item in enumerate(rows(value, 'weapons'), 1):
        where = f'weapons[{i - 1}]'
        fields(item, where, ('damage', 'interval_seconds', 'hit_probability', 'target_hp'), ('name',))
        damage = number(item['damage'], f'{where}.damage', 0)
        interval = number(item['interval_seconds'], f'{where}.interval_seconds', 0, True)
        probability = number(item['hit_probability'], f'{where}.hit_probability', 0)
        if probability > 1:
            raise ValidationError(f'{where}.hit_probability: must be at most 1')
        hp = number(item['target_hp'], f'{where}.target_hp', 0, True)
        expected_damage = finite(damage * probability, where)
        dps = finite(expected_damage / interval, where)
        # Decimal input such as 0.28 / 0.04 must require 7 hits, not 8 from float drift.
        hits = math.ceil(Fraction(str(item['target_hp'])) / Fraction(str(item['damage']))) if damage else None
        if hits is not None:
            finite(hits, where)
        perfect_ttk = finite((hits - 1) * interval, where) if hits is not None else None
        can_kill = damage > 0 and probability > 0
        expected_shots = finite(hits / probability, where) if can_kill else None
        expected_ttk = finite((expected_shots - 1) * interval, where) if can_kill else None
        approximate_ttk = finite(hp / dps, where) if dps > 0 else None
        result = {
            'row': i,
            'input': dict(item),
            'hits_required': hits,
            'expected_damage_per_shot': expected_damage,
            'steady_state_expected_damage_per_second': dps,
            'perfect_hit_kill_time_seconds': perfect_ttk,
            'expected_shots_until_kill': expected_shots,
            'expected_kill_time_seconds': expected_ttk,
            'hp_over_expected_dps_seconds_approximation': approximate_ttk,
            'kill_possible': can_kill,
            'null_reason': None if can_kill else ('zero damage' if not damage else 'zero hit probability'),
        }
        if 'name' in item:
            label(item['name'], f'{where}.name')
        output.append(result)
    return {
        'assumptions': [
            'Damage and target HP use the same units; every successful shot deals fixed damage.',
            'The first shot occurs at time zero; subsequent shots occur at interval_seconds.',
            'Hits are independent Bernoulli trials with the supplied probability; no reloads, travel time, regeneration, armor, or downtime.',
            'Perfect-hit TTK assumes every shot hits. Expected kill time uses (ceil(HP/damage)/p - 1) * interval; it is a mean, not a guaranteed kill time.',
            'HP / expected DPS is only a sustained-rate approximation; it ignores shot granularity and the immediate first shot.',
        ],
        'rows': output,
    }


def progression_report(value):
    output, seen = [], set()
    total_xp = total_minutes = 0.0
    for i, item in enumerate(rows(value, 'progression')):
        where = f'progression[{i}]'
        fields(item, where, ('level', 'xp_required', 'xp_per_minute'))
        level = integer(item['level'], f'{where}.level')
        if level in seen:
            raise ValidationError(f'{where}.level: duplicate level {level}')
        seen.add(level)
        xp = number(item['xp_required'], f'{where}.xp_required', 0)
        rate = number(item['xp_per_minute'], f'{where}.xp_per_minute', 0, True)
        minutes = finite(xp / rate, where)
        total_xp = finite(total_xp + xp, where)
        total_minutes = finite(total_minutes + minutes, where)
        output.append({**item, 'minutes_required': minutes, 'cumulative_minutes': total_minutes})
    return {
        'assumptions': [
            'Rows retain supplied order; xp_required is incremental XP for that row, not a cumulative threshold.',
            'Each row uses its explicitly supplied constant XP/minute rate; there are no inferred levels, bonuses, or downtime.',
        ],
        'rows': output, 'total_xp_required': total_xp, 'total_minutes': total_minutes,
    }


def loot_report(value):
    output = []
    for i, item in enumerate(rows(value, 'loot'), 1):
        where = f'loot[{i - 1}]'
        fields(item, where, ('probability_per_attempt', 'attempts'), ('name', 'hard_pity_attempt'))
        p = number(item['probability_per_attempt'], f'{where}.probability_per_attempt', 0)
        if p > 1:
            raise ValidationError(f'{where}.probability_per_attempt: must be at most 1')
        attempts = integer(item['attempts'], f'{where}.attempts', MAX_ATTEMPTS)
        pity = integer(item['hard_pity_attempt'], f'{where}.hard_pity_attempt', MAX_ATTEMPTS) if 'hard_pity_attempt' in item else None
        limit = min(attempts, pity) if pity is not None else attempts
        log_failure = math.log1p(-p) if 0 < p < 1 else None
        if p == 0:
            natural_success, expected = 0.0, float(limit)
        elif p == 1:
            natural_success, expected = 1.0, 1.0
        else:
            natural_success = -math.expm1(limit * log_failure)
            expected = natural_success / p
        guaranteed = pity is not None and pity <= attempts
        success = 1.0 if guaranteed else natural_success

        def quantile(chance):
            if p == 1:
                return 1
            if p == 0:
                return pity if guaranteed else None
            raw = math.log1p(-chance) / log_failure
            if pity is not None and raw >= pity:
                return pity if guaranteed else None
            return max(1, math.ceil(raw)) if raw <= attempts else None

        if 'name' in item:
            label(item['name'], f'{where}.name')
        output.append({
            'row': i, 'input': dict(item),
            'maximum_attempts_used': limit,
            'success_probability_within_window': success,
            'expected_attempts_until_success_or_window_end': finite(expected, where),
            'p50_success_attempt': quantile(0.5),
            'p90_success_attempt': quantile(0.9),
        })
    return {
        'assumptions': [
            'A fresh pity counter starts at zero; each attempt has the supplied independent, constant drop probability until success.',
            'Stop at the first success or the supplied attempts limit. Hard pity, if supplied, guarantees success on that numbered attempt inclusively.',
            'Expected attempts is the truncated geometric mean E[min(T, limit)], including unsuccessful budget exhaustion; it is not the mean conditional on winning.',
            'p50/p90 are the first attempts by which cumulative success reaches 50%/90%; null means that threshold lies beyond this window or is unreachable.',
        ],
        'rows': output,
    }


def economy_report(value):
    fields(value, 'economy', ('starting_balance', 'steps'), ('currency',))
    currency = label(value['currency'], 'economy.currency') if 'currency' in value else 'input currency units'
    balance = number(value['starting_balance'], 'economy.starting_balance')
    minimum = balance
    first_negative = 0 if balance < 0 else None
    total_earned = total_spent = 0.0
    output = []
    for i, item in enumerate(rows(value['steps'], 'economy.steps', MAX_STEPS), 1):
        where = f'economy.steps[{i - 1}]'
        fields(item, where, ('earned', 'spent'), ('label',))
        earned = number(item['earned'], f'{where}.earned', 0)
        spent = number(item['spent'], f'{where}.spent', 0)
        if 'label' in item:
            label(item['label'], f'{where}.label')
        balance = finite(finite(balance + earned, where) - spent, where)
        total_earned, total_spent = finite(total_earned + earned, where), finite(total_spent + spent, where)
        minimum = min(minimum, balance)
        if balance < 0 and first_negative is None:
            first_negative = i
        output.append({'step': i, **item, 'net_change': earned - spent, 'ending_balance': balance})
    return {
        'assumptions': [
            'Steps retain supplied order; within each step, earned funds arrive before spent funds leave.',
            'Balances may become negative; no interest, rounding policy, prices, or additional transactions are inferred.',
            'first_negative_balance_step is one-based; 0 means the starting balance was already negative; null means no observed deficit.',
        ],
        'units': currency, 'starting_balance': value['starting_balance'], 'steps': output,
        'total_earned': total_earned, 'total_spent': total_spent,
        'ending_balance': balance, 'minimum_balance': minimum, 'first_negative_balance_step': first_negative,
    }


def analyze(payload):
    handlers = {'weapons': weapons_report, 'progression': progression_report, 'loot': loot_report, 'economy': economy_report}
    fields(payload, 'input', optional=handlers)
    if not payload:
        raise ValidationError('input: supply at least one of weapons, progression, loot, economy')
    return {
        'tool': 'Play Foundry balance probe', 'report_version': 1,
        'scope': 'Deterministic calculations from supplied inputs. These are design estimates, not playtest observations or a verdict on fun, balance, or platform compatibility.',
        **{section: handlers[section](value) for section, value in payload.items()},
    }


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError(f'JSON: duplicate key {key!r}')
        result[key] = value
    return result


def invalid_constant(value):
    raise ValidationError(f'JSON: non-finite constant {value} is not allowed')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON containing explicit design inputs')
    parser.add_argument('--output', '-o', type=Path, help='Write JSON here instead of stdout; must differ from input')
    args = parser.parse_args(argv)
    try:
        if args.output and args.input.resolve() == args.output.resolve():
            raise ValidationError('output must differ from input')
        with args.input.open('rb') as source:
            raw = source.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValidationError(f'input exceeds {MAX_INPUT_BYTES} bytes')
        payload = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique_object, parse_constant=invalid_constant)
        report = json.dumps(analyze(payload), ensure_ascii=not bool(args.output), indent=2, allow_nan=False) + '\n'
        if args.output:
            args.output.write_text(report, encoding='utf-8')
        else:
            sys.stdout.write(report)
        return 0
    except (OSError, UnicodeError, ValueError, OverflowError, RecursionError) as exc:
        print(f'balance_probe: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())

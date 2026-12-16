"""Adaptive difficulty system - confidence tracking and number generation."""
import random


# Tiers for addition/subtraction
TIER_DEFS = {
    1: {'addend': (1, 5),   'target': (2, 9),    'label': 'Easy'},
    2: {'addend': (1, 9),   'target': (5, 15),   'label': 'Single Digit'},
    3: {'addend': (2, 12),  'target': (10, 20),  'label': 'Bridging 10'},
    4: {'addend': (5, 25),  'target': (15, 40),  'label': 'Two Digit'},
    5: {'addend': (10, 50), 'target': (30, 80),  'label': 'Big Numbers'},
}

# Tiers for multiplication — factor ranges and product ranges
TIER_DEFS_MULT = {
    1: {'factor': (2, 5),   'target': (4, 25),   'label': 'Easy Tables'},
    2: {'factor': (2, 9),   'target': (6, 45),   'label': 'Single Digit'},
    3: {'factor': (3, 12),  'target': (12, 72),  'label': 'Harder Tables'},
    4: {'factor': (4, 12),  'target': (20, 100), 'label': 'Full Tables'},
    5: {'factor': (5, 15),  'target': (30, 144), 'label': 'Big Products'},
}

# Tiers for division — divisor and quotient ranges
TIER_DEFS_DIV = {
    1: {'divisor': (2, 5),  'quotient': (1, 5),  'label': 'Easy Sharing'},
    2: {'divisor': (2, 9),  'quotient': (2, 9),  'label': 'Single Digit'},
    3: {'divisor': (2, 12), 'quotient': (3, 12), 'label': 'Harder Division'},
    4: {'divisor': (3, 12), 'quotient': (5, 15), 'label': 'Full Division'},
    5: {'divisor': (4, 15), 'quotient': (6, 20), 'label': 'Big Quotients'},
}

# How many correct answers needed to advance (increases per tier)
ADVANCE_THRESHOLD = {1: 3, 2: 4, 3: 5, 4: 6, 5: 999}


def _get_tier_defs(operation):
    """Return the appropriate tier definitions for an operation."""
    if operation == '*':
        return TIER_DEFS_MULT
    elif operation == '/':
        return TIER_DEFS_DIV
    return TIER_DEFS


class AdaptiveDifficulty:
    """Tracks player confidence per tier and adapts difficulty."""

    def __init__(self):
        self.current_tier = 1
        self.max_tier = 5
        self.confidence = {}
        for tier in range(1, self.max_tier + 1):
            self.confidence[tier] = {
                'correct_streak': 0,
                'incorrect_streak': 0,
                'total_correct': 0,
                'total_incorrect': 0,
                'recent_answers': [],
            }

    def record_correct(self, answer_key=None, assisted=False):
        """Record a correct answer. One made from a worked example earns no streak."""
        tier = self.current_tier
        conf = self.confidence[tier]
        if assisted:
            conf['incorrect_streak'] = 0
            conf['total_correct'] += 1
            return
        conf['correct_streak'] += 1
        conf['incorrect_streak'] = 0
        conf['total_correct'] += 1
        if answer_key:
            conf['recent_answers'].append(answer_key)
            conf['recent_answers'] = conf['recent_answers'][-10:]

        # Advance tier if enough correct with variety
        threshold = ADVANCE_THRESHOLD.get(tier, 5)
        if conf['correct_streak'] >= threshold and self._has_variety(tier):
            if self.current_tier < self.max_tier:
                self.current_tier += 1
                conf['correct_streak'] = 0

    def record_incorrect(self):
        """Record an incorrect answer at the current tier."""
        tier = self.current_tier
        conf = self.confidence[tier]
        conf['incorrect_streak'] += 1
        conf['correct_streak'] = max(0, conf['correct_streak'] - 1)
        conf['total_incorrect'] += 1

        # Drop tier after 3 incorrect in a row
        if conf['incorrect_streak'] >= 3:
            if self.current_tier > 1:
                self.current_tier -= 1
                conf['incorrect_streak'] = 0

    def _has_variety(self, tier):
        """Check if recent answers show variety."""
        answers = self.confidence[tier]['recent_answers']
        if len(answers) < 3:
            return True
        last_3 = answers[-3:]
        return len(set(last_3)) >= 2

    def generate_target(self, operation='+'):
        """Generate a single target value appropriate for current tier."""
        if operation == '*':
            tier_def = TIER_DEFS_MULT[self.current_tier]
            f_lo, f_hi = tier_def['factor']
            lo, hi = tier_def['target']
            return random.choice([a * b for a in range(f_lo, f_hi + 1)
                                  for b in range(f_lo, f_hi + 1)
                                  if lo <= a * b <= hi])
        elif operation == '/':
            tier_def = TIER_DEFS_DIV.get(self.current_tier, TIER_DEFS_DIV[1])
            d_lo, d_hi = tier_def['divisor']
            q_lo, q_hi = tier_def['quotient']
            quotient = random.randint(q_lo, q_hi)
            # Return the quotient as the target (what the player needs to produce)
            return quotient
        else:
            tier_def = TIER_DEFS.get(self.current_tier, TIER_DEFS[1])
            lo, hi = tier_def['target']
            return random.randint(lo, hi)

    def generate_pair_for_target(self, target, operation='+', tier=None):
        """Return an ordered (a, b) that really makes target."""
        tier_def = _get_tier_defs(operation)[tier or self.current_tier]
        if operation == '/':
            divisor = random.randint(*tier_def['divisor'])
            return target * divisor, divisor
        lo, hi = tier_def['factor' if operation == '*' else 'addend']
        if operation == '-':
            b = random.randint(lo, hi)
            return target + b, b

        def partner(a):
            if operation == '+':
                return target - a
            return target // a if target % a == 0 else 0

        # An older save may hold a target outside today's range for its tier.
        pairs = ([(a, partner(a)) for a in range(lo, hi + 1) if lo <= partner(a) <= hi]
                 or [(a, partner(a)) for a in range(1, target + 1) if partner(a) > 0])
        return random.choice(pairs)

    def generate_distractor(self, operation='+'):
        """A plausible stone value that is not promised to be useful."""
        tier_def = _get_tier_defs(operation)[self.current_tier]
        key = {'*': 'factor', '/': 'divisor'}.get(operation, 'addend')
        return random.randint(*tier_def[key])

    def generate_blueprint_targets(self, num_slots, operation='+'):
        """Generate target values for blueprint slots at current tier.
        Ensures variety — no more than 2 slots share the same target."""
        targets = []
        max_retries = 20
        for _ in range(num_slots):
            for attempt in range(max_retries):
                t = self.generate_target(operation)
                # Allow at most 2 of the same target
                if targets.count(t) < 2 or attempt == max_retries - 1:
                    targets.append(t)
                    break
        return targets

    def serialize(self):
        return {
            'current_tier': self.current_tier,
            'confidence': {
                str(k): {
                    'correct_streak': v['correct_streak'],
                    'incorrect_streak': v['incorrect_streak'],
                    'total_correct': v['total_correct'],
                    'total_incorrect': v['total_incorrect'],
                    'recent_answers': v['recent_answers'],
                }
                for k, v in self.confidence.items()
            },
        }

    def deserialize(self, data):
        self.current_tier = min(self.max_tier, max(1, int(data.get('current_tier', 1))))
        for k, v in data.get('confidence', {}).items():
            if int(k) in self.confidence:
                self.confidence[int(k)].update(v)

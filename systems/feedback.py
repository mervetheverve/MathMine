"""Feedback system - praise, and coaching that never takes anything away."""
from systems.crafting import SYMBOLS, compute


class FeedbackData:
    """A short celebration popup."""

    def __init__(self, message, detail=''):
        self.message = message
        self.detail = detail


def explain_invalid(values, operation):
    """Say why these stones cannot be combined in this order."""
    total = values[0]
    for value in values[1:]:
        result = compute(total, value, operation)
        if result is None:
            if operation == '-':
                return (f"You can't take {value} away from {total}. "
                        'Pick the bigger number first.')
            if value == 0:
                return "You can't share into 0 groups. Pick another stone."
            return (f'{total} shared into {value} groups leaves {total % value} '
                    'over. Find stones that share evenly.')
        total = result
    return ''


def guide(pair, bag, operation, target):
    """Worked example made from stones the player really has or can reach."""
    equation = f'{pair[0].value} {SYMBOLS[operation]} {pair[1].value}'
    held = {item.uid for item in bag}
    missing = [str(s.value) for s in pair if s.uid not in held]
    if missing:
        return f'Collect {" and ".join(missing)}, then try {equation} to make {target}.'
    return f'Try {equation} to make {target}.'


def coach(result, blueprint, pair, bag, operation):
    """Advice for a wrong total. Help grows with each different miss."""
    slot = blueprint.next_slot()
    later = next((s for s in blueprint.slots
                  if s is not slot and not s.filled and s.target == result), None)
    if later:
        text = f'{result} fits the {later.label} later. The {slot.label} needs {slot.target}.'
    else:
        gap = abs(result - slot.target)
        text = (f'That makes {result}. It is {gap} too '
                f'{"many" if result > slot.target else "few"}.')
    if blueprint.misses == 2:
        text += ' Keep one stone and swap the other.'
    elif blueprint.misses > 2 and pair:
        text += ' ' + guide(pair, bag, operation, slot.target)
    return text

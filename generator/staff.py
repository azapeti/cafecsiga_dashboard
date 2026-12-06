"""11 fős (kitalált) személyzet, 3 műszak, determinisztikus beosztás."""
import random
from . import config

SHIFTS = {"reggeli": (9, 15), "napkozbeni": (12, 18), "esti": (17, 24)}
# (id, név, szerep, kedvelt műszak, sebesség, upsell)
STAFF = [
    (1, "Kovács Anna", "üzletvezető-helyettes", "napkozbeni", 1.10, 1.15), (2, "Szabó Bence", "pultos", "reggeli", 1.00, 0.90),
    (3, "Tóth Csilla", "pincér", "reggeli", 0.92, 1.05), (4, "Nagy Dávid", "pultos", "esti", 1.12, 1.20),
    (5, "Horváth Eszter", "pincér", "napkozbeni", 1.05, 1.00), (6, "Varga Gergő", "pincér", "esti", 0.88, 0.85),
    (7, "Molnár Hanna", "pultos", "napkozbeni", 1.18, 1.10), (8, "Farkas Ivett", "pincér", "esti", 1.00, 1.25),
    (9, "Papp Kristóf", "pincér", "reggeli", 0.85, 0.95), (10, "Balogh Lilla", "pincér", "napkozbeni", 0.95, 1.08),
    (11, "Simon Márk", "pultos", "esti", 1.05, 0.92)]
BY_ID = {s[0]: s for s in STAFF}
NEED = {0: (2, 2, 3), 1: (2, 2, 3), 2: (2, 2, 3), 3: (2, 2, 3), 4: (2, 2, 4), 5: (2, 3, 4), 6: (2, 2, 3)}  # hétfő=0


def assign(d):
    """-> {shift: [staff_id,...]} egy napra (determinisztikus, a dátumból)."""
    rng = random.Random(f"{config.SEED}:shift:{d}")
    off = {s[0] for s in STAFF if (s[0] * 3 + d.toordinal()) % 7 in (s[0] % 7, (s[0] + 3) % 7) and rng.random() < 0.75}
    used, out = set(), {}
    for sh, need in zip(SHIFTS, NEED[d.weekday()]):
        pref = [s[0] for s in STAFF if s[3] == sh and s[0] not in off and s[0] not in used]
        rng.shuffle(pref)
        pick = pref[:need]
        if len(pick) < need:
            rest = [s[0] for s in STAFF if s[0] not in off and s[0] not in used and s[0] not in pick]
            rng.shuffle(rest); pick += rest[:need - len(pick)]
        if len(pick) < need:  # végső tartalék: szabadnaposból
            rest = [s[0] for s in STAFF if s[0] not in used and s[0] not in pick]
            pick += rest[:need - len(pick)]
        used.update(pick); out[sh] = pick
    return out


def on_shift(assignment, hour):
    """Az adott órában dolgozók (több műszak átfedhet)."""
    ids = []
    for sh, (a, b) in SHIFTS.items():
        if a <= hour < b: ids += assignment[sh]
    return ids or [x for v in assignment.values() for x in v]

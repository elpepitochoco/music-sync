from collections import Counter
from dataclasses import asdict, dataclass, field, is_dataclass, replace
import json
import re

from .config import interval_seconds as configured_interval


@dataclass(frozen=True)
class Entry:
    video_id: str
    title: str | None = None
    available: bool = True


@dataclass(frozen=True)
class Reading:
    cycle_id: str
    playlist_id: str
    at: int
    status: str
    total: int | None
    entries: tuple[Entry, ...]


@dataclass(frozen=True)
class Inventory:
    sources: set[str] = field(default_factory=set)
    copies: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Approval:
    playlist_id: str
    losses: set[str] | frozenset[str]
    cycle_id: str

    def __post_init__(self):
        # Un accord doit rester lié aux pertes affichées, même si la source change.
        if isinstance(self.losses, set):
            object.__setattr__(self, "losses", frozenset(self.losses))


@dataclass(frozen=True)
class Tracking:
    playlist_id: str | None = None
    reference: set[str] = field(default_factory=set)
    counts: dict[str, int] = field(default_factory=dict)
    absences: dict[str, tuple[int, bool]] = field(default_factory=dict)
    block: str | None = None
    challenge: Approval | None = None
    proposed: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class Report:
    reason: str
    decisions: dict[str, str] = field(default_factory=dict)
    losses: tuple[str, ...] = ()


def valid_key(value):
    return isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9-]+", value)


def evaluate(tracking, reading, inventory, interval_seconds=1800, approval=None):
    if (type(interval_seconds) is not int or interval_seconds <= 0
            or type(reading.at) is not int or reading.at < 0
            or not valid_key(reading.cycle_id)
            or not isinstance(inventory.sources, (set, frozenset))
            or not isinstance(inventory.copies, dict)
            or not isinstance(reading.entries, (list, tuple))
            or not all(isinstance(entry, Entry) for entry in reading.entries)
            or not all(valid_key(key) for key in (*inventory.sources, *inventory.copies))
            or any(v not in ("managed", "protected") for v in inventory.copies.values())):
        raise ValueError("invalid_input")

    if approval is not None and (
            not isinstance(approval, Approval)
            or not valid_key(approval.playlist_id) or not valid_key(approval.cycle_id)
            or not isinstance(approval.losses, frozenset) or not approval.losses
            or not all(valid_key(key) for key in approval.losses)):
        raise ValueError("invalid_approval")

    # Une lecture sans playlist identifiable interrompt aussi les absences en cours.
    if (not valid_key(reading.playlist_id) or reading.status != "complete"
            or type(reading.total) is not int
            or reading.total != len(reading.entries)
            or any(not valid_key(e.video_id) or type(e.available) is not bool
                   or (e.title is not None and not isinstance(e.title, str)) for e in reading.entries)):
        reason = reading.status if reading.status in ("partial", "unavailable") else "inconsistent"
        return Report(reason), replace(tracking, absences={}, challenge=None)

    if tracking.playlist_id and reading.playlist_id != tracking.playlist_id:
        return Report("playlist_changed"), replace(
            tracking, absences={}, block="playlist_changed", challenge=None)

    counts = dict(Counter(entry.video_id for entry in reading.entries))
    present = set(counts)
    lost = tracking.reference - present
    absences = {}
    for key in lost:
        start, confirmed = tracking.absences.get(key, (reading.at, False))
        absences[key] = (start, confirmed or reading.at - start >= interval_seconds)

    size = len(tracking.reference)
    losses = len(lost)
    block = None
    if not present:
        block = "empty"
    elif (losses >= 5 and 5 * losses >= size) or 2 * losses > size:
        block = "mass"

    # Le cycle de suspension change même si la liste des pertes reste identique.
    challenge = None
    reason = "ok"
    if block and lost:
        if (approval is not None and approval == tracking.challenge
                and approval.losses == lost and all(done for _, done in absences.values())):
            block = None
            reason = "approved"
        else:
            challenge = Approval(reading.playlist_id, lost, reading.cycle_id)
    proposed = tracking.proposed - present
    decisions = {}
    for key in sorted(tracking.reference | present):
        copy = inventory.copies.get(key)
        if copy == "protected":
            action = "keep"
        elif key in present:
            if copy:
                action = "keep"
            else:
                action = "add" if key in inventory.sources else "wait_source"
        elif not copy:
            action = "keep"
        elif block:
            action = "blocked"
        elif not absences[key][1]:
            action = "wait_absence"
        else:
            action = "propose_removal"
            proposed.add(key)
        decisions[key] = action

    if not block:
        absences = {k: v for k, v in absences.items() if not v[1]}
    reference = tracking.reference.copy() if block else present | set(absences)
    state = Tracking(tracking.playlist_id or (reading.playlist_id if present else None),
                     reference, counts, absences, block, challenge, proposed)
    return Report(block or reason, decisions, tuple(sorted(lost))), state


def canonical(*values):
    return json.dumps([asdict(v) if is_dataclass(v) else v for v in values],
                      sort_keys=True, default=sorted, allow_nan=False)


class Session:
    def __init__(self):
        self.tracking = Tracking()
        self.history = {}
        self.last_at = -1

    def step(self, reading, inventory, interval_seconds=None, approval=None):
        if interval_seconds is None:
            interval_seconds = int(configured_interval({}))
        inputs = canonical(reading, inventory, interval_seconds, approval)
        previous = self.history.get(reading.cycle_id)
        if previous is not None:
            return Report("already_seen" if previous == inputs else "conflict")
        if reading.at < self.last_at:
            return Report("conflict")
        report, self.tracking = evaluate(self.tracking, reading, inventory, interval_seconds, approval)
        self.history[reading.cycle_id] = inputs
        self.last_at = reading.at
        return report

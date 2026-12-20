# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Facility tickets and SLA clocks.

When an alarm raises, a ticket opens and two clocks start: one to respond
(someone is on it) and one to resolve (redundancy is back). The targets
below are example values for the simulation, not any company's real SLAs.
"""

# Rubaiya's note: I learned that the clock starts when the ticket opens, not when I find my
# coffee.

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from dcops.alarms import AlarmEvent

AT_RISK_FRACTION = 0.25  # less than a quarter of the time left means "at risk"


@dataclass(frozen=True)
class Priority:
    """One ticket priority and its respond and resolve times."""

    name: str
    meaning: str
    respond: timedelta
    resolve: timedelta


PRIORITIES: dict[str, Priority] = {
    "P1": Priority(
        "P1",
        "Customer load at risk or redundancy lost on power",
        timedelta(minutes=5),
        timedelta(hours=4),
    ),
    "P2": Priority(
        "P2",
        "Redundancy lost on cooling, or a critical system degraded",
        timedelta(minutes=15),
        timedelta(hours=8),
    ),
    "P3": Priority(
        "P3",
        "Something is not right, but the design still covers it",
        timedelta(hours=1),
        timedelta(hours=72),
    ),
}
SEVERITY_TO_PRIORITY = {"CRITICAL": "P1", "MAJOR": "P2", "MINOR": "P3", "INFO": "P3"}


@dataclass
class Ticket:
    """One ticket in the queue, with its SLA clocks."""

    ticket_id: str
    alarm: str
    priority: Priority
    opened: datetime
    responded: datetime | None = None
    resolved: datetime | None = None

    @property
    def respond_by(self) -> datetime:
        """The latest time someone must respond."""
        return self.opened + self.priority.respond

    @property
    def resolve_by(self) -> datetime:
        """The latest time the problem must be fixed."""
        return self.opened + self.priority.resolve

    def state(self, now: datetime) -> str:
        """on-track, at-risk, breached or met, judged on the resolve clock."""
        if self.resolved is not None:
            return "met" if self.resolved <= self.resolve_by else "breached"
        if now > self.resolve_by:
            return "breached"
        left = (self.resolve_by - now) / self.priority.resolve
        return "at-risk" if left < AT_RISK_FRACTION else "on-track"

    def response_met(self) -> bool | None:
        """True when the response came in time."""
        if self.responded is None:
            return None
        return self.responded <= self.respond_by

    def time_left(self, now: datetime) -> timedelta:
        """How long is left until the resolve deadline."""
        return self.resolve_by - now


def open_tickets(
    events: list[AlarmEvent], response_minutes: int = 3, prefix: str = "FAC"
) -> list[Ticket]:
    """One ticket per raised alarm, closed when the alarm clears.

    `response_minutes` is how long the simulated technician takes to pick the
    ticket up. Change it to see which tickets would breach on a slow night.
    """
    tickets: list[Ticket] = []
    open_by_alarm: dict[str, Ticket] = {}
    for e in events:
        t = datetime.fromisoformat(e.timestamp)
        if e.event == "RAISE":
            ticket = Ticket(
                ticket_id=f"{prefix}-{len(tickets) + 1:04d}",
                alarm=e.alarm,
                priority=PRIORITIES[SEVERITY_TO_PRIORITY[e.severity]],
                opened=t,
                responded=t + timedelta(minutes=response_minutes),
            )
            tickets.append(ticket)
            open_by_alarm[e.alarm] = ticket
        elif e.alarm in open_by_alarm:
            open_by_alarm.pop(e.alarm).resolved = t
    return tickets


def queue(tickets: list[Ticket], now: datetime) -> list[Ticket]:
    """Open tickets in the order to work them: priority, then least time left."""
    order = {"breached": 0, "at-risk": 1, "on-track": 2}
    still_open = [t for t in tickets if t.resolved is None]
    return sorted(
        still_open,
        key=lambda t: (t.priority.name, order[t.state(now)], t.time_left(now)),
    )


def humanize(delta: timedelta) -> str:
    """2 h 05 min, or -15 min when the clock has run out."""
    minutes = int(delta.total_seconds() // 60)
    sign = "-" if minutes < 0 else ""
    minutes = abs(minutes)
    if minutes >= 60:
        return f"{sign}{minutes // 60} h {minutes % 60:02d} min"
    return f"{sign}{minutes} min"

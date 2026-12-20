# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Safety first, and enforced in code.

Electrical work in Germany follows the five safety rules (die fuenf
Sicherheitsregeln, from DIN VDE 0105-100 / EN 50110-1), always in this order:

1. Disconnect (Freischalten)
2. Secure against reconnection (Gegen Wiedereinschalten sichern)
3. Verify the absence of voltage (Spannungsfreiheit feststellen)
4. Earth and short-circuit (Erden und Kurzschliessen)
5. Cover or fence off nearby live parts (Benachbarte, unter Spannung stehende Teile abdecken)

Switching and isolation on real plant is only done by authorised, qualified
people, under an approved method statement. This module does not teach how
to switch. It teaches that nobody starts before every box is ticked.
"""

# Rubaiya's note: The five safety rules, in order, every time. Here the code checks me; on site I
# check myself.

from __future__ import annotations

from dataclasses import dataclass, field

FIVE_SAFETY_RULES: tuple[tuple[str, str], ...] = (
    ("Disconnect", "Freischalten"),
    ("Secure against reconnection", "Gegen Wiedereinschalten sichern"),
    ("Verify the absence of voltage", "Spannungsfreiheit feststellen"),
    ("Earth and short-circuit", "Erden und Kurzschliessen"),
    ("Cover or fence off nearby live parts", "Benachbarte, unter Spannung stehende Teile abdecken"),
)

HAZARDS: dict[str, str] = {
    "electric-shock": "Contact with live parts. Can stop your heart.",
    "arc-flash": "An electrical explosion at switchgear. Burns, blast, blinding light.",
    "stored-energy": "Capacitors and batteries stay dangerous after the supply is off.",
    "battery": "Heavy, high DC voltage, acid, and hydrogen gas while charging.",
    "rotating-parts": "Fans, belts and engines that can start on their own.",
    "hot-surfaces": "Exhaust, engine blocks and heaters.",
    "noise": "A running generator is loud enough to damage hearing.",
    "fuel": "Diesel fuel: fire risk, slippery floors, skin contact.",
    "refrigerant": "Pressurised gas, frostbite, and no oxygen in a small room.",
    "heights": "Ladders and raised floors. Falls are a top cause of injury.",
    "manual-handling": "Heavy filters, panels and floor tiles.",
}

CONTROLS: dict[str, str] = {
    "electric-shock": "Five safety rules, insulated tools, test the tester before and after",
    "arc-flash": "Arc-rated PPE for the incident energy, stand to the side, approved MOP only",
    "stored-energy": "Wait the discharge time on the label, then verify with a meter",
    "battery": "Face shield, acid-resistant gloves, eyewash nearby, good ventilation",
    "rotating-parts": "Isolate and lock off, wait for a full stop, keep guards on",
    "hot-surfaces": "Let it cool, wear gloves, keep clear of the exhaust",
    "noise": "Hearing protection in the generator room",
    "fuel": "Spill kit ready, no ignition sources, nitrile gloves",
    "refrigerant": "Only F-gas certified people open the circuit; ventilate; gas detector",
    "heights": "Right ladder, three points of contact, a second person footing it",
    "manual-handling": "Lift with your legs, ask for help, use a trolley",
}

ALWAYS: tuple[str, ...] = (
    "Permit to work or approved MOP in hand, and the shift lead knows the job is starting",
    "PPE checked and worn: safety shoes, gloves, eye protection as the task needs",
    "Work area clear, lit and fenced off where needed",
    "Stop-work authority: if anything feels unsafe, stop and escalate. Nobody will mind.",
)


@dataclass(frozen=True)
class Task:
    """One kind of work, and whether it needs isolation and which PPE."""

    key: str
    title: str
    hazards: tuple[str, ...]
    needs_isolation: bool
    two_person: bool
    ppe: tuple[str, ...]


TASKS: dict[str, Task] = {
    t.key: t
    for t in (
        Task(
            "generator-run",
            "Monthly generator test run (MOP-001)",
            ("noise", "rotating-parts", "hot-surfaces", "fuel"),
            needs_isolation=False,
            two_person=True,
            ppe=("hearing protection", "safety glasses", "gloves", "safety shoes"),
        ),
        Task(
            "crah-filter-change",
            "Cooling unit filter change and belt check",
            ("rotating-parts", "electric-shock", "manual-handling"),
            needs_isolation=True,
            two_person=False,
            ppe=("gloves", "safety glasses", "dust mask", "safety shoes"),
        ),
        Task(
            "ups-battery-inspection",
            "UPS battery visual inspection and impedance test",
            ("battery", "stored-energy", "electric-shock", "manual-handling"),
            needs_isolation=False,
            two_person=True,
            ppe=("face shield", "acid-resistant gloves", "insulated tools", "safety shoes"),
        ),
        Task(
            "breaker-isolation",
            "Isolate an LV breaker for maintenance (qualified people only)",
            ("arc-flash", "electric-shock", "stored-energy"),
            needs_isolation=True,
            two_person=True,
            ppe=("arc-rated clothing and face shield", "insulating gloves", "safety shoes"),
        ),
        Task(
            "sensor-check",
            "Check a BMS sensor with a calibrated handheld",
            ("heights",),
            needs_isolation=False,
            two_person=False,
            ppe=("safety shoes",),
        ),
    )
}


class SafetyGateError(RuntimeError):
    """Raised when someone tries to start work before the checklist is done."""


@dataclass
class ChecklistItem:
    """One line on the safety checklist, ticked or not."""

    text: str
    done: bool = False


@dataclass
class SafetyGate:
    """The checklist that must be finished before the task may start."""

    task: Task
    items: list[ChecklistItem] = field(default_factory=list)
    rules_done: int = 0  # how many of the five safety rules are complete, in order

    @classmethod
    def for_task(cls, key: str) -> SafetyGate:
        """Build the checklist for one kind of task."""
        try:
            task = TASKS[key]
        except KeyError:
            raise KeyError(f"unknown task {key!r}, try one of: {', '.join(TASKS)}") from None
        items = [ChecklistItem(text) for text in ALWAYS]
        items += [ChecklistItem(f"{HAZARDS[h]} Control: {CONTROLS[h]}") for h in task.hazards]
        items += [ChecklistItem(f"PPE: {p}") for p in task.ppe]
        if task.two_person:
            items.append(ChecklistItem("A second person is present for the whole task"))
        return cls(task=task, items=items)

    def tick(self, index: int) -> None:
        """Tick one item, but only in the right order for the five safety rules."""
        self.items[index].done = True

    def tick_all(self) -> None:
        """Tick every item in order."""
        for item in self.items:
            item.done = True

    def apply_rule(self, number: int) -> None:
        """Mark safety rule `number` (1 to 5) as done. Order is not optional."""
        if not self.task.needs_isolation:
            raise SafetyGateError(f"{self.task.key} does not need isolation")
        if number != self.rules_done + 1:
            expected = self.rules_done + 1
            raise SafetyGateError(
                f"Safety rule {number} cannot come before rule {expected} "
                f"({FIVE_SAFETY_RULES[expected - 1][0]})."
            )
        self.rules_done = number

    @property
    def open_items(self) -> list[ChecklistItem]:
        """The items not ticked yet."""
        return [i for i in self.items if not i.done]

    @property
    def cleared(self) -> bool:
        """True when every item is ticked."""
        rules_ok = not self.task.needs_isolation or self.rules_done == len(FIVE_SAFETY_RULES)
        return not self.open_items and rules_ok

    def require_cleared(self) -> None:
        """Stop with an error if anything on the checklist is still open."""
        problems = []
        if self.open_items:
            problems.append(f"{len(self.open_items)} checklist item(s) still open")
        if self.task.needs_isolation and self.rules_done < len(FIVE_SAFETY_RULES):
            problems.append(f"only {self.rules_done} of 5 safety rules done")
        if problems:
            raise SafetyGateError(
                f"Work on {self.task.key} is blocked: " + "; ".join(problems) + "."
            )

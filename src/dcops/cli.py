# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""The ``dcops`` command line.

dcops brief                         # the shift briefing: what needs me today?
dcops alarms --scenario gen-fail    # what did the BMS see, and was it right?
dcops power --load 34 --pf 0.8      # can one UPS path carry it?
dcops incident -o out/incidents     # incident reports, straight from the data
dcops dashboard -o out/site.html    # the whole site on one screen
"""

# Rubaiya's note: Every command here is a question I would want answered at the start of a shift.

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

from dcops import (
    __version__,
    alarms,
    benchmark,
    cabling,
    capacity,
    contractors,
    cooling,
    faults,
    generator,
    incidents,
    pm,
    power,
    rca,
    rounds,
    safety,
    simulate,
    sla,
    summary,
    training,
)
from dcops.site import DEFAULT_SITE
from dcops.term import Style, gauge

SIM_DAY = date(2026, 12, 1)  # the simulated day; PM and training are judged on it


# ------------------------------------------------------------------------- helpers


def _scenario(args: argparse.Namespace) -> simulate.Scenario:
    """Build the simulated day the user asked for."""
    return simulate.build_scenario(args.scenario, seed=args.seed)


def _banner(s: Style, scenario: simulate.Scenario | None = None) -> None:
    """Print the one line header: version, site, scenario and date."""
    parts = [s(f"dcops {__version__}", "bold", "teal"), DEFAULT_SITE.name]
    if scenario is not None:
        parts.append(f"scenario {s(scenario.name, 'amber')} (seed {scenario.seed})")
        parts.append(f"{scenario.start:%Y-%m-%d}")
    print(f" {s('·', 'dim')} ".join(parts))
    print()


def _heading(s: Style, text: str) -> None:
    """Print a section heading."""
    print(s(f"▌ {text}", "bold", "teal"))


def _pm(args: argparse.Namespace) -> list[pm.PmStatus]:
    """Load the maintenance register and work out what is late."""
    return pm.pm_status(pm.load_register(getattr(args, "register", None)), SIM_DAY)


# ------------------------------------------------------------------------- commands


def cmd_scenarios(args: argparse.Namespace, s: Style) -> int:
    """dcops scenarios: list the simulated days you can pick."""
    for name, blurb in simulate.SCENARIOS.items():
        print(f"  {s(name.ljust(13), 'bold', 'amber')} {blurb}")
    return 0


def cmd_faults(args: argparse.Namespace, s: Style) -> int:
    """dcops faults: list every fault the lab knows about."""
    for code, fault in faults.CATALOG.items():
        print(f"  {s.severity(fault.severity, 8)} {s(code.ljust(18), 'bold')} {fault.title}")
    return 0


def cmd_power(args: argparse.Namespace, s: Style) -> int:
    """dcops power: can one UPS path carry the whole load on its own?"""
    kva = power.kva_from_kw(args.load, args.pf)
    amps = power.three_phase_current(kva, args.voltage)
    check = power.ups_path_check(args.load, args.pf, args.ups_kva, args.ups_kw)
    if args.json:
        print(json.dumps({"kva": kva, "amps": amps, "ups": check.to_dict()}, indent=2))
        return 0
    _heading(s, "Power: can ONE UPS path carry the whole load?")
    print(f"  Load         {args.load:g} kW at PF {args.pf:g}  →  {kva:.2f} kVA")
    print(f"  Current      {amps:.1f} A per phase at {args.voltage:g} V")
    print(f"  Reactive     {power.kvar(args.load, args.pf):.1f} kvar")
    print(f"  UPS kW       {gauge(check.kw_loading_pct / 100)} {check.kw_loading_pct:5.1f} %")
    print(f"  UPS kVA      {gauge(check.kva_loading_pct / 100)} {check.kva_loading_pct:5.1f} %")
    print(f"  Limit        {check.limiting_rating}")
    ok = check.survives_single_path_failure
    print(f"  Survives a path failure?  {s.yes_no(ok, 'YES', 'NO, the other path overloads')}")
    runtime = power.battery_runtime_minutes(
        args.load / 2, DEFAULT_SITE.battery_voltage_v, DEFAULT_SITE.battery_amp_hours
    )
    print(s(f"  Rough battery runtime per path at half load: {runtime:.0f} min", "dim"))
    return 0 if ok else 1


def cmd_cooling(args: argparse.Namespace, s: Style) -> int:
    """dcops cooling: heat load, airflow and whether cooling still has a spare unit."""
    heat = cooling.heat_load_kw(args.it, args.other)
    check = cooling.n_plus_1_check(heat, args.unit_kw, args.units)
    flow = cooling.required_airflow_m3s(heat, args.delta_t)
    if args.json:
        print(json.dumps({"heat_kw": heat, "airflow_m3s": flow, "n_plus_1": check.to_dict()}))
        return 0
    _heading(s, "Cooling: does the room survive one unit failing?")
    print(f"  Heat load    {heat:g} kW = {cooling.kw_to_btu_h(heat):,.0f} BTU/h")
    print(f"               = {cooling.kw_to_tons(heat):.1f} tons of refrigeration")
    print(
        f"  Airflow      {flow:.2f} m³/s ({cooling.m3s_to_cfm(flow):,.0f} CFM) "
        f"at ΔT {args.delta_t:g} K"
    )
    n = cooling.units_needed(heat, args.unit_kw)
    print(f"  Units        {args.units} installed, {n} needed (N), spare {args.units - n}")
    print(
        f"  After one failure  {check.capacity_after_one_failure_kw:g} kW, "
        f"headroom {check.headroom_after_failure_kw:+g} kW"
    )
    ok = check.survives_one_unit_failure
    print(f"  Survives one unit failing?  {s.yes_no(ok, 'YES', 'NO')}")
    if args.vfd_hz is not None:
        ratio = cooling.vfd_speed_ratio(args.vfd_hz)
        law = cooling.fan_affinity(ratio)
        print(
            f"  Fan at {args.vfd_hz:g} Hz  {ratio:.0%} speed → {law['flow']:.0%} air "
            f"for {law['power']:.0%} power (affinity laws)"
        )
    return 0 if ok else 1


def cmd_capacity(args: argparse.Namespace, s: Style) -> int:
    """dcops capacity: how many more racks fit, and what runs out first?"""
    site = DEFAULT_SITE
    plan = capacity.racks_that_fit(
        current_it_kw=args.current,
        rack_kw=args.rack_kw,
        power_factor=site.power_factor,
        ups_kw=site.ups_kw,
        ups_kva=site.ups_kva,
        cooling_unit_kw=site.crah_unit_kw,
        cooling_units=args.cooling_units,
        other_heat_kw=site.other_heat_kw,
        margin=args.margin,
    )
    if args.json:
        print(json.dumps(plan.to_dict(), indent=2))
        return 0
    _heading(s, f"Build-out: how many {args.rack_kw:g} kW racks still fit?")
    for name, limit in plan.limits_kw.items():
        mark = s("◀ binding", "bold", "amber") if name == plan.binding_constraint else ""
        print(f"  {name.ljust(12)} {limit:6.1f} kW  {mark}")
    print(f"  Today        {plan.current_it_kw:6.1f} kW  (spare {plan.spare_kw:+.1f} kW)")
    print(f"  New racks    {s(str(plan.new_racks), 'bold')}")
    return 0


def cmd_simulate(args: argparse.Namespace, s: Style) -> int:
    """dcops simulate: save one simulated day of readings to a CSV file."""
    scenario = _scenario(args)
    path = simulate.write_csv(scenario.rows, args.output)
    print(f"Wrote {len(scenario.rows)} readings to {path}")
    for fault in scenario.truth:
        print(f"  injected {s(fault.code, 'amber')} on {fault.asset}, {fault.window}")
    return 0


def cmd_alarms(args: argparse.Namespace, s: Style) -> int:
    """dcops alarms: run the alarm rules over a simulated day and print the log."""
    scenario = _scenario(args)
    events = alarms.evaluate(scenario.rows)
    result = alarms.score(events, scenario.truth)
    if args.json:
        print(json.dumps({"events": [e.to_dict() for e in events], "score": result.to_dict()}))
        return 0
    _banner(s, scenario)
    _heading(s, "Alarm log")
    if not events:
        print(s("  No alarms all day. Quiet days are good days.", "dim"))
    for e in events:
        arrow = s("▲ RAISE", "bold", "red") if e.event == "RAISE" else s("▽ clear", "teal")
        print(f"  {e.clock}  {arrow}  {s.severity(e.severity, 8)} {e.alarm}")
        if args.advice and e.advice:
            print(s(f"                 {e.advice}", "dim"))
    if args.check:
        print()
        _heading(s, "Score against what the simulator really broke")
        print(
            f"  precision {result.precision:.0%}, recall {result.recall:.0%} "
            f"({result.detected}/{result.expected} expected alarms, {result.raised} raised)"
        )
        for name in result.missed:
            print(f"  {s('missed', 'red')} {name}")
        for name in result.false_alarms:
            print(f"  {s('false alarm', 'amber')} {name}")
        return 0 if result.perfect else 1
    return 0


def cmd_tickets(args: argparse.Namespace, s: Style) -> int:
    """dcops tickets: the open tickets and their SLA clocks at a time of day."""
    scenario = _scenario(args)
    events = alarms.evaluate(scenario.rows)
    hh, mm = (int(x) for x in args.at.split(":"))
    now = scenario.start.replace(hour=hh, minute=mm)
    seen = [e for e in events if datetime.fromisoformat(e.timestamp) <= now]
    tickets = sla.open_tickets(seen, response_minutes=args.response)
    _banner(s, scenario)
    _heading(s, f"Ticket queue at {args.at}")
    queue = sla.queue(tickets, now)
    if not queue:
        print(s("  No open tickets. Go and do a walkthrough round.", "dim"))
    for t in queue:
        state = t.state(now)
        colour = {"breached": "red", "at-risk": "amber"}.get(state, "teal")
        print(
            f"  {s(t.priority.name, 'bold')} {t.ticket_id}  {t.alarm.ljust(24)} "
            f"{s(state.ljust(8), 'bold', colour)} {sla.humanize(t.time_left(now))} left"
        )
    closed = [t for t in tickets if t.resolved is not None]
    if closed:
        met = sum(1 for t in closed if t.state(now) == "met")
        print(s(f"  {len(closed)} closed today, {met} within SLA", "dim"))
    return 0


def cmd_pm(args: argparse.Namespace, s: Style) -> int:
    """dcops pm: which maintenance is overdue or due soon."""
    statuses = _pm(args)
    if args.output:
        pm.write_schedule(statuses, args.output)
    if args.json:
        print(json.dumps([x.to_dict() for x in statuses], indent=2))
        return 0
    _heading(s, f"Preventive maintenance on {SIM_DAY}")
    for st in statuses:
        if st.status == "OK" and not args.all:
            continue
        print(
            f"  {s.status(st.status, 9)} {st.task.asset_id.ljust(10)} {st.task.pm_task} "
            + s(f"(due {st.due_date}, {st.days_left:+d} d)", "dim")
        )
    print(
        f"  PM compliance {gauge(pm.compliance_pct(statuses) / 100)} "
        f"{pm.compliance_pct(statuses)} %"
    )
    return 0


def cmd_round(args: argparse.Namespace, s: Style) -> int:
    """dcops round: check the walkthrough readings against their limits."""
    rows = rounds.load_round(args.file)
    findings = rounds.check_round(rows)
    if args.json:
        print(json.dumps([f.to_dict() for f in findings], indent=2))
        return 0
    _heading(s, f"Walkthrough round: {len(rows)} readings, {len(findings)} finding(s)")
    for f in findings:
        print(
            f"  {s('!', 'bold', 'amber')} {f.asset_id.ljust(10)} {f.reading}: {s(f.value, 'bold')}"
        )
        print(s(f"      limit {f.limit}. {f.why}", "dim"))
    return 1 if findings else 0


def cmd_permits(args: argparse.Namespace, s: Style) -> int:
    """dcops permits: check each contractor permit and say GO or HOLD."""
    permits = contractors.load_permits(args.file)
    issues = contractors.check_permits(permits)
    ready = contractors.ready_to_start(permits, issues)
    _heading(s, "Contractor permits to work")
    for p in permits:
        ok = p.permit_id in ready
        print(f"  {s.yes_no(ok, 'GO  ', 'HOLD')} {p.permit_id} {p.contractor}: {p.task}")
        for i in issues:
            if i.permit_id == p.permit_id:
                colour = "red" if i.blocking else "grey"
                print(s(f"         {'✕' if i.blocking else '·'} {i.problem}", colour))
    return 0


def cmd_training(args: argparse.Namespace, s: Style) -> int:
    """dcops training: who is trained for what, and where a shift has a gap."""
    matrix = training.load_matrix(args.file)
    gaps = training.gaps(matrix, SIM_DAY)
    _heading(s, f"Training matrix on {SIM_DAY}")
    for g in gaps:
        colour = {"EXPIRED": "red", "EXPIRING": "amber"}.get(g.status, "grey")
        when = f" ({g.expires})" if g.expires else ""
        print(f"  {s(g.status.ljust(8), 'bold', colour)} {g.technician.ljust(10)} {g.label}{when}")
    holes = training.uncovered(matrix, SIM_DAY)
    for shift, comp in holes:
        print(
            s(f"  Shift {shift} has nobody valid for {training.COMPETENCES[comp]}", "bold", "red")
        )
    return 1 if holes else 0


def cmd_cabling(args: argparse.Namespace, s: Style) -> int:
    """dcops cabling: check copper and fibre test results."""
    results = cabling.check_tests(cabling.load_tests(args.file))
    _heading(s, "Cable certification results")
    for r in results:
        print(f"  {s.status(r.verdict, 4)} {r.cable_id.ljust(13)} {r.media.ljust(6)} {r.detail}")
    return 1 if any(r.verdict == "FAIL" for r in results) else 0


def cmd_safety(args: argparse.Namespace, s: Style) -> int:
    """dcops safety: the checklist to finish before a task starts."""
    if args.task is None:
        for key, task in safety.TASKS.items():
            print(f"  {s(key.ljust(24), 'bold', 'amber')} {task.title}")
        return 0
    gate = safety.SafetyGate.for_task(args.task)
    _heading(s, f"Before you start: {gate.task.title}")
    for item in gate.items:
        print(f"  ☐ {item.text}")
    if gate.task.needs_isolation:
        print()
        _heading(s, "Isolation: the five safety rules, in this order")
        for n, (en, de) in enumerate(safety.FIVE_SAFETY_RULES, 1):
            print(f"  {n}. {en} " + s(f"({de})", "dim"))
        print(
            s(
                "  Only authorised, qualified people switch or isolate. Everyone else stops here.",
                "amber",
            )
        )
    return 0


def cmd_generator(args: argparse.Namespace, s: Style) -> int:
    """dcops generator: fuel burn, hours left and when to call the tanker."""
    plan = generator.fuel_plan(
        args.load, args.kva, args.tank, args.fuel, args.lead_time, args.reserve
    )
    if args.json:
        print(json.dumps(plan.to_dict(), indent=2))
        return 0 if plan.tanker_in_time else 1
    _heading(s, "Generator: how long can this path run on diesel?")
    print(f"  Set          {args.kva:g} kVA  →  {plan.rated_kw:g} kW at PF 0.8")
    print(f"  Loading      {gauge(plan.loading_pct / 100)} {plan.loading_pct:5.1f} %")
    print(f"  Burn         {plan.burn_l_per_h:.1f} l/h at {args.load:g} kW")
    print(
        f"  Usable fuel  {plan.usable_l:.0f} l ({args.fuel:g} % of {args.tank:g} l, "
        f"{args.reserve:g} % kept back)"
    )
    print(f"  Runtime      {plan.runtime_h:.1f} h")
    if plan.tanker_in_time:
        print(
            f"  Call tanker  within {s(f'{plan.call_tanker_within_h:.1f} h', 'bold', 'teal')} "
            f"(delivery takes {plan.lead_time_h:g} h)"
        )
    for w in plan.warnings:
        print(s(f"  ⚠ {w}", "amber"))
    return 0 if plan.tanker_in_time else 1


def cmd_benchmark(args: argparse.Namespace, s: Style) -> int:
    """dcops benchmark: compare the alarm rules with plain threshold alarms."""
    results = benchmark.run_all(args.seeds)
    drift = benchmark.drift_detection_minutes(args.seeds)
    if args.json:
        data = {"results": [r.to_dict() for r in results], "drift_minutes": drift}
        print(json.dumps(data, indent=2))
        return 0
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(benchmark.to_markdown(results, drift), encoding="utf-8")
        print(f"Wrote {path}")
        return 0
    _heading(s, f"Alarm engine vs. naive thresholds, {args.seeds} simulated days each")
    print(s("  scenario        should  engine   naive  noise cut  missed", "dim"))
    for r in results:
        print(
            f"  {r.scenario.ljust(14)} {r.expected:7d} {r.engine_raised:7d} {r.naive_raised:7d}"
            f"  {r.noise_cut_pct:8.1f} %  {r.engine_missed:6d}"
        )
    if drift:
        print(
            f"  Sensor drift found after {min(drift)} to {max(drift)} min, "
            f"{sum(drift) / len(drift):.0f} on average."
        )
    fans = cooling.spread_fan_power(DEFAULT_SITE.crah_needed, DEFAULT_SITE.crah_installed)
    print(
        f"  Running all {DEFAULT_SITE.crah_installed} CRAHs at {fans['speed'] * 100:.0f} % speed "
        f"instead of {DEFAULT_SITE.crah_needed} at full: "
        f"{fans['saving_pct']:.0f} % less fan power."
    )
    return 0


def cmd_explain(args: argparse.Namespace, s: Style) -> int:
    """dcops explain: the whole story of one fault, from cause to prevention."""
    f = faults.get(args.fault)
    print(s(f"{f.code}: {f.title}", "bold", "teal"), s(f"[{f.severity}, {f.asset}]", "dim"))
    print()
    print(f"  {f.story}")
    for title, items in (
        ("You will see", f.symptoms),
        ("It could be", f.possible_causes),
        ("Still missing", f.missing_evidence),
        ("Do now", f.immediate_actions),
        ("Stop it happening again", f.prevention),
    ):
        print()
        _heading(s, title)
        for item in items:
            print(f"  • {item}")
    print()
    print(
        s(
            f"  Procedure: docs/procedures/{f.procedure}   Safety: dcops safety {f.safety_task}",
            "dim",
        )
    )
    return 0


def _incidents(args: argparse.Namespace) -> tuple[simulate.Scenario, list[incidents.Incident]]:
    """Build the incident reports for a simulated day."""
    scenario = _scenario(args)
    events = alarms.evaluate(scenario.rows)
    return scenario, incidents.build_incidents(scenario, events, _pm(args))


def cmd_incident(args: argparse.Namespace, s: Style) -> int:
    """dcops incident: write the incident reports as Markdown files."""
    scenario, incs = _incidents(args)
    for path in incidents.write_all(incs, scenario, args.output):
        print(f"Wrote {path}")
    if not incs:
        print(s("No incidents in this scenario. Nothing to write.", "dim"))
    return 0


def cmd_rca(args: argparse.Namespace, s: Style) -> int:
    """dcops rca: write the RCA meeting packs as Markdown files."""
    _, incs = _incidents(args)
    for path in rca.write_all(incs, args.output):
        print(f"Wrote {path}")
    return 0


def _summary_parts(args: argparse.Namespace):
    """Collect everything the trend summary needs for one simulated day."""
    scenario = _scenario(args)
    events = alarms.evaluate(scenario.rows)
    statuses = _pm(args)
    findings = rounds.check_round(rounds.load_round())
    m = summary.metrics(scenario, events, statuses, pm.compliance_pct(statuses), findings)
    actions = summary.recommended_actions(m, events, statuses, findings)
    return scenario, events, statuses, findings, m, actions


def cmd_summary(args: argparse.Namespace, s: Style) -> int:
    """dcops summary: the one page trend summary for a manager."""
    scenario, events, _, _, m, actions = _summary_parts(args)
    text = summary.to_markdown(scenario, m, actions, events)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Wrote {out} ({len(actions)} recommended actions)")
    else:
        print(text)
    return 0


def cmd_brief(args: argparse.Namespace, s: Style) -> int:
    """The shift briefing: everything that needs a human today, worst first."""
    scenario, events, statuses, findings, m, _ = _summary_parts(args)
    _banner(s, scenario)
    up = alarms.raised(events)
    sev = m.alarms_by_severity
    print(
        f"  IT availability {s(f'{m.it_availability_pct:.3f} %', 'bold', 'teal')}   "
        f"alarms {s(str(sev['CRITICAL']), 'bold', 'red')} critical, "
        f"{s(str(sev['MAJOR']), 'bold', 'amber')} major, "
        f"{s(str(sev['MINOR']), 'bold', 'blue')} minor   "
        f"PM compliance {s(f'{m.pm_compliance_pct} %', 'bold')}"
    )
    print()
    _heading(s, "What happened on this shift")
    if not up:
        print(s("  Nothing. The plant behaved.", "dim"))
    for inc in incidents.build_incidents(scenario, events, statuses):
        first = inc.first_alarm
        when = first.clock if first else inc.injected.window
        print(f"  {s.severity(inc.fault.severity, 8)} {when}  {inc.fault.title}")
        for fact in inc.facts[:2]:
            print(s(f"                  {fact}", "dim"))
    still = alarms.still_active(events)
    if still:
        print(s(f"  Still active at end of day: {', '.join(still)}", "bold", "amber"))
    print()
    _heading(s, "Maintenance that is late")
    for st in statuses:
        if st.status == "OVERDUE":
            print(
                f"  {s.status('OVERDUE', 8)} {st.task.asset_id.ljust(10)} {st.task.pm_task} "
                + s(f"({st.days_overdue} d)", "dim")
            )
    print()
    _heading(s, "From the morning round")
    for f in findings:
        print(f"  {s('!', 'bold', 'amber')} {f.asset_id.ljust(10)} {f.reading} = {f.value}")
    permits = contractors.load_permits()
    issues = contractors.check_permits(permits)
    held = [p for p in permits if p.permit_id not in contractors.ready_to_start(permits, issues)]
    if held:
        print()
        _heading(s, "Contractor work on hold")
        for p in held:
            first_issue = next(
                i.problem for i in issues if i.permit_id == p.permit_id and i.blocking
            )
            print(f"  {s('HOLD', 'bold', 'red')} {p.permit_id} {p.task}: " + s(first_issue, "dim"))
    holes = training.uncovered(training.load_matrix(), SIM_DAY)
    if holes:
        print()
        _heading(s, "People")
        for shift, comp in holes:
            print(
                f"  {s('!', 'bold', 'red')} Shift {shift} has nobody valid for "
                f"{training.COMPETENCES[comp]}"
            )
    print()
    print(
        s(
            "  Full report: dcops summary -o out/trend_summary.md   Site view: dcops dashboard",
            "dim",
        )
    )
    return 0


def cmd_dashboard(args: argparse.Namespace, s: Style) -> int:
    """dcops dashboard: write the offline control room page as one HTML file."""
    from dcops import dashboard

    scenario, events, statuses, findings, m, actions = _summary_parts(args)
    html = dashboard.render(scenario, events, statuses, findings, m, actions)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out}. Open it in any browser, no internet needed.")
    return 0


# ---------------------------------------------------------------------------- parser


def build_parser() -> argparse.ArgumentParser:
    """Describe every command and option the dcops tool understands."""
    p = argparse.ArgumentParser(
        prog="dcops",
        description="DC Facilities Ops Lab: practise DCEO work on a simulated data hall.",
    )
    p.add_argument("--version", action="version", version=f"dcops {__version__}")
    p.add_argument("--no-color", action="store_true", help="plain text output")
    sub = p.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def scen(sp: argparse.ArgumentParser) -> None:
        """Add the --scenario and --seed options to a command."""
        sp.add_argument("--scenario", default=simulate.DEFAULT_SCENARIO, choices=simulate.SCENARIOS)
        sp.add_argument("--seed", type=int, default=simulate.DEFAULT_SEED)

    sp = sub.add_parser("brief", help="the shift briefing: what needs me today?")
    scen(sp)
    sp.set_defaults(func=cmd_brief)

    sub.add_parser("scenarios", help="list the simulated days").set_defaults(func=cmd_scenarios)
    sub.add_parser("faults", help="list the fault catalogue").set_defaults(func=cmd_faults)

    sp = sub.add_parser("power", help="UPS path check, kVA and current")
    sp.add_argument("--load", type=float, default=24.0, help="IT load in kW")
    sp.add_argument("--pf", type=float, default=0.9, help="power factor")
    sp.add_argument("--voltage", type=float, default=400.0, help="line voltage")
    sp.add_argument("--ups-kva", type=float, default=DEFAULT_SITE.ups_kva)
    sp.add_argument("--ups-kw", type=float, default=DEFAULT_SITE.ups_kw)
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_power)

    sp = sub.add_parser("benchmark", help="measure the alarm engine against naive thresholds")
    sp.add_argument("--seeds", type=int, default=benchmark.DEFAULT_SEEDS, help="days per scenario")
    sp.add_argument("-o", "--output", help="write the results as Markdown")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_benchmark)

    sp = sub.add_parser("generator", help="diesel burn, runtime and when to call the tanker")
    sp.add_argument("--load", type=float, default=24.0, help="load on the generator in kW")
    sp.add_argument("--kva", type=float, default=DEFAULT_SITE.generator_kva)
    sp.add_argument("--tank", type=float, default=DEFAULT_SITE.generator_tank_l, help="litres")
    sp.add_argument("--fuel", type=float, default=80.0, help="fuel level in %%")
    sp.add_argument("--reserve", type=float, default=generator.DEFAULT_RESERVE_PCT)
    sp.add_argument(
        "--lead-time", type=float, default=DEFAULT_SITE.fuel_lead_time_h, help="delivery hours"
    )
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_generator)

    sp = sub.add_parser("cooling", help="heat load, airflow and N+1 check")
    sp.add_argument("--it", type=float, default=24.0, help="IT load in kW")
    sp.add_argument(
        "--other", type=float, default=DEFAULT_SITE.other_heat_kw, help="other heat in kW"
    )
    sp.add_argument("--unit-kw", type=float, default=DEFAULT_SITE.crah_unit_kw)
    sp.add_argument("--units", type=int, default=DEFAULT_SITE.crah_installed)
    sp.add_argument("--delta-t", type=float, default=12.0, help="air temperature rise in K")
    sp.add_argument(
        "--vfd-hz", type=float, default=None, help="show fan affinity at this frequency"
    )
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_cooling)

    sp = sub.add_parser("capacity", help="how many new racks still fit?")
    sp.add_argument("--current", type=float, default=27.0, help="IT load today in kW")
    sp.add_argument("--rack-kw", type=float, default=3.0)
    sp.add_argument("--cooling-units", type=int, default=DEFAULT_SITE.crah_installed)
    sp.add_argument("--margin", type=float, default=0.10)
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_capacity)

    sp = sub.add_parser("simulate", help="write one simulated day of telemetry to CSV")
    scen(sp)
    sp.add_argument("-o", "--output", default="out/telemetry.csv")
    sp.set_defaults(func=cmd_simulate)

    sp = sub.add_parser("alarms", help="run the alarm engine over a simulated day")
    scen(sp)
    sp.add_argument("--check", action="store_true", help="score against the ground truth")
    sp.add_argument("--advice", action="store_true", help="print what to do for each alarm")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_alarms)

    sp = sub.add_parser("tickets", help="the SLA ticket queue at a time of day")
    scen(sp)
    sp.add_argument("--at", default="14:05", help="time of day, HH:MM")
    sp.add_argument("--response", type=int, default=3, help="minutes to pick a ticket up")
    sp.set_defaults(func=cmd_tickets)

    sp = sub.add_parser("pm", help="preventive maintenance status")
    sp.add_argument("--register", help="asset register CSV (default: bundled example)")
    sp.add_argument("--all", action="store_true", help="also list tasks that are OK")
    sp.add_argument("-o", "--output", help="write the schedule as CSV")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_pm)

    sp = sub.add_parser("round", help="check a walkthrough round")
    sp.add_argument("file", nargs="?", help="round CSV (default: bundled example)")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_round)

    sp = sub.add_parser("permits", help="check contractor permits to work")
    sp.add_argument("file", nargs="?")
    sp.set_defaults(func=cmd_permits)

    sp = sub.add_parser("training", help="training matrix gaps and shift coverage")
    sp.add_argument("file", nargs="?")
    sp.set_defaults(func=cmd_training)

    sp = sub.add_parser("cabling", help="check copper and fibre certification results")
    sp.add_argument("file", nargs="?")
    sp.set_defaults(func=cmd_cabling)

    sp = sub.add_parser("safety", help="the checklist before a task")
    sp.add_argument("task", nargs="?", choices=list(safety.TASKS))
    sp.set_defaults(func=cmd_safety)

    sp = sub.add_parser("explain", help="the whole story of one fault")
    sp.add_argument("fault")
    sp.set_defaults(func=cmd_explain)

    for name, func, default, help_ in (
        ("incident", cmd_incident, "out/incidents", "write incident reports"),
        ("rca", cmd_rca, "out/rca", "write RCA meeting packs"),
    ):
        sp = sub.add_parser(name, help=help_)
        scen(sp)
        sp.add_argument("-o", "--output", default=default)
        sp.set_defaults(func=func)

    sp = sub.add_parser("summary", help="the trend summary for management")
    scen(sp)
    sp.add_argument("-o", "--output")
    sp.set_defaults(func=cmd_summary)

    sp = sub.add_parser("dashboard", help="write the offline site dashboard")
    scen(sp)
    sp.add_argument("-o", "--output", default="out/site.html")
    sp.set_defaults(func=cmd_dashboard)
    return p


def main(argv: list[str] | None = None) -> int:
    """Start here: read the command line and run the matching command."""
    args = build_parser().parse_args(argv)
    style = Style(enabled=False) if args.no_color else Style()
    try:
        return args.func(args, style)
    except (KeyError, ValueError) as exc:
        print(f"dcops: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

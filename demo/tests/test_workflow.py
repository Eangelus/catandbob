from dataclasses import FrozenInstanceError

import pytest

from catbob_mini.audit import AuditLog
from catbob_mini.risk import TaskProfile
from catbob_mini.workflow import DecisionStatus, Executor, Gate, Planner


def _pipeline():
    audit = AuditLog()
    return audit, Planner(audit), Gate(audit), Executor(audit)


def test_low_risk_task_is_auto_approved_and_executed():
    _audit, planner, gate, executor = _pipeline()
    plan = planner.plan("Tippfehler in Doku korrigieren", TaskProfile())
    decision = gate.decide(plan)
    result = executor.execute(plan, decision)

    assert decision.status == DecisionStatus.AUTO_APPROVED
    assert result == "erledigt: Tippfehler in Doku korrigieren"


def test_high_risk_task_is_blocked_without_human_approval():
    _audit, planner, gate, executor = _pipeline()
    plan = planner.plan("Billing-Logik aendern", TaskProfile(touches_billing=True))
    decision = gate.decide(plan, human_approved=False)
    result = executor.execute(plan, decision)

    assert decision.status == DecisionStatus.PENDING_HUMAN
    assert result is None


def test_high_risk_task_runs_after_explicit_human_approval():
    _audit, planner, gate, executor = _pipeline()
    plan = planner.plan("Billing-Logik aendern", TaskProfile(touches_billing=True))
    decision = gate.decide(plan, human_approved=True)
    result = executor.execute(plan, decision)

    assert decision.status == DecisionStatus.AUTO_APPROVED
    assert result is not None


def test_full_pipeline_writes_one_audit_entry_per_stage():
    audit, planner, gate, executor = _pipeline()
    plan = planner.plan("Feature bauen", TaskProfile())
    decision = gate.decide(plan)
    executor.execute(plan, decision)

    actions = [entry.action for entry in audit.entries]
    assert actions == ["plan_created", "auto_approved", "execution_completed"]


def test_blocked_execution_is_also_audited():
    audit, planner, gate, executor = _pipeline()
    plan = planner.plan("Auth-Flow aendern", TaskProfile(touches_auth=True))
    decision = gate.decide(plan)
    executor.execute(plan, decision)

    actions = [entry.action for entry in audit.entries]
    assert actions == ["plan_created", "pending_human", "execution_blocked"]


def test_approval_of_another_plan_is_rejected_and_audited():
    audit, planner, gate, executor = _pipeline()
    harmless = planner.plan("Tippfehler korrigieren", TaskProfile())
    critical = planner.plan(
        "Produktionsdaten loeschen",
        TaskProfile(touches_production_data=True, reversible=False),
    )
    foreign_decision = gate.decide(harmless)

    assert executor.execute(critical, foreign_decision) is None
    assert audit.entries[-1].action == "execution_blocked"


def test_identical_looking_plan_needs_its_own_approval():
    _audit, planner, gate, executor = _pipeline()
    first = planner.plan("Billing aendern", TaskProfile(touches_billing=True))
    second = planner.plan("Billing aendern", TaskProfile(touches_billing=True))
    approval = gate.decide(first, human_approved=True)

    assert executor.execute(second, approval) is None


def test_plan_profile_and_decision_are_immutable():
    _audit, planner, gate, _executor = _pipeline()
    plan = planner.plan("Billing aendern", TaskProfile(touches_billing=True))
    decision = gate.decide(plan)

    with pytest.raises(FrozenInstanceError):
        decision.status = DecisionStatus.AUTO_APPROVED
    with pytest.raises(FrozenInstanceError):
        plan.request = "etwas anderes"
    with pytest.raises(FrozenInstanceError):
        plan.profile.touches_billing = False

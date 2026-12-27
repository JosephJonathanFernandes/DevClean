import uuid
from pathlib import Path

import pytest

from devclean.application.cleanup.planner import CleanupPlanner
from devclean.application.cleanup.recommendation_engine import RecommendationEngine
from devclean.domain.entities.audit_item import AuditItem
from devclean.domain.entities.audit_report import AuditReport
from devclean.domain.entities.cleanup_decision import CleanupDecision
from devclean.domain.entities.cleanup_plan import CleanupAction, CleanupPlan
from devclean.domain.entities.cleanup_policy import AggressivePolicy, BalancedPolicy, ConservativePolicy
from devclean.domain.entities.recommendation import Recommendation
from devclean.domain.entities.scan_summary import ScanSummary
from devclean.domain.enums.category import Category
from devclean.domain.enums.cleanup import CleanupMode, CleanupOperation, RollbackStrategy
from devclean.domain.enums.confidence_level import ConfidenceLevel
from devclean.domain.enums.recommendation_reason import RecommendationReason
from devclean.domain.enums.risk_level import RiskLevel
from devclean.infrastructure.cleanup.executor import CleanupExecutor
from devclean.infrastructure.cleanup.operation_executors import DeleteFileExecutor

ALL_POLICIES = (ConservativePolicy, BalancedPolicy, AggressivePolicy)


def _plan_for(items: list[AuditItem], policy) -> CleanupPlan:
    total = sum(i.size_bytes for i in items)
    reclaimable = sum(i.size_bytes for i in items if i.is_reclaimable)
    report = AuditReport(
        items=tuple(items),
        summary=ScanSummary(
            total_items=len(items),
            total_size_bytes=total,
            reclaimable_size_bytes=reclaimable,
        ),
    )
    decisions = RecommendationEngine().generate_recommendations(report)
    return CleanupPlanner().create_plan(decisions, policy)


@pytest.mark.parametrize("policy", ALL_POLICIES)
def test_never_plans_installed_python_packages(policy):
    items = [
        AuditItem(
            path=Path("/opt/python3.12"),
            size_bytes=120_000_000,
            category=Category.UNKNOWN,
            risk_level=RiskLevel.HIGH,
            description="Python 3.12 Installation",
            confidence=ConfidenceLevel.VERIFIED,
            is_reclaimable=False,
        ),
        AuditItem(
            path=Path("/opt/python3.11"),
            size_bytes=95_000_000,
            category=Category.UNKNOWN,
            risk_level=RiskLevel.HIGH,
            description="Python 3.11 Installation",
            confidence=ConfidenceLevel.VERIFIED,
            is_reclaimable=True,
        ),
    ]
    plan = _plan_for(items, policy)
    assert plan.actions == ()


@pytest.mark.parametrize("policy", ALL_POLICIES)
def test_never_plans_virtual_environments(policy):
    items = [
        AuditItem(
            path=Path("/projects/app/.venv"),
            size_bytes=50_000_000,
            category=Category.VENV,
            risk_level=RiskLevel.HIGH,
            description="Python virtual environment",
            confidence=ConfidenceLevel.VERIFIED,
            is_reclaimable=True,
        ),
        AuditItem(
            path=Path("/home/dev/miniconda3/envs/ml"),
            size_bytes=800_000_000,
            category=Category.CONDA_ENV,
            risk_level=RiskLevel.HIGH,
            description="Conda environment",
            confidence=ConfidenceLevel.VERIFIED,
            is_reclaimable=True,
        ),
    ]
    plan = _plan_for(items, policy)
    assert plan.actions == ()


@pytest.mark.parametrize("policy", ALL_POLICIES)
def test_never_plans_chrome_profiles(policy):
    items = [
        AuditItem(
            path=Path("/home/dev/.config/google-chrome/Default"),
            size_bytes=400_000_000,
            category=Category.CHROME_PROFILE,
            risk_level=RiskLevel.HIGH,
            description="Chrome user profile",
            confidence=ConfidenceLevel.VERIFIED,
            is_reclaimable=False,
        ),
    ]
    plan = _plan_for(items, policy)
    assert plan.actions == ()


def test_never_deletes_user_documents(tmp_path: Path):
    import devclean

    workspace = tmp_path / "workspace"
    workspace.mkdir()
    docs = tmp_path / "Documents"
    docs.mkdir()
    files = {
        docs / "notes.txt": b"important personal notes",
        docs / "tax-2026.pdf": b"%PDF-1.4 unique document content",
        docs / "resume.docx": b"PK unique resume content",
    }
    for file_path, content in files.items():
        file_path.write_bytes(content)

    # Scanning Documents with unique files must yield zero planned actions under all policies
    for policy in ("conservative", "balanced", "aggressive"):
        plan = devclean.cleanup(docs, policy=policy)
        doc_actions = [
            a
            for a in plan.actions
            if any(str(p).startswith(str(docs)) for p in a.decision.recommendation.files_affected)
        ]
        assert doc_actions == []

    # Executor confined to workspace must refuse deleting a file inside Documents
    target = docs / "notes.txt"
    executor = CleanupExecutor(allowed_roots=(workspace,))
    item = AuditItem(
        path=target,
        size_bytes=target.stat().st_size,
        category=Category.DUPLICATE_FILE,
        risk_level=RiskLevel.SAFE,
        description="Refused document",
        confidence=ConfidenceLevel.VERIFIED,
    )
    decision = CleanupDecision(
        item=item,
        recommendation=Recommendation(
            title="Remove",
            explanation="test",
            safety_reason="test",
            rollback=RollbackStrategy.ARCHIVE_AND_RESTORE,
            operation=CleanupOperation.DELETE_FILE,
            files_affected=(target,),
        ),
        priority_score=10.0,
        reason=RecommendationReason.STALE_CACHE,
    )
    plan = CleanupPlan(
        id=uuid.uuid4(),
        actions=(CleanupAction(id=uuid.uuid4(), decision=decision, requires_confirmation=False),),
        estimated_reclaimable_bytes=item.size_bytes,
        risk_summary={RiskLevel.SAFE: 1},
    )
    validation = executor.validate(plan)
    assert not validation.passed
    report = executor.execute(plan, mode=CleanupMode.EXECUTE)
    assert report.succeeded == 0
    assert report.failed == 1
    assert target.exists()


def test_duplicate_file_moves_to_trash_and_is_reversible(tmp_path: Path):
    import shutil

    dup_file = tmp_path / "copy.bin"
    payload = b"duplicate-content-12345"
    dup_file.write_bytes(payload)
    trash_root = tmp_path / "trash"

    item = AuditItem(
        path=dup_file,
        size_bytes=len(payload),
        category=Category.DUPLICATE_FILE,
        risk_level=RiskLevel.SAFE,
        description=f"Duplicate of {tmp_path / 'orig.bin'}",
        confidence=ConfidenceLevel.VERIFIED,
        metadata={"is_duplicate": True, "original_path": str(tmp_path / "orig.bin")},
    )
    decisions = RecommendationEngine().generate_recommendations(
        AuditReport(
            items=(item,),
            summary=ScanSummary(
                total_items=1,
                total_size_bytes=len(payload),
                reclaimable_size_bytes=len(payload),
            ),
        )
    )
    assert decisions[0].recommendation.rollback == RollbackStrategy.ARCHIVE_AND_RESTORE

    plan = CleanupPlanner().create_plan(decisions, ConservativePolicy)
    assert len(plan.actions) == 1

    file_executor = DeleteFileExecutor(trash_root=trash_root)
    result = file_executor.execute(plan.actions[0])
    assert result.success
    assert result.freed_bytes == len(payload)
    assert result.rollback_available is True
    assert not dup_file.exists()

    trash_map = file_executor.get_trash_map()
    assert len(trash_map) == 1
    trashed_path, original_path = next(iter(trash_map.items()))
    assert trashed_path.exists()
    assert original_path == dup_file

    # Restoring from trash restores identical bytes
    shutil.move(str(trashed_path), str(original_path))
    assert dup_file.read_bytes() == payload

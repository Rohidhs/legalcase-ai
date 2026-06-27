import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.case_task import CaseTask
from app.models.document import Document
from app.models.complaint_draft import ComplaintDraft
from app.models.user import User
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.case_service import get_owned_case_or_404
from app.services.evidence_checklist import compute_missing
from app.services.task_seeder import generate_default_tasks
from app.utils.exceptions import NotFoundError

router = APIRouter(prefix="/cases/{case_id}/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskRead])
def list_tasks(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    stmt = select(CaseTask).where(CaseTask.case_id == case.id).order_by(CaseTask.is_done, CaseTask.created_at)
    return db.scalars(stmt).all()


@router.post("", response_model=TaskRead, status_code=201)
def create_task(
    case_id: uuid.UUID,
    payload: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    task = CaseTask(case_id=case.id, source="manual", **payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.post("/generate", response_model=list[TaskRead], status_code=201)
def generate_tasks(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Seeds a starter task list (deterministic, see task_seeder.py) based on the
    case's missing evidence, urgency, and whether a complaint draft exists yet.
    Safe to call more than once — it only adds tasks, never duplicates titles
    that already exist for this case.
    """
    case = get_owned_case_or_404(case_id, current_user, db)

    documents = db.scalars(select(Document).where(Document.case_id == case.id)).all()
    found_categories = {
        doc.analysis.document_category
        for doc in documents
        if doc.analysis and doc.analysis.document_category and doc.analysis.document_category != "other"
    }
    category_name = case.category.name if case.category else None
    missing_labels = [item["label"] for item in compute_missing(category_name, found_categories)]

    has_complaint_draft = (
        db.scalar(
            select(ComplaintDraft).where(
                ComplaintDraft.case_id == case.id, ComplaintDraft.draft_type == "complaint_letter"
            )
        )
        is not None
    )

    candidate_tasks = generate_default_tasks(
        missing_evidence_labels=missing_labels,
        has_complaint_draft=has_complaint_draft,
        is_urgent=(case.urgency == "high"),
    )

    existing_titles = {t.title for t in db.scalars(select(CaseTask).where(CaseTask.case_id == case.id)).all()}
    created_tasks = []
    for candidate in candidate_tasks:
        if candidate["title"] in existing_titles:
            continue
        task = CaseTask(
            case_id=case.id,
            title=candidate["title"],
            description=candidate["description"] or None,
            source="ai_generated",
        )
        db.add(task)
        created_tasks.append(task)

    db.commit()
    for task in created_tasks:
        db.refresh(task)
    return created_tasks


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    case_id: uuid.UUID,
    task_id: uuid.UUID,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    task = db.scalar(select(CaseTask).where(CaseTask.id == task_id, CaseTask.case_id == case.id))
    if task is None:
        raise NotFoundError(detail="Task not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    case_id: uuid.UUID,
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    task = db.scalar(select(CaseTask).where(CaseTask.id == task_id, CaseTask.case_id == case.id))
    if task is None:
        raise NotFoundError(detail="Task not found")
    db.delete(task)
    db.commit()
    return None

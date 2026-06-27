import uuid
from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_admin_user
from app.db.session import get_db
from app.models.case import Case
from app.models.category import Category, Subcategory
from app.models.user import User
from app.schemas.admin import (
    AdminCaseRead,
    AdminUserRead,
    AdminUserUpdate,
    AnalyticsResponse,
    CategoryCreate,
    CategoryUpdate,
    SubcategoryCreate,
)
from app.schemas.category import CategoryRead
from app.utils.exceptions import ConflictError, NotFoundError

router = APIRouter(prefix="/admin", tags=["admin"])


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------


@router.get("/users", response_model=list[AdminUserRead])
def list_users(current_admin: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.created_at.desc())).all()


@router.patch("/users/{user_id}", response_model=AdminUserRead)
def update_user(
    user_id: uuid.UUID,
    payload: AdminUserUpdate,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if user is None:
        raise NotFoundError(detail="User not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


# ---------------------------------------------------------------------------
# Cases (metadata only — never expose another user's case description/facts here)
# ---------------------------------------------------------------------------


@router.get("/cases", response_model=list[AdminCaseRead])
def list_all_cases(current_admin: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    stmt = (
        select(Case)
        .options(selectinload(Case.owner), selectinload(Case.category), selectinload(Case.subcategory))
        .order_by(Case.created_at.desc())
    )
    cases = db.scalars(stmt).all()
    return [
        AdminCaseRead(
            id=c.id,
            title=c.title,
            status=c.status,
            urgency=c.urgency,
            category_name=c.category.name if c.category else None,
            subcategory_name=c.subcategory.name if c.subcategory else None,
            owner_email=c.owner.email,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in cases
    ]


# ---------------------------------------------------------------------------
# Category / subcategory management
# ---------------------------------------------------------------------------


@router.get("/categories", response_model=list[CategoryRead])
def list_categories_admin(current_admin: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    stmt = select(Category).options(selectinload(Category.subcategories)).order_by(Category.name)
    return db.scalars(stmt).all()


@router.post("/categories", response_model=CategoryRead, status_code=201)
def create_category(
    payload: CategoryCreate,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    if db.scalar(select(Category).where(Category.name == payload.name)):
        raise ConflictError(detail="A category with this name already exists")
    category = Category(**payload.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.patch("/categories/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    category = db.get(Category, category_id)
    if category is None:
        raise NotFoundError(detail="Category not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(category, field, value)
    db.commit()
    db.refresh(category)
    return category


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(
    category_id: int,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    category = db.get(Category, category_id)
    if category is None:
        raise NotFoundError(detail="Category not found")
    # Cases referencing this category keep their category_id as NULL-able FK —
    # deleting a category in use is allowed but leaves those cases unclassified
    # rather than blocking the delete; an admin doing this should know what
    # they're doing, and re-classification is one click away per case.
    db.delete(category)
    db.commit()
    return None


@router.post("/categories/{category_id}/subcategories", response_model=CategoryRead, status_code=201)
def create_subcategory(
    category_id: int,
    payload: SubcategoryCreate,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    category = db.get(Category, category_id)
    if category is None:
        raise NotFoundError(detail="Category not found")
    if db.scalar(
        select(Subcategory).where(Subcategory.category_id == category_id, Subcategory.name == payload.name)
    ):
        raise ConflictError(detail="A subcategory with this name already exists under this category")

    db.add(Subcategory(category_id=category_id, **payload.model_dump()))
    db.commit()
    db.refresh(category)
    return category


@router.delete("/subcategories/{subcategory_id}", status_code=204)
def delete_subcategory(
    subcategory_id: int,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    subcategory = db.get(Subcategory, subcategory_id)
    if subcategory is None:
        raise NotFoundError(detail="Subcategory not found")
    db.delete(subcategory)
    db.commit()
    return None


# ---------------------------------------------------------------------------
# Analytics
# ---------------------------------------------------------------------------


@router.get("/analytics", response_model=AnalyticsResponse)
def get_analytics(current_admin: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    total_users = db.scalar(select(func.count(User.id))) or 0
    total_cases = db.scalar(select(func.count(Case.id))) or 0

    status_rows = db.execute(select(Case.status, func.count(Case.id)).group_by(Case.status)).all()
    cases_by_status = {status: count for status, count in status_rows}

    category_rows = db.execute(
        select(Category.name, func.count(Case.id))
        .join(Case, Case.category_id == Category.id)
        .group_by(Category.name)
    ).all()
    cases_by_category = {name: count for name, count in category_rows}

    thirty_days_ago = date.today() - timedelta(days=30)
    cases_last_30_days = db.scalar(
        select(func.count(Case.id)).where(Case.created_at >= thirty_days_ago)
    ) or 0

    most_common_category = max(cases_by_category, key=cases_by_category.get) if cases_by_category else None

    return AnalyticsResponse(
        total_users=total_users,
        total_cases=total_cases,
        cases_by_status=cases_by_status,
        cases_by_category=cases_by_category,
        cases_last_30_days=cases_last_30_days,
        most_common_category=most_common_category,
    )

import uuid

from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.user import User
from app.utils.exceptions import ForbiddenError, NotFoundError


def get_owned_case_or_404(case_id: uuid.UUID, current_user: User, db: Session) -> Case:
    case = db.get(Case, case_id)
    if case is None:
        raise NotFoundError(detail="Case not found")
    if case.user_id != current_user.id and current_user.role != "admin":
        raise ForbiddenError(detail="You do not have access to this case")
    return case

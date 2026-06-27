# Import every model module here so that Base.metadata is fully populated
# before Alembic's autogenerate compares it against the database.
# Add new model imports to this file as new tables are introduced in later phases.

from app.db.base import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.category import Category, Subcategory  # noqa: F401
from app.models.case import Case  # noqa: F401
from app.models.case_fact import CaseFact  # noqa: F401
from app.models.agent_log import AgentLog  # noqa: F401
from app.models.document import Document  # noqa: F401
from app.models.document_analysis import DocumentAnalysis  # noqa: F401
from app.models.complaint_draft import ComplaintDraft  # noqa: F401
from app.models.case_task import CaseTask  # noqa: F401
from app.models.case_timeline import CaseTimeline  # noqa: F401

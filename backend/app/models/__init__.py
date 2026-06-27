# Importing every model here guarantees they're all registered on the shared
# SQLAlchemy registry before mapper configuration runs — regardless of which
# specific model module gets imported first elsewhere in the app.
# Without this, relationship() calls that reference another model by string
# name (e.g. relationship("Category")) can fail with InvalidRequestError if
# that model's module was never imported.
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

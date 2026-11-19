from datetime import datetime,timezone
from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base

def now():
    return datetime.now(timezone.utc)

class Workspace(Base):
    __tablename__="workspaces"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    repo:Mapped[str]=mapped_column(String(200),default="")
    # draft -> analysed -> approved
    status:Mapped[str]=mapped_column(String(20),default="draft")

    demo:Mapped[bool]=mapped_column(Boolean,default=False)
    # true when loaded from the offline demo data
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now())
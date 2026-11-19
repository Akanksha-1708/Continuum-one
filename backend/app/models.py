from datetime import datetime,timezone
from sqlalchemy import Boolean, DateTime, String, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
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
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    sources: Mapped[list["Source"]]=relationship(cascade="all,delete-orphan",back_populates="workspace")

class Source(Base):
    """One piece of evidence: an issue, pull request, commit or uploaded document."""
    __tablename__="sources"
    id:Mapped[int]=mapped_column(primary_key=True)
    workspace_id:Mapped[int]=mapped_column(ForeignKey("workspaces.id"))
    kind:Mapped[str]=mapped_column(String(12)) # issue | pr | commit | document
    ext_id:Mapped[str]=mapped_column(String(200))  # "41", short sha, or filename
    title:Mapped[str]=mapped_column(String(300))
    state:Mapped[str]=mapped_column(String(20),default="") # open,closed,merged
    url:Mapped[str]=mapped_column(String(500),default="")
    author:Mapped[str]=mapped_column(String(120),default="")
    assignee:Mapped[str]=mapped_column(String(120),default="")
    body:Mapped[str]=mapped_column(Text,default="")
    paths:Mapped[str]=mapped_column(Text,default="") # newline separated, commits only
    created_at:Mapped[datetime|None]=mapped_column(DateTime(timezone=True),nullable=True)
    updated_at:Mapped[datetime|None]=mapped_column(DateTime(timezone=True),nullable=True)
    workspace:Mapped[Workspace]=relationship(back_populates="sources")
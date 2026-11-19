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
    claims:Mapped[list["Claim"]]=relationship(cascade="all,delete-orphan",back_populates="workspace")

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

class Claim(Base):
    __tablename__="claims"
    id:Mapped[int]=mapped_column(primary_key=True)
    workspace_id:Mapped[int]=mapped_column(ForeignKey("workspaces.id"))
    section:Mapped[str]=mapped_column(String(30)) # state|decision|risks|actions
    text:Mapped[str]=mapped_column(String(500))
    # how well the evidence supports it: support|inferred|missing|conflict
    support:Mapped[str]=mapped_column(String(12))
    detail:Mapped[str]=mapped_column(Text,default="") # why: e.g. which sources disagree
    # reviewer decision: pending|accepted||rejected|conflict_kept
    review:Mapped[str]=mapped_column(String(14),default="pending")
    note:Mapped[str]=mapped_column(Text,default="")
    severity:Mapped[str]=mapped_column(String(8),default="") # high|medium|low(risks)
    origin:Mapped[str]=mapped_column(String(8),default="rules") # rules|ai
    workspace:Mapped[Workspace]=relationship(back_populates="claims")
    evidence:Mapped[list["Evidence"]]=relationship(cascade="all,delete-orphan",back_populates="claim")

class Evidence(Base):
    __tablename__="evidence"
    id:Mapped[int]=mapped_column(primary_key=True)
    claim_id:Mapped[int]=mapped_column(ForeignKey("claims.id"))
    source_id:Mapped[int]=mapped_column(ForeignKey("sources.id"))
    quote:Mapped[str]=mapped_column(Text,default="")
    claim:Mapped[Claim]=relationship(back_populates="evidence")
    
from datetime import datetime, timezone

from sqlalchemy import String, Boolean, Integer, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Digest(Base):
    __tablename__ = "digests"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    persona_id: Mapped[int] = mapped_column(Integer, ForeignKey("personas.id"), nullable=False)
    job_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("jobs.id"))
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    article_count: Mapped[int] = mapped_column(Integer, default=0)
    html_content: Mapped[str | None] = mapped_column(Text)
    text_content: Mapped[str | None] = mapped_column(Text)
    is_delivered: Mapped[bool] = mapped_column(Boolean, default=False)

    persona = relationship("Persona", back_populates="digests")
    sections = relationship("DigestSection", back_populates="digest", cascade="all, delete-orphan")


class DigestSection(Base):
    __tablename__ = "digest_sections"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    digest_id: Mapped[int] = mapped_column(Integer, ForeignKey("digests.id"), nullable=False)
    cluster_label: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    digest = relationship("Digest", back_populates="sections")
    articles = relationship("DigestArticle", back_populates="section", cascade="all, delete-orphan")


class DigestArticle(Base):
    __tablename__ = "digest_articles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    digest_section_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("digest_sections.id"), nullable=False
    )
    article_id: Mapped[int] = mapped_column(Integer, ForeignKey("articles.id"), nullable=False)

    section = relationship("DigestSection", back_populates="articles")

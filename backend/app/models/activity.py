
import uuid
from datetime import datetime, date

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Index, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ArticleView(Base):
    __tablename__ = "article_views"
    __table_args__ = (
        Index("article_views_user_viewed_at_idx", "user_id", "viewed_at"),
        Index("article_views_user_content_ref_idx", "user_id", "content_ref"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("profiles.id"), nullable=False)
    article_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("articles.id", ondelete="SET NULL"))
    content_ref: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    content_title: Mapped[str] = mapped_column(Text, nullable=False)
    content_category: Mapped[str | None] = mapped_column(Text)
    content_url: Mapped[str | None] = mapped_column(Text)
    viewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    read_duration: Mapped[int] = mapped_column(BigInteger, server_default="0", nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, server_default="false", nullable=False)

    user = relationship("Profile", back_populates="article_views")
    article = relationship("Article")


class SnippetView(Base):
    __tablename__ = "snippet_views"
    __table_args__ = (
        Index("snippet_views_user_viewed_at_idx", "user_id", "viewed_at"),
        Index("snippet_views_user_content_ref_idx", "user_id", "content_ref"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    snippet_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("snippets.id", ondelete="SET NULL"))
    content_ref: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    content_title: Mapped[str] = mapped_column(Text, nullable=False)
    content_category: Mapped[str | None] = mapped_column(Text)
    content_url: Mapped[str | None] = mapped_column(Text)
    viewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("Profile")
    snippet = relationship("Snippet")


class UserActivity(Base):
    __tablename__ = "user_activity"
    __table_args__ = (
        UniqueConstraint("user_id", "activity_date", name="user_activity_user_date_unique"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("profiles.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    activity_date: Mapped[date] = mapped_column(Date, nullable=False)
    articles_read: Mapped[int] = mapped_column(BigInteger, server_default="0", nullable=False)
    snippets_viewed: Mapped[int] = mapped_column(BigInteger, server_default="0", nullable=False)
    models_explored: Mapped[int] = mapped_column(BigInteger, server_default="0", nullable=False)
    total_read_time: Mapped[int] = mapped_column(BigInteger, server_default="0", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("Profile", back_populates="activities")


class SnippetGeneration(Base):
    __tablename__ = "snippet_generations"
    __table_args__ = (
        UniqueConstraint("generation_date", name="snippet_generations_date_unique"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    generation_date: Mapped[date] = mapped_column(Date, nullable=False)
    article_count: Mapped[int] = mapped_column(BigInteger, server_default="0", nullable=False)
    evergreen_count: Mapped[int] = mapped_column(BigInteger, server_default="0", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

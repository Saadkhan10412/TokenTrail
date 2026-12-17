"""Add durable article and snippet learning view history.

Revision ID: a14c08b91f72
Revises: 006c449c6a27
Create Date: 2026-12-17
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "a14c08b91f72"
down_revision: Union[str, Sequence[str], None] = "006c449c6a27"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("article_views", sa.Column("content_ref", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column("article_views", sa.Column("content_title", sa.Text(), nullable=True))
    op.add_column("article_views", sa.Column("content_category", sa.Text(), nullable=True))
    op.add_column("article_views", sa.Column("content_url", sa.Text(), nullable=True))
    op.execute(
        """
        UPDATE public.article_views AS view
        SET content_ref = view.article_id,
            content_title = COALESCE(article.title, 'Article'),
            content_category = category.name,
            content_url = article.original_url
        FROM public.articles AS article
        LEFT JOIN public.categories AS category ON category.id = article.category_id
        WHERE article.id = view.article_id
        """
    )
    op.execute("UPDATE public.article_views SET content_ref = article_id WHERE content_ref IS NULL")
    op.execute("UPDATE public.article_views SET content_title = 'Article' WHERE content_title IS NULL")
    op.alter_column("article_views", "content_ref", nullable=False)
    op.alter_column("article_views", "content_title", nullable=False)
    op.alter_column("article_views", "article_id", nullable=True)
    op.drop_constraint("article_views_article_id_fkey", "article_views", type_="foreignkey")
    op.create_foreign_key(
        "article_views_article_id_fkey", "article_views", "articles",
        ["article_id"], ["id"], ondelete="SET NULL"
    )
    op.create_index("article_views_user_viewed_at_idx", "article_views", ["user_id", "viewed_at"])
    op.create_index("article_views_user_content_ref_idx", "article_views", ["user_id", "content_ref"])

    op.create_table(
        "snippet_views",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("snippet_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("content_ref", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("content_title", sa.Text(), nullable=False),
        sa.Column("content_category", sa.Text(), nullable=True),
        sa.Column("content_url", sa.Text(), nullable=True),
        sa.Column("viewed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["snippet_id"], ["snippets.id"], name="snippet_views_snippet_id_fkey", ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["profiles.id"], name="snippet_views_user_id_fkey", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="snippet_views_pkey")
    )
    op.create_index("snippet_views_user_viewed_at_idx", "snippet_views", ["user_id", "viewed_at"])
    op.create_index("snippet_views_user_content_ref_idx", "snippet_views", ["user_id", "content_ref"])


def downgrade() -> None:
    op.drop_index("snippet_views_user_content_ref_idx", table_name="snippet_views")
    op.drop_index("snippet_views_user_viewed_at_idx", table_name="snippet_views")
    op.drop_table("snippet_views")
    op.drop_index("article_views_user_content_ref_idx", table_name="article_views")
    op.drop_index("article_views_user_viewed_at_idx", table_name="article_views")
    op.drop_constraint("article_views_article_id_fkey", "article_views", type_="foreignkey")
    op.create_foreign_key(
        "article_views_article_id_fkey", "article_views", "articles",
        ["article_id"], ["id"]
    )
    op.alter_column("article_views", "article_id", nullable=False)
    op.drop_column("article_views", "content_url")
    op.drop_column("article_views", "content_category")
    op.drop_column("article_views", "content_title")
    op.drop_column("article_views", "content_ref")

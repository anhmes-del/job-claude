"""initial schema

Revision ID: 20260101_0001
Revises:
Create Date: 2026-01-01 00:00:00
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "20260101_0001"
down_revision = None
branch_labels = None
depends_on = None

EMBED_DIM = 384


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "companies",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("kind", sa.String(64), nullable=False, server_default="developer"),
        sa.Column("country", sa.String(64)),
        sa.Column("website", sa.String(512)),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("hiring_signal", sa.Float, nullable=False, server_default="0"),
        sa.Column("financial_signal", sa.Float, nullable=False, server_default="0"),
        sa.Column("expansion_signal", sa.Float, nullable=False, server_default="0"),
        sa.Column("risk_signal", sa.Float, nullable=False, server_default="0"),
        sa.Column("pipeline_mw", sa.Float, nullable=False, server_default="0"),
        sa.Column("notes", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_companies_name", "companies", ["name"], unique=True)

    op.create_table(
        "evidence",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("source", sa.String(64), nullable=False, server_default="upload"),
        sa.Column("project", sa.String(255)),
        sa.Column("role", sa.String(255)),
        sa.Column("file_path", sa.String(1024)),
        sa.Column("mime_type", sa.String(128)),
        sa.Column("raw_text", sa.Text, nullable=False, server_default=""),
        sa.Column("summary", sa.Text, nullable=False, server_default=""),
        sa.Column("tags", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("meta", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.create_table(
        "evidence_chunks",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("evidence_id", sa.Integer, sa.ForeignKey("evidence.id", ondelete="CASCADE"), nullable=False),
        sa.Column("seq", sa.Integer, nullable=False, server_default="0"),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("embedding", Vector(EMBED_DIM)),
    )
    op.create_index("ix_evidence_chunks_evidence_id", "evidence_chunks", ["evidence_id"])
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_evidence_chunks_embedding_hnsw "
        "ON evidence_chunks USING hnsw (embedding vector_cosine_ops) "
        "WITH (m = 16, ef_construction = 64)"
    )

    op.create_table(
        "achievements",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("evidence_id", sa.Integer, sa.ForeignKey("evidence.id", ondelete="SET NULL")),
        sa.Column("category", sa.String(64), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("quantification", sa.String(255)),
        sa.Column("impact", sa.String(255)),
        sa.Column("skills", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("weight", sa.Float, nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_achievements_evidence_id", "achievements", ["evidence_id"])

    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("source", sa.String(64), nullable=False),
        sa.Column("external_id", sa.String(255), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("company_id", sa.Integer, sa.ForeignKey("companies.id", ondelete="SET NULL")),
        sa.Column("company_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("country", sa.String(64)),
        sa.Column("location", sa.String(255)),
        sa.Column("role_family", sa.String(64)),
        sa.Column("seniority", sa.String(64)),
        sa.Column("contract_type", sa.String(64)),
        sa.Column("remote", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("salary_min", sa.Float),
        sa.Column("salary_max", sa.Float),
        sa.Column("salary_currency", sa.String(8)),
        sa.Column("salary_period", sa.String(16)),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("requirements", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("responsibilities", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("keywords", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("url", sa.String(1024)),
        sa.Column("posted_at", sa.DateTime(timezone=True)),
        sa.Column("raw", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("source", "external_id", name="uq_jobs_source_extid"),
    )
    op.create_index("ix_jobs_source", "jobs", ["source"])
    op.create_index("ix_jobs_company_id", "jobs", ["company_id"])
    op.create_index("ix_jobs_country", "jobs", ["country"])
    op.create_index("ix_jobs_role_family", "jobs", ["role_family"])

    op.create_table(
        "fit_scores",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("job_id", sa.Integer, sa.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("score", sa.Float, nullable=False, server_default="0"),
        sa.Column("breakdown", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("explanation", sa.Text, nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_fit_scores_job_id", "fit_scores", ["job_id"])
    op.create_index("ix_fit_scores_user_id", "fit_scores", ["user_id"])

    op.create_table(
        "applications",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("job_id", sa.Integer, sa.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("stage", sa.String(32), nullable=False, server_default="lead"),
        sa.Column("notes", sa.Text, nullable=False, server_default=""),
        sa.Column("timeline", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("next_action", sa.String(500)),
        sa.Column("next_action_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_applications_user_id", "applications", ["user_id"])
    op.create_index("ix_applications_job_id", "applications", ["job_id"])

    op.create_table(
        "generated_documents",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("job_id", sa.Integer, sa.ForeignKey("jobs.id", ondelete="SET NULL")),
        sa.Column("kind", sa.String(32), nullable=False),
        sa.Column("title", sa.String(255), nullable=False, server_default=""),
        sa.Column("content_md", sa.Text, nullable=False, server_default=""),
        sa.Column("content_html", sa.Text, nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_generated_documents_user_id", "generated_documents", ["user_id"])
    op.create_index("ix_generated_documents_job_id", "generated_documents", ["job_id"])

    op.create_table(
        "salary_records",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("role_family", sa.String(64), nullable=False),
        sa.Column("seniority", sa.String(32), nullable=False),
        sa.Column("country", sa.String(64), nullable=False),
        sa.Column("currency", sa.String(8), nullable=False),
        sa.Column("period", sa.String(16), nullable=False, server_default="month"),
        sa.Column("p25", sa.Float, nullable=False),
        sa.Column("p50", sa.Float, nullable=False),
        sa.Column("p75", sa.Float, nullable=False),
        sa.Column("source", sa.String(255), nullable=False, server_default="internal"),
        sa.Column("sample_size", sa.Integer, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_salary_records_role_family", "salary_records", ["role_family"])
    op.create_index("ix_salary_records_seniority", "salary_records", ["seniority"])
    op.create_index("ix_salary_records_country", "salary_records", ["country"])

    op.create_table(
        "star_stories",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("evidence_id", sa.Integer, sa.ForeignKey("evidence.id", ondelete="SET NULL")),
        sa.Column("theme", sa.String(64), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("situation", sa.Text, nullable=False, server_default=""),
        sa.Column("task", sa.Text, nullable=False, server_default=""),
        sa.Column("action", sa.Text, nullable=False, server_default=""),
        sa.Column("result", sa.Text, nullable=False, server_default=""),
        sa.Column("keywords", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_star_stories_user_id", "star_stories", ["user_id"])
    op.create_index("ix_star_stories_evidence_id", "star_stories", ["evidence_id"])


def downgrade() -> None:
    for tbl in [
        "star_stories",
        "salary_records",
        "generated_documents",
        "applications",
        "fit_scores",
        "jobs",
        "achievements",
        "evidence_chunks",
        "evidence",
        "companies",
        "users",
    ]:
        op.drop_table(tbl)

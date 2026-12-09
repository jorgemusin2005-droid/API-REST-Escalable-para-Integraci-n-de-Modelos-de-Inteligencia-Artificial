"""Create the initial PostgreSQL schema."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None

TABLES = (
    "users", "projects", "documents", "analysis_jobs",
    "analysis_results", "analysis_categories",
)


def identifier() -> sa.Column:
    return sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True)


def reference(name: str, table: str, *, unique: bool = False) -> sa.Column:
    return sa.Column(name, postgresql.UUID(as_uuid=True),
                     sa.ForeignKey(f"{table}.id", ondelete="CASCADE"),
                     nullable=False, unique=unique)


def timestamp(name: str) -> sa.Column:
    return sa.Column(name, sa.DateTime(timezone=True), nullable=False,
                     server_default=sa.func.now())


def upgrade() -> None:
    op.create_table(
        "users", identifier(),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255)),
        sa.Column("role", sa.String(50), nullable=False, server_default="user"),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        timestamp("created_at"), timestamp("updated_at"),
    )
    op.create_table(
        "projects", identifier(), reference("user_id", "users"),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text()),
        timestamp("created_at"), timestamp("updated_at"),
    )
    op.create_table(
        "documents", identifier(), reference("project_id", "projects"),
        sa.Column("title", sa.String(255)),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("language", sa.String(10)),
        sa.Column("source", sa.String(100)),
        sa.Column("metadata", postgresql.JSONB()),
        timestamp("created_at"), timestamp("updated_at"),
    )
    op.create_table(
        "analysis_jobs", identifier(), reference("document_id", "documents"),
        reference("requested_by", "users"),
        sa.Column("status", sa.String(50), nullable=False, server_default="completed"),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("error_message", sa.Text()),
        timestamp("created_at"), timestamp("updated_at"),
    )
    op.create_table(
        "analysis_results", identifier(), reference("analysis_job_id", "analysis_jobs", unique=True),
        sa.Column("sentiment", sa.String(50), nullable=False),
        sa.Column("confidence", sa.Numeric(5, 4), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("raw_output", postgresql.JSONB(), nullable=False),
        timestamp("created_at"),
    )
    op.create_table(
        "analysis_categories", identifier(), reference("analysis_result_id", "analysis_results"),
        sa.Column("category", sa.String(100), nullable=False),
        sa.Column("score", sa.Numeric(5, 4), nullable=False),
    )

    op.create_index("ix_users_email", "users", ["email"], unique=True)
    for table, columns in (
        ("users", ("created_at",)),
        ("projects", ("user_id", "created_at")),
        ("documents", ("project_id", "created_at")),
        ("analysis_jobs", ("document_id", "status", "created_at")),
        ("analysis_results", ("sentiment", "confidence")),
        ("analysis_categories", ("category", "analysis_result_id")),
    ):
        for column in columns:
            name = f"ix_{table}_{'result_id' if column == 'analysis_result_id' else column}"
            op.create_index(name, table, [column])

    op.create_index("ix_documents_metadata", "documents", ["metadata"], postgresql_using="gin")
    op.create_index("ix_analysis_results_raw_output", "analysis_results",
                    ["raw_output"], postgresql_using="gin")


def downgrade() -> None:
    for table in reversed(TABLES):
        op.drop_table(table)

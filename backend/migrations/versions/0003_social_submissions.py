"""Create moderated social vacancy submissions."""
from alembic import op
import sqlalchemy as sa

revision = "0003_social_submissions"
down_revision = "0002_discovery"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "social_submissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("platform", sa.String(length=30), nullable=False, server_default="tiktok"),
        sa.Column("market", sa.String(length=40), nullable=False),
        sa.Column("post_url", sa.String(length=1500), nullable=False),
        sa.Column("job_title", sa.String(length=300), nullable=False, server_default=""),
        sa.Column("employer_name", sa.String(length=250), nullable=False, server_default=""),
        sa.Column("submitter_email", sa.String(length=320), nullable=True),
        sa.Column("context_notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("status", sa.String(length=30), nullable=False, server_default="pending"),
        sa.Column("review_notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("reviewed_by", sa.String(length=120), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("post_url", name="uq_social_submissions_post_url"),
    )
    op.create_index("ix_social_submissions_status", "social_submissions", ["status"])


def downgrade():
    op.drop_index("ix_social_submissions_status", table_name="social_submissions")
    op.drop_table("social_submissions")

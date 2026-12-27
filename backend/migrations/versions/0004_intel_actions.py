"""Add personal save and dismiss actions for vacancy radar."""
from alembic import op
import sqlalchemy as sa

revision = "0004_intel_actions"
down_revision = "0003_intel_preferences"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "intel_actions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("job_id", sa.Integer(), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("action", sa.String(length=20), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "job_id", name="uq_intel_action_user_job"),
    )
    op.create_index("ix_intel_actions_user_id", "intel_actions", ["user_id"])
    op.create_index("ix_intel_actions_job_id", "intel_actions", ["job_id"])


def downgrade():
    op.drop_index("ix_intel_actions_job_id", table_name="intel_actions")
    op.drop_index("ix_intel_actions_user_id", table_name="intel_actions")
    op.drop_table("intel_actions")

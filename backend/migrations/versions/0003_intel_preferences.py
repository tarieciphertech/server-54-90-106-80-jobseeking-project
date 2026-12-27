"""Create per-user private vacancy radar preferences."""
from alembic import op
import sqlalchemy as sa

revision = "0003_intel_preferences"
down_revision = "0002_discovery"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "intel_preferences",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("markets", sa.JSON(), nullable=False),
        sa.Column("categories", sa.JSON(), nullable=False),
        sa.Column("keywords", sa.Text(), nullable=False, server_default=""),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", name="uq_intel_preferences_user"),
    )
    op.create_index("ix_intel_preferences_user_id", "intel_preferences", ["user_id"])


def downgrade():
    op.drop_index("ix_intel_preferences_user_id", table_name="intel_preferences")
    op.drop_table("intel_preferences")

"""Add market and platform metadata to discovery sources."""
from alembic import op
import sqlalchemy as sa

revision = "0002_discovery"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    existing = {column["name"] for column in sa.inspect(bind).get_columns("sources")}
    if "platform" not in existing:
        op.add_column("sources", sa.Column("platform", sa.String(length=40), nullable=False, server_default="website"))
    if "market" not in existing:
        op.add_column("sources", sa.Column("market", sa.String(length=40), nullable=False, server_default="Zimbabwe"))
    if "search_terms" not in existing:
        op.add_column("sources", sa.Column("search_terms", sa.Text(), nullable=False, server_default=""))


def downgrade():
    bind = op.get_bind()
    existing = {column["name"] for column in sa.inspect(bind).get_columns("sources")}
    if "search_terms" in existing:
        op.drop_column("sources", "search_terms")
    if "market" in existing:
        op.drop_column("sources", "market")
    if "platform" in existing:
        op.drop_column("sources", "platform")

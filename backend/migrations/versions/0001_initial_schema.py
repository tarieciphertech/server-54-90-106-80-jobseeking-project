"""Create initial Cypher Jobs schema."""
from alembic import op
from app.models import Base

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # These tables are introduced by later revisions. Excluding them here keeps
    # fresh installs and upgrades of existing databases on the same migration path.
    later_tables = {"intel_preferences", "intel_actions"}
    tables = [table for table in Base.metadata.sorted_tables if table.name not in later_tables]
    Base.metadata.create_all(bind=op.get_bind(), tables=tables)


def downgrade():
    Base.metadata.drop_all(bind=op.get_bind())

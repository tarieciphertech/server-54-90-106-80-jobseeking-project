"""Add market and platform metadata to discovery sources."""
from alembic import op
import sqlalchemy as sa
revision="0002_discovery"
down_revision="0001_initial"
branch_labels=None
depends_on=None

def upgrade():
    op.add_column("sources",sa.Column("platform",sa.String(length=40),nullable=False,server_default="website"))
    op.add_column("sources",sa.Column("market",sa.String(length=40),nullable=False,server_default="Zimbabwe"))
    op.add_column("sources",sa.Column("search_terms",sa.Text(),nullable=False,server_default=""))

def downgrade():
    op.drop_column("sources","search_terms")
    op.drop_column("sources","market")
    op.drop_column("sources","platform")

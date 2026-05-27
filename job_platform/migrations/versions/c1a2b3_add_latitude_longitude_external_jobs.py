"""Add latitude and longitude to external_jobs

Revision ID: c1a2b3_add_lat_lon
Revises: b255d2e83cbb
Create Date: 2026-02-22 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c1a2b3_add_lat_lon'
down_revision = 'b255d2e83cbb'
branch_labels = None
depends_on = None


def upgrade():
    # Add latitude and longitude columns to external_jobs
    op.add_column('external_jobs', sa.Column('latitude', sa.Float(), nullable=True))
    op.add_column('external_jobs', sa.Column('longitude', sa.Float(), nullable=True))
    with op.batch_alter_table('external_jobs', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_external_jobs_latitude'), ['latitude'], unique=False)
        batch_op.create_index(batch_op.f('ix_external_jobs_longitude'), ['longitude'], unique=False)


def downgrade():
    # Remove latitude and longitude columns
    with op.batch_alter_table('external_jobs', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_external_jobs_latitude'))
        batch_op.drop_index(batch_op.f('ix_external_jobs_longitude'))
    op.drop_column('external_jobs', 'latitude')
    op.drop_column('external_jobs', 'longitude')

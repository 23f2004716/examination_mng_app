
"""Add remarks to evaluation

Revision ID: 81382d1718d9
Revises: 91e58dc18504
"""

from alembic import op
import sqlalchemy as sa


revision = '81382d1718d9'
down_revision = '91e58dc18504'
branch_labels = None
depends_on = None


def upgrade():
    # Check whether remarks already exists.
    connection = op.get_bind()

    columns = {
        column['name']
        for column in sa.inspect(connection).get_columns('evaluations')
    }

    if 'remarks' not in columns:
        op.add_column(
            'evaluations',
            sa.Column('remarks', sa.Text(), nullable=True)
        )


def downgrade():
    connection = op.get_bind()

    columns = {
        column['name']
        for column in sa.inspect(connection).get_columns('evaluations')
    }

    if 'remarks' in columns:
        op.drop_column('evaluations', 'remarks')

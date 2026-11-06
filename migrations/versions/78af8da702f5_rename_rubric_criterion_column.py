"""Rename rubric criterion column

Revision ID: 78af8da702f5
Revises: 81382d1718d9
Create Date: 2026-11-06 16:41:39.800712

"""
revision = '78af8da702f5'
down_revision = '81382d1718d9'
branch_labels = None
depends_on = None

from alembic import op
import sqlalchemy as sa


def upgrade():
    connection = op.get_bind()

    columns = {
        column["name"]: column
        for column in sa.inspect(connection).get_columns("rubrics")
    }

    if "criterion_name" in columns and "criterion" not in columns:
        old_column = columns["criterion_name"]

        with op.batch_alter_table("rubrics") as batch_op:
            batch_op.alter_column(
                "criterion_name",
                new_column_name="criterion",
                existing_type=old_column["type"],
                existing_nullable=old_column["nullable"]
            )

    elif "criterion" not in columns:
        raise RuntimeError(
            "Neither criterion_name nor criterion exists in rubrics table."
        )


def downgrade():
    connection = op.get_bind()

    columns = {
        column["name"]: column
        for column in sa.inspect(connection).get_columns("rubrics")
    }

    if "criterion" in columns and "criterion_name" not in columns:
        old_column = columns["criterion"]

        with op.batch_alter_table("rubrics") as batch_op:
            batch_op.alter_column(
                "criterion",
                new_column_name="criterion_name",
                existing_type=old_column["type"],
                existing_nullable=old_column["nullable"]
            )

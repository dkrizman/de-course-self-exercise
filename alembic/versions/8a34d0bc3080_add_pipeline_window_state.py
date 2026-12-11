"""add pipeline window state

Revision ID: 8a34d0bc3080
Revises: d067210906e6
Create Date: 2026-12-11 14:14:05.985714

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8a34d0bc3080'
down_revision: Union[str, Sequence[str], None] = 'd067210906e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pipeline_window_state",
        sa.Column("pipeline_name", sa.Text(), nullable=False),
        sa.Column("window", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("pipeline_name", "window"),
        schema="pipeline",
    )

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table(
        "pipeline_window_state",
        schema="pipeline",
    )

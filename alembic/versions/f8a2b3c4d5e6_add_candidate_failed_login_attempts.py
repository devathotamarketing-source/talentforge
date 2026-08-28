"""add candidate failed_login_attempts column

Revision ID: f8a2b3c4d5e6
Revises: 3621e8c21cad
Create Date: 2026-06-11

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "f8a2b3c4d5e6"
down_revision: Union[str, Sequence[str], None] = "3621e8c21cad"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "talentforge_candidate_users",
        sa.Column("failed_login_attempts", sa.Integer(), server_default="0", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("talentforge_candidate_users", "failed_login_attempts")

"""rename_airflow_to_talentforge

Revision ID: bc7c90183c3c
Revises: 
Create Date: 2026-06-04 18:19:09.550340

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bc7c90183c3c'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    res = conn.execute(sa.text("SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename LIKE 'airflow_%'"))
    for row in res.fetchall():
        old_name = row[0]
        new_name = old_name.replace("airflow_", "talentforge_", 1)
        op.rename_table(old_name, new_name)


def downgrade() -> None:
    """Downgrade schema."""
    pass

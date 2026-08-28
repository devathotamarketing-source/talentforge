"""add_org_mfa_policy

Revision ID: d1e4c7a2b3f4
Revises: 2929d1b11811
Create Date: 2026-06-30 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'd1e4c7a2b3f4'
down_revision: Union[str, Sequence[str], None] = '2929d1b11811'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('talentforge_organisations', sa.Column('mfa_policy', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False))


def downgrade() -> None:
    op.drop_column('talentforge_organisations', 'mfa_policy')

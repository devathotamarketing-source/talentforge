"""remove_fk_from_user_sessions

Revision ID: f1a2b3c4d5e6
Revises: 02637ad76717
Create Date: 2026-08-27 20:38:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'f1a2b3c4d5e6'
down_revision: Union[str, Sequence[str], None] = '02637ad76717'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Drop foreign key constraint on user_id so CandidateUser IDs can also be recorded in sessions
    op.drop_constraint('talentforge_user_sessions_user_id_fkey', 'talentforge_user_sessions', type_='foreignkey')


def downgrade() -> None:
    op.create_foreign_key(
        'talentforge_user_sessions_user_id_fkey',
        'talentforge_user_sessions',
        'talentforge_users',
        ['user_id'],
        ['id'],
        ondelete='SET NULL'
    )

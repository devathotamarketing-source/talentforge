"""add public_view to jd status (fix)

Revision ID: b1b2b3c4d5e6
Revises: 25973dd5197e
Create Date: 2026-06-23 15:15:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b1b2b3c4d5e6'
down_revision: Union[str, Sequence[str], None] = '25973dd5197e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema: replace check_jd_status to include public_view."""
    # Drop existing constraint and recreate including public_view
    op.drop_constraint("check_jd_status", "talentforge_job_descriptions", type_="check")
    op.create_check_constraint(
        "check_jd_status",
        "talentforge_job_descriptions",
        "status IN ('draft','final','in_review','approved','public_view','declined','pushed_to_csod','push_to_csod','archive')",
    )


def downgrade() -> None:
    """Downgrade schema: restore previous constraint without public_view."""
    op.drop_constraint("check_jd_status", "talentforge_job_descriptions", type_="check")
    op.create_check_constraint(
        "check_jd_status",
        "talentforge_job_descriptions",
        "status IN ('draft','final','in_review','approved','declined','pushed_to_csod','push_to_csod','archive')",
    )

"""archive__status

Revision ID: feecf04e93fd
Revises: ea6aaa83cee6
Create Date: 2026-06-05 16:17:44.893840

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'feecf04e93fd'
down_revision: Union[str, Sequence[str], None] = 'ea6aaa83cee6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_ALLOWED_STATUSES = (
    "'draft','final','in_review','approved','declined',"
    "'pushed_to_csod','push_to_csod','archive'"
)
_PREVIOUS_STATUSES = (
    "'draft','final','in_review','approved','declined',"
    "'pushed_to_csod','push_to_csod'"
)


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint("check_jd_status", "talentforge_job_descriptions", type_="check")
    op.create_check_constraint(
        "check_jd_status",
        "talentforge_job_descriptions",
        f"status IN ({_ALLOWED_STATUSES})",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("check_jd_status", "talentforge_job_descriptions", type_="check")
    op.create_check_constraint(
        "check_jd_status",
        "talentforge_job_descriptions",
        f"status IN ({_PREVIOUS_STATUSES})",
    )

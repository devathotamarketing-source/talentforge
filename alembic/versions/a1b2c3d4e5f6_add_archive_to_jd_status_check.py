"""add archive to jd status check constraint

Revision ID: a1b2c3d4e5f6
Revises: 004fa6eb797b
Create Date: 2026-06-08 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "004fa6eb797b"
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
    op.drop_constraint("check_jd_status", "talentforge_job_descriptions", type_="check")
    op.create_check_constraint(
        "check_jd_status",
        "talentforge_job_descriptions",
        f"status IN ({_ALLOWED_STATUSES})",
    )


def downgrade() -> None:
    op.drop_constraint("check_jd_status", "talentforge_job_descriptions", type_="check")
    op.create_check_constraint(
        "check_jd_status",
        "talentforge_job_descriptions",
        f"status IN ({_PREVIOUS_STATUSES})",
    )

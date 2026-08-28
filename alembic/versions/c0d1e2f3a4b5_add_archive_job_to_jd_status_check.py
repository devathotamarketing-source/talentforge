"""add archive_job to jd status check constraint

Revision ID: c0d1e2f3a4b5
Revises: a1b2c3d4e5f6
Create Date: 2026-07-06 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


revision: str = "c0d1e2f3a4b5"
down_revision: Union[str, Sequence[str], None] = "b77c0457ad43"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_ALLOWED_STATUSES = (
    "'draft','final','in_review','approved','declined',"
    "'pushed_to_csod','push_to_csod','archive','archive_job'"
)
_PREVIOUS_STATUSES = (
    "'draft','final','in_review','approved','declined',"
    "'pushed_to_csod','push_to_csod','archive'"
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

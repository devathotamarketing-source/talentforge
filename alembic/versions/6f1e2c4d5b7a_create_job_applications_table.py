"""create job applications table

Revision ID: 6f1e2c4d5b7a
Revises: 472b9c279594
Create Date: 2026-06-24 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '6f1e2c4d5b7a'
down_revision: Union[str, Sequence[str], None] = '472b9c279594'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'talentforge_job_applications',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column('org_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('public_jd_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('original_jd_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('applicant_name', sa.Text(), nullable=False),
        sa.Column('applicant_email', sa.String(length=255), nullable=False),
        sa.Column('applicant_phone', sa.String(length=50), nullable=True),
        sa.Column('source', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False, server_default=sa.text("'applied'")),
        sa.Column('interview_stage', sa.String(length=100), nullable=True),
        sa.Column('comments', sa.Text(), nullable=True),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['org_id'], ['talentforge_organisations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['public_jd_id'], ['talentforge_job_descriptions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['original_jd_id'], ['talentforge_job_descriptions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_job_applications_org', 'talentforge_job_applications', ['org_id'], unique=False)
    op.create_index('idx_job_applications_public_jd', 'talentforge_job_applications', ['public_jd_id'], unique=False)
    op.create_index('idx_job_applications_original_jd', 'talentforge_job_applications', ['original_jd_id'], unique=False)
    op.create_index('idx_job_applications_status', 'talentforge_job_applications', ['status'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('idx_job_applications_status', table_name='talentforge_job_applications')
    op.drop_index('idx_job_applications_original_jd', table_name='talentforge_job_applications')
    op.drop_index('idx_job_applications_public_jd', table_name='talentforge_job_applications')
    op.drop_index('idx_job_applications_org', table_name='talentforge_job_applications')
    op.drop_table('talentforge_job_applications')

"""add_org_template_jds

Revision ID: 02637ad76717
Revises: 9cb79cc14595
Create Date: 2026-07-30 20:30:15.227842

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '02637ad76717'
down_revision: Union[str, Sequence[str], None] = '9cb79cc14595'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create the prepared custom templates JDs table
    op.create_table(
        'talentforge_org_template_jds',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('org_template_id', sa.UUID(), nullable=False),
        sa.Column('title', sa.Text(), nullable=False),
        sa.Column('department', sa.Text(), nullable=True),
        sa.Column('location', sa.Text(), nullable=True),
        sa.Column('employment_type', sa.Text(), nullable=True),
        sa.Column('salary_range', sa.Text(), nullable=True),
        sa.Column('key_skills', sa.Text(), nullable=True),
        sa.Column('banner_image_url', sa.Text(), nullable=True),
        sa.Column('design_config', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('sections_content', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('org_id', sa.UUID(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['org_template_id'], ['talentforge_org_templates.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['org_id'], ['talentforge_organisations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['created_by'], ['talentforge_users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_org_template_jds_template', 'talentforge_org_template_jds', ['org_template_id'], unique=False)
    op.create_index('idx_org_template_jds_org', 'talentforge_org_template_jds', ['org_id'], unique=False)
    op.create_index('idx_org_template_jds_creator', 'talentforge_org_template_jds', ['created_by'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_org_template_jds_creator', table_name='talentforge_org_template_jds')
    op.drop_index('idx_org_template_jds_org', table_name='talentforge_org_template_jds')
    op.drop_index('idx_org_template_jds_template', table_name='talentforge_org_template_jds')
    op.drop_table('talentforge_org_template_jds')

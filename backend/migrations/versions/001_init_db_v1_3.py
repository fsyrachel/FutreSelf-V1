"""init database v1.3

Revision ID: 001_init_db_v1_3
Revises: 
Create Date: 2024-11-09 12:00:00.000000

DB Schema v1.3: 新问卷架构
- current_profiles: 4个独立JSONB字段
- future_profiles: 3个原始字段 + profile_description
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_init_db_v1_3'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 启用 pgvector 扩展
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    
    # 表1: users
    op.create_table('users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('status', sa.String(), nullable=False, server_default='ONBOARDING'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_users_status', 'users', ['status'])
    
    # 表2: current_profiles (v1.3 重构)
    op.create_table('current_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('demo_data', postgresql.JSONB(astext_type=sa.Text()), nullable=False, comment='基本信息'),
        sa.Column('vals_data', postgresql.JSONB(astext_type=sa.Text()), nullable=False, comment='价值观 PVQ-10'),
        sa.Column('bfi_data', postgresql.JSONB(astext_type=sa.Text()), nullable=False, comment='人格特质 BFI-10'),
        sa.Column('story_data', postgresql.JSONB(astext_type=sa.Text()), nullable=False, comment='生命故事 3个开放问题'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('idx_current_profiles_user_id', 'current_profiles', ['user_id'])
    
    # 表3: future_profiles (v1.3 重构)
    op.create_table('future_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('profile_name', sa.Text(), nullable=False, comment='人设名称'),
        sa.Column('future_values', sa.Text(), nullable=False, comment='F2.2 价值观'),
        sa.Column('future_vision', sa.Text(), nullable=False, comment='F2.2 愿景'),
        sa.Column('future_obstacles', sa.Text(), nullable=False, comment='F2.2 障碍'),
        sa.Column('profile_description', sa.Text(), nullable=False, comment='V1妥协: API同步拼接产物'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_future_profiles_user_id', 'future_profiles', ['user_id'])
    
    # 表4: letters
    op.create_table('letters',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('content', sa.Text(), nullable=False, comment='信件原文'),
        sa.Column('status', sa.String(), nullable=False, server_default='PENDING', comment='PENDING, REPLIES_READY'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_letters_user_id', 'letters', ['user_id'])
    op.create_index('idx_letters_status', 'letters', ['status'])
    
    # 表5: letter_replies
    op.create_table('letter_replies',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('letter_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('future_profile_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('content', sa.Text(), nullable=False, comment='AI回信原文'),
        sa.Column('chat_status', sa.String(), nullable=False, server_default='NOT_STARTED', comment='NOT_STARTED, COMPLETED'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['letter_id'], ['letters.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['future_profile_id'], ['future_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_letter_replies_letter_id', 'letter_replies', ['letter_id'])
    op.create_index('idx_letter_replies_future_profile_id', 'letter_replies', ['future_profile_id'])
    op.create_index('idx_letter_replies_chat_status', 'letter_replies', ['chat_status'])
    
    # 表6: chat_messages
    op.create_table('chat_messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('future_profile_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('sender', sa.String(), nullable=False, comment='USER, AGENT'),
        sa.Column('content', sa.Text(), nullable=False, comment='聊天原文'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['future_profile_id'], ['future_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_chat_messages_future_profile_id', 'chat_messages', ['future_profile_id'])
    op.create_index('idx_chat_messages_user_id', 'chat_messages', ['user_id'])
    op.create_index('idx_chat_messages_created_at', 'chat_messages', ['created_at'])
    
    # 表7: reports
    op.create_table('reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('content', sa.Text(), nullable=True, comment='WOOP报告JSON'),
        sa.Column('status', sa.String(), nullable=False, server_default='GENERATING', comment='GENERATING, READY'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_reports_user_id', 'reports', ['user_id'])
    op.create_index('idx_reports_status', 'reports', ['status'])
    
    # 表8: vector_memory (pgvector)
    op.create_table('vector_memory',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('future_profile_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('doc_type', sa.String(), nullable=False, comment='FUTURE_PROFILE, LETTER_CHUNK'),
        sa.Column('text_chunk', sa.Text(), nullable=False, comment='向量化的文本块'),
        sa.Column('embedding', postgresql.ARRAY(sa.Float()), nullable=False, comment='pgvector 768维'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['future_profile_id'], ['future_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_vector_memory_user_id', 'vector_memory', ['user_id'])
    op.create_index('idx_vector_memory_future_profile_id', 'vector_memory', ['future_profile_id'])
    op.create_index('idx_vector_memory_doc_type', 'vector_memory', ['doc_type'])
    
    # pgvector 索引 (注意：需要在数据插入后创建)
    # op.execute('CREATE INDEX idx_vector_memory_embedding ON vector_memory USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)')


def downgrade() -> None:
    op.drop_table('vector_memory')
    op.drop_table('reports')
    op.drop_table('chat_messages')
    op.drop_table('letter_replies')
    op.drop_table('letters')
    op.drop_table('future_profiles')
    op.drop_table('current_profiles')
    op.drop_table('users')
    op.execute('DROP EXTENSION IF EXISTS vector')


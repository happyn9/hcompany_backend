"""partner offer: one free module for a limited time, extra modules paid (admin decides)

Revision ID: a7d3e5f9b2c1
Revises: c6e3d4f5a7b8
Create Date: 2026-12-16 21:00:00.000000

"""
from typing import Sequence, Union

import os
import sys

import sqlalchemy as sa
import sqlmodel
from alembic import op

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _safe import add_col  # noqa: E402

revision: str = 'a7d3e5f9b2c1'
down_revision: Union[str, None] = 'c6e3d4f5a7b8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Les modules déjà activés avant cette offre passent en « legacy » : rien n'est coupé,
    # pas d'échéance ; l'admin les voit dans sa liste et décide de la suite.
    created = add_col('partnermodule', sa.Column('billing', sqlmodel.sql.sqltypes.AutoString(), nullable=False, server_default='legacy'))
    add_col('partnermodule', sa.Column('paid_until', sa.DateTime(), nullable=True))
    add_col('partnermodule', sa.Column('requested_at', sa.DateTime(), nullable=True))
    add_col('partnermodule', sa.Column('reference', sqlmodel.sql.sqltypes.AutoString(), nullable=False, server_default=''))
    if created:
        op.execute("UPDATE partnermodule SET billing = 'legacy'")


def downgrade() -> None:
    with op.batch_alter_table('partnermodule', schema=None) as batch_op:
        for col in ('reference', 'requested_at', 'paid_until', 'billing'):
            batch_op.drop_column(col)

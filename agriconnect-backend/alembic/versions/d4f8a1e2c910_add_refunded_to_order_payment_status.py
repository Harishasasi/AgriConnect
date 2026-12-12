"""add_refunded_to_order_payment_status

Revision ID: d4f8a1e2c910
Revises: c02bc641b7a9
Create Date: 2026-12-12 03:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "d4f8a1e2c910"
down_revision: Union[str, None] = "c02bc641b7a9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_OLD_ENUM = sa.Enum("PENDING", "SUCCESS", "FAILED", name="payment_status_enum")
_NEW_ENUM = sa.Enum("PENDING", "SUCCESS", "FAILED", "REFUNDED", name="payment_status_enum")


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        with op.get_context().autocommit_block():
            op.execute("ALTER TYPE payment_status_enum ADD VALUE IF NOT EXISTS 'REFUNDED'")
    else:
        with op.batch_alter_table("orders") as batch_op:
            batch_op.alter_column(
                "payment_status",
                existing_type=_OLD_ENUM,
                type_=_NEW_ENUM,
                existing_nullable=False,
            )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("ALTER TABLE orders ALTER COLUMN payment_status TYPE VARCHAR(16)")
        op.execute("DROP TYPE payment_status_enum")
        _OLD_ENUM.create(bind, checkfirst=False)
        op.execute(
            "ALTER TABLE orders ALTER COLUMN payment_status TYPE payment_status_enum "
            "USING payment_status::payment_status_enum"
        )
    else:
        with op.batch_alter_table("orders") as batch_op:
            batch_op.alter_column(
                "payment_status",
                existing_type=_NEW_ENUM,
                type_=_OLD_ENUM,
                existing_nullable=False,
            )

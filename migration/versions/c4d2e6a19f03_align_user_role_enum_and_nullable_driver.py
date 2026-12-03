"""Align user role enum and make unassigned drivers nullable.

Revision ID: c4d2e6a19f03
Revises: 534a5ce769fc
Create Date: 2026-12-01 13:15:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c4d2e6a19f03"
down_revision: str | None = "534a5ce769fc"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TYPE userrole RENAME TO userrole_legacy")
    op.execute("CREATE TYPE userrole AS ENUM ('customer', 'driver', 'dispatcher')")
    op.execute(
        "ALTER TABLE users ALTER COLUMN role TYPE userrole "
        "USING lower(role::text)::userrole"
    )
    op.execute("DROP TYPE userrole_legacy")
    op.alter_column(
        "orders",
        "driver_id",
        existing_type=sa.UUID(),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "orders",
        "driver_id",
        existing_type=sa.UUID(),
        nullable=False,
    )
    op.execute("ALTER TYPE userrole RENAME TO userrole_legacy")
    op.execute("CREATE TYPE userrole AS ENUM ('CUSTOMER', 'DRIVER', 'DISPATCHER')")
    op.execute(
        "ALTER TABLE users ALTER COLUMN role TYPE userrole "
        "USING upper(role::text)::userrole"
    )
    op.execute("DROP TYPE userrole_legacy")

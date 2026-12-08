"""Harden audit foreign keys and remove redundant index."""

from typing import Sequence, Union

from alembic import op

revision: str = "0002_harden_audit_fks"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("artworks_product_id_fkey", "artworks", type_="foreignkey")
    op.create_foreign_key(
        "artworks_product_id_fkey", "artworks", "products", ["product_id"], ["id"], ondelete="RESTRICT"
    )
    op.drop_constraint("status_logs_artwork_id_fkey", "status_logs", type_="foreignkey")
    op.create_foreign_key(
        "status_logs_artwork_id_fkey", "status_logs", "artworks", ["artwork_id"], ["id"], ondelete="RESTRICT"
    )
    op.drop_index("ix_artwork_versions_artwork_id_version_number", table_name="artwork_versions")


def downgrade() -> None:
    op.create_index(
        "ix_artwork_versions_artwork_id_version_number", "artwork_versions", ["artwork_id", "version_number"]
    )
    op.drop_constraint("status_logs_artwork_id_fkey", "status_logs", type_="foreignkey")
    op.create_foreign_key(
        "status_logs_artwork_id_fkey", "status_logs", "artworks", ["artwork_id"], ["id"], ondelete="CASCADE"
    )
    op.drop_constraint("artworks_product_id_fkey", "artworks", type_="foreignkey")
    op.create_foreign_key(
        "artworks_product_id_fkey", "artworks", "products", ["product_id"], ["id"], ondelete="CASCADE"
    )

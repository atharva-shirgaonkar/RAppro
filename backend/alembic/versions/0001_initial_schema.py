"""Initial schema."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", sa.Enum("admin", "india_ra", "latam_ra", "africa_ra", name="user_role"), nullable=False),
        sa.Column("timezone", sa.String(length=64), server_default="UTC", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "products",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_table(
        "artworks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("artwork_type", sa.Enum("carton", "leaflet", "label", "other", name="artwork_type"), nullable=False),
        sa.Column("target_market", sa.String(length=120), nullable=False),
        sa.Column("language", sa.String(length=100), nullable=False),
        sa.Column(
            "status",
            sa.Enum("draft", "india_ra_review", "regional_ra_approved", "print_ready", name="artwork_status"),
            server_default="draft",
            nullable=False,
        ),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_artworks_product_id", "artworks", ["product_id"])
    op.create_index("ix_artworks_created_by", "artworks", ["created_by"])
    op.create_table(
        "artwork_versions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("artwork_id", sa.Uuid(), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("file_key", sa.String(length=1024), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=120), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("page_count", sa.Integer(), nullable=True),
        sa.Column("uploaded_by", sa.Uuid(), nullable=False),
        sa.Column("change_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("version_number >= 1", name="ck_artwork_versions_version_number_positive"),
        sa.ForeignKeyConstraint(["artwork_id"], ["artworks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["uploaded_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("artwork_id", "version_number", name="uq_artwork_version_number"),
    )
    op.create_index("ix_artwork_versions_artwork_id_version_number", "artwork_versions", ["artwork_id", "version_number"])
    op.create_index("ix_artwork_versions_uploaded_by", "artwork_versions", ["uploaded_by"])
    op.create_table(
        "annotations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("version_id", sa.Uuid(), nullable=False),
        sa.Column("page_number", sa.Integer(), server_default="1", nullable=False),
        sa.Column("x_percent", sa.Float(), nullable=False),
        sa.Column("y_percent", sa.Float(), nullable=False),
        sa.Column("pin_number", sa.Integer(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("status", sa.Enum("open", "resolved", name="annotation_status"), server_default="open", nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("resolved_by", sa.Uuid(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("page_number >= 1", name="ck_annotations_page_number_positive"),
        sa.CheckConstraint("x_percent BETWEEN 0 AND 100", name="ck_annotations_x_percent_range"),
        sa.CheckConstraint("y_percent BETWEEN 0 AND 100", name="ck_annotations_y_percent_range"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["resolved_by"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["version_id"], ["artwork_versions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("version_id", "pin_number", name="uq_annotations_version_pin_number"),
    )
    op.create_index("ix_annotations_created_by", "annotations", ["created_by"])
    op.create_index("ix_annotations_resolved_by", "annotations", ["resolved_by"])
    op.create_table(
        "annotation_replies",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("annotation_id", sa.Uuid(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["annotation_id"], ["annotations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_annotation_replies_annotation_id", "annotation_replies", ["annotation_id"])
    op.create_index("ix_annotation_replies_created_by", "annotation_replies", ["created_by"])
    op.create_table(
        "status_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("artwork_id", sa.Uuid(), nullable=False),
        sa.Column(
            "from_status",
            postgresql.ENUM("draft", "india_ra_review", "regional_ra_approved", "print_ready", name="artwork_status", create_type=False),
            nullable=True,
        ),
        sa.Column(
            "to_status",
            postgresql.ENUM("draft", "india_ra_review", "regional_ra_approved", "print_ready", name="artwork_status", create_type=False),
            nullable=False,
        ),
        sa.Column("changed_by", sa.Uuid(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["artwork_id"], ["artworks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["changed_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_status_logs_artwork_id", "status_logs", ["artwork_id"])
    op.create_index("ix_status_logs_changed_by", "status_logs", ["changed_by"])


def downgrade() -> None:
    op.drop_index("ix_status_logs_changed_by", table_name="status_logs")
    op.drop_index("ix_status_logs_artwork_id", table_name="status_logs")
    op.drop_table("status_logs")
    op.drop_index("ix_annotation_replies_created_by", table_name="annotation_replies")
    op.drop_index("ix_annotation_replies_annotation_id", table_name="annotation_replies")
    op.drop_table("annotation_replies")
    op.drop_index("ix_annotations_resolved_by", table_name="annotations")
    op.drop_index("ix_annotations_created_by", table_name="annotations")
    op.drop_table("annotations")
    op.drop_index("ix_artwork_versions_uploaded_by", table_name="artwork_versions")
    op.drop_index("ix_artwork_versions_artwork_id_version_number", table_name="artwork_versions")
    op.drop_table("artwork_versions")
    op.drop_index("ix_artworks_created_by", table_name="artworks")
    op.drop_index("ix_artworks_product_id", table_name="artworks")
    op.drop_table("artworks")
    op.drop_table("products")
    op.drop_table("users")

    bind = op.get_bind()
    for enum_name in ("annotation_status", "artwork_status", "artwork_type", "user_role"):
        sa.Enum(name=enum_name).drop(bind, checkfirst=True)

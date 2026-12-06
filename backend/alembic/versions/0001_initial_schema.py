        sa.ForeignKeyConstraint(["annotation_id"], ["annotations.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["created_by"], ["users.id"]), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_annotation_replies_annotation_id", "annotation_replies", ["annotation_id"]); op.create_index("ix_annotation_replies_created_by", "annotation_replies", ["created_by"])
    op.create_table("status_logs", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("artwork_id", sa.Uuid(), nullable=False),
        sa.Column("from_status", postgresql.ENUM("draft", "india_ra_review", "regional_ra_approved", "print_ready", name="artwork_status", create_type=False), nullable=True),
        sa.Column("to_status", postgresql.ENUM("draft", "india_ra_review", "regional_ra_approved", "print_ready", name="artwork_status", create_type=False), nullable=False), sa.Column("changed_by", sa.Uuid(), nullable=False), sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["artwork_id"], ["artworks.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["changed_by"], ["users.id"]), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_status_logs_artwork_id", "status_logs", ["artwork_id"]); op.create_index("ix_status_logs_changed_by", "status_logs", ["changed_by"])


def downgrade() -> None:
    op.drop_index("ix_status_logs_changed_by", table_name="status_logs"); op.drop_index("ix_status_logs_artwork_id", table_name="status_logs"); op.drop_table("status_logs")
    op.drop_index("ix_annotation_replies_created_by", table_name="annotation_replies"); op.drop_index("ix_annotation_replies_annotation_id", table_name="annotation_replies"); op.drop_table("annotation_replies")
    op.drop_index("ix_annotations_resolved_by", table_name="annotations"); op.drop_index("ix_annotations_created_by", table_name="annotations"); op.drop_index("ix_annotations_version_id_pin_number", table_name="annotations"); op.drop_index("ix_annotations_version_id", table_name="annotations"); op.drop_table("annotations")
    op.drop_index("ix_artwork_versions_uploaded_by", table_name="artwork_versions"); op.drop_index("ix_artwork_versions_artwork_id_version_number", table_name="artwork_versions"); op.drop_table("artwork_versions")
    op.drop_index("ix_artworks_created_by", table_name="artworks"); op.drop_index("ix_artworks_product_id", table_name="artworks"); op.drop_table("artworks")
    op.drop_table("products")
    op.drop_table("users")

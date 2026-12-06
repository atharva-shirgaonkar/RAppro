import uuid

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Index, Integer, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import TimestampMixin


class ArtworkVersion(TimestampMixin, Base):
    __tablename__ = "artwork_versions"
    __table_args__ = (
        UniqueConstraint("artwork_id", "version_number", name="uq_artwork_version_number"),
        CheckConstraint("version_number >= 1", name="ck_artwork_versions_version_number_positive"),
        Index("ix_artwork_versions_artwork_id_version_number", "artwork_id", "version_number"),
        Index("ix_artwork_versions_uploaded_by", "uploaded_by"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    artwork_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("artworks.id", ondelete="CASCADE"), nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    file_key: Mapped[str] = mapped_column(String(1024), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    page_count: Mapped[int | None] = mapped_column(Integer)
    uploaded_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    change_notes: Mapped[str | None] = mapped_column(Text)

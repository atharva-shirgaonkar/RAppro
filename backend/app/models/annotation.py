import enum
import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Index, Integer, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import TimestampMixin


class AnnotationStatus(str, enum.Enum):
    open = "open"
    resolved = "resolved"


class Annotation(TimestampMixin, Base):
    __tablename__ = "annotations"
    __table_args__ = (
        CheckConstraint("x_percent BETWEEN 0 AND 100", name="ck_annotations_x_percent_range"),
        CheckConstraint("y_percent BETWEEN 0 AND 100", name="ck_annotations_y_percent_range"),
        CheckConstraint("page_number >= 1", name="ck_annotations_page_number_positive"),
        UniqueConstraint("version_id", "pin_number", name="uq_annotations_version_pin_number"),
        Index("ix_annotations_created_by", "created_by"),
        Index("ix_annotations_resolved_by", "resolved_by"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    version_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("artwork_versions.id", ondelete="CASCADE"), nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    x_percent: Mapped[float] = mapped_column(nullable=False)
    y_percent: Mapped[float] = mapped_column(nullable=False)
    pin_number: Mapped[int] = mapped_column(Integer, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[AnnotationStatus] = mapped_column(
        Enum(AnnotationStatus, name="annotation_status"), nullable=False, default=AnnotationStatus.open, server_default="open"
    )
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    resolved_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

import uuid

from sqlalchemy import Enum, ForeignKey, Index, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.artwork import ArtworkStatus
from app.models.mixins import TimestampMixin


class StatusLog(TimestampMixin, Base):
    __tablename__ = "status_logs"
    __table_args__ = (Index("ix_status_logs_artwork_id", "artwork_id"), Index("ix_status_logs_changed_by", "changed_by"))

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    artwork_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("artworks.id", ondelete="CASCADE"), nullable=False)
    from_status: Mapped[ArtworkStatus | None] = mapped_column(Enum(ArtworkStatus, name="artwork_status"))
    to_status: Mapped[ArtworkStatus] = mapped_column(Enum(ArtworkStatus, name="artwork_status"), nullable=False)
    changed_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)

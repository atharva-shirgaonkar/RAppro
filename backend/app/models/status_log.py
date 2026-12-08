import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.artwork import ArtworkStatus


class StatusLog(Base):
    __tablename__ = "status_logs"
    __table_args__ = (Index("ix_status_logs_artwork_id", "artwork_id"), Index("ix_status_logs_changed_by", "changed_by"))

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    artwork_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("artworks.id", ondelete="RESTRICT"), nullable=False)
    from_status: Mapped[ArtworkStatus | None] = mapped_column(Enum(ArtworkStatus, name="artwork_status"))
    to_status: Mapped[ArtworkStatus] = mapped_column(Enum(ArtworkStatus, name="artwork_status"), nullable=False)
    changed_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

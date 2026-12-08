import enum
import uuid

from sqlalchemy import Enum, ForeignKey, Index, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import TimestampMixin


class ArtworkType(str, enum.Enum):
    carton = "carton"
    leaflet = "leaflet"
    label = "label"
    other = "other"


class ArtworkStatus(str, enum.Enum):
    draft = "draft"
    india_ra_review = "india_ra_review"
    regional_ra_approved = "regional_ra_approved"
    print_ready = "print_ready"


class Artwork(TimestampMixin, Base):
    __tablename__ = "artworks"
    __table_args__ = (Index("ix_artworks_product_id", "product_id"), Index("ix_artworks_created_by", "created_by"))

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    artwork_type: Mapped[ArtworkType] = mapped_column(Enum(ArtworkType, name="artwork_type"), nullable=False)
    target_market: Mapped[str] = mapped_column(String(120), nullable=False)
    language: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[ArtworkStatus] = mapped_column(
        Enum(ArtworkStatus, name="artwork_status"), nullable=False, default=ArtworkStatus.draft, server_default="draft"
    )
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

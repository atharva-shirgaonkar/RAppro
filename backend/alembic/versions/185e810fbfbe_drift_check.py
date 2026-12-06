"""drift_check

Revision ID: 185e810fbfbe
Revises: 0001_initial
Create Date: 2026-12-06 15:17:04.790830
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '185e810fbfbe'
down_revision: Union[str, None] = '0001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

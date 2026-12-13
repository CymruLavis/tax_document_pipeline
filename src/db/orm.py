import enum
from datetime import datetime

from sqlalchemy import JSON, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Status(str, enum.Enum):
    ERROR = "error"
    INSTALLING = "installing"
    READY = "ready"
    BACKFILLING = "backfilling"
    DELETING = "deleting"


class Base(DeclarativeBase):
    # Creating a Base class syncs up the metadata for all child classes created.
    # If each created class inheritted from DeclarativeBase then they would
    # have separate metadata registries
    pass


class Authentication(Base):
    __tablename__ = "authentication"

    provider: Mapped[str]
    access_token: Mapped[str]
    refresh_token: Mapped[str]
    scopes: Mapped[list[str]] = mapped_column(JSON)
    expires_in: Mapped[int]
    email: Mapped[str] = mapped_column(primary_key=True)


class Email(Base):
    __tablename__ = "email"
    id: Mapped[str] = mapped_column(primary_key=True)
    provider: Mapped[str]
    subject: Mapped[str]
    sender_name: Mapped[str]
    sender_email: Mapped[str]
    recieved_at: Mapped[datetime]
    body_text: Mapped[str]
    receipt_ids: Mapped[list[str]] = mapped_column(JSON)
    file_destination: Mapped[str]


class ReceiptDetail(Base):
    __tablename__ = "recepit_detail"
    id: Mapped[str] = mapped_column(primary_key=True)
    email_id: Mapped[str] = mapped_column(ForeignKey("email.id"))
    vendor: Mapped[str]
    total_cost: Mapped[float]
    date_of_transaction: Mapped[datetime]


class State(Base):
    __tablename__ = "state"
    user_email: Mapped[str] = mapped_column(primary_key=True)
    created_at: Mapped[datetime]
    updated_at: Mapped[datetime | None]
    last_sync: Mapped[datetime | None]
    status: Mapped[Status]

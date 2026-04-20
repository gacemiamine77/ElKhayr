import enum
from datetime import datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Species(str, enum.Enum):
    ovin = "ovin"
    bovin = "bovin"
    caprin = "caprin"
    camelin = "camelin"


class AnimalStatus(str, enum.Enum):
    actif = "actif"
    vendu = "vendu"
    decede = "decede"


class TransactionType(str, enum.Enum):
    achat = "achat"
    vente = "vente"


class TransactionStatus(str, enum.Enum):
    approuvee = "approuvee"
    bloquee = "bloquee"


class UserRole(str, enum.Enum):
    eleveur = "eleveur"
    agent = "agent"
    veterinaire = "veterinaire"
    admin = "admin"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(128))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Animal(Base):
    __tablename__ = "animals"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    tag_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    species: Mapped[Species] = mapped_column(Enum(Species), index=True)
    breed: Mapped[str] = mapped_column(String(128))
    sex: Mapped[str] = mapped_column(String(16))
    birth_date: Mapped[datetime] = mapped_column(Date)
    status: Mapped[AnimalStatus] = mapped_column(Enum(AnimalStatus), default=AnimalStatus.actif)


class BreederBlock(Base):
    __tablename__ = "breeder_blocks"

    id: Mapped[int] = mapped_column(primary_key=True)
    breeder_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    blocked: Mapped[bool] = mapped_column(Boolean, default=False)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LifeEvent(Base):
    __tablename__ = "life_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    animal_id: Mapped[int] = mapped_column(ForeignKey("animals.id"), index=True)
    event_type: Mapped[str] = mapped_column(String(32), index=True)
    event_date: Mapped[datetime] = mapped_column(Date)
    veterinarian_id: Mapped[str] = mapped_column(String(64), index=True)
    notes: Mapped[str | None] = mapped_column(String(255), nullable=True)

    animal: Mapped[Animal] = relationship()


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    tx_type: Mapped[TransactionType] = mapped_column(Enum(TransactionType))
    breeder_id: Mapped[str] = mapped_column(String(64), index=True)
    counterparty_id: Mapped[str] = mapped_column(String(64))
    amount_dzd: Mapped[float] = mapped_column(Numeric(12, 2))
    status: Mapped[TransactionStatus] = mapped_column(Enum(TransactionStatus), index=True)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

from datetime import date, datetime

from pydantic import BaseModel, Field

from .models import AnimalStatus, Species, TransactionStatus, TransactionType, UserRole


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    full_name: str = Field(min_length=2, max_length=128)
    password: str = Field(min_length=8, max_length=128)
    role: UserRole


class UserRead(BaseModel):
    id: int
    username: str
    full_name: str
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AnimalCreate(BaseModel):
    tag_id: str = Field(min_length=2, max_length=64)
    species: Species
    breed: str
    sex: str
    birth_date: date


class AnimalRead(AnimalCreate):
    id: int
    status: AnimalStatus

    class Config:
        from_attributes = True


class BreederBlockUpdate(BaseModel):
    breeder_id: str
    blocked: bool
    reason: str | None = None


class BreederBlockRead(BreederBlockUpdate):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True


class LifeEventCreate(BaseModel):
    animal_id: int
    event_type: str = Field(pattern="^(naissance|deces|vaccination|controle)$")
    event_date: date
    veterinarian_id: str
    notes: str | None = None


class LifeEventRead(LifeEventCreate):
    id: int

    class Config:
        from_attributes = True


class TransactionCreate(BaseModel):
    tx_type: TransactionType
    breeder_id: str
    counterparty_id: str
    amount_dzd: float = Field(gt=0)


class TransactionRead(TransactionCreate):
    id: int
    status: TransactionStatus
    reason: str | None = None

    class Config:
        from_attributes = True

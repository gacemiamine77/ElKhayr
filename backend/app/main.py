from datetime import timedelta

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import Animal, BreederBlock, LifeEvent, Transaction, TransactionStatus, User, UserRole
from .schemas import (
    AnimalCreate,
    AnimalRead,
    BreederBlockRead,
    BreederBlockUpdate,
    LifeEventCreate,
    LifeEventRead,
    Token,
    TransactionCreate,
    TransactionRead,
    UserRead,
    UserRegister,
)
from .security import (
    authenticate_user,
    create_access_token,
    get_current_user,
    get_password_hash,
    require_roles,
)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Socle backend MVP pour la gestion du cheptel algérien.",
)


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/auth/register", response_model=UserRead)
def register_user(payload: UserRegister, db: Session = Depends(get_db)) -> User:
    exists = db.query(User).filter(User.username == payload.username).first()
    if exists:
        raise HTTPException(status_code=409, detail="username déjà utilisé")

    user = User(
        username=payload.username,
        full_name=payload.full_name,
        password_hash=get_password_hash(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/api/v1/auth/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> Token:
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Identifiants invalides")

    token = create_access_token(
        {"sub": user.username, "role": user.role.value},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return Token(access_token=token)


@app.get("/api/v1/auth/me", response_model=UserRead)
def read_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@app.post("/api/v1/animals", response_model=AnimalRead)
def create_animal(
    payload: AnimalCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.eleveur, UserRole.agent, UserRole.admin)),
) -> Animal:
    exists = db.query(Animal).filter(Animal.tag_id == payload.tag_id).first()
    if exists:
        raise HTTPException(status_code=409, detail="tag_id déjà existant")

    animal = Animal(**payload.model_dump())
    db.add(animal)
    db.commit()
    db.refresh(animal)
    return animal


@app.get("/api/v1/animals", response_model=list[AnimalRead])
def list_animals(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.eleveur, UserRole.agent, UserRole.veterinaire, UserRole.admin)),
) -> list[Animal]:
    return db.query(Animal).all()


@app.post("/api/v1/events", response_model=LifeEventRead)
def create_event(
    payload: LifeEventCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.veterinaire, UserRole.admin)),
) -> LifeEvent:
    animal = db.get(Animal, payload.animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="animal introuvable")

    event = LifeEvent(**payload.model_dump())
    db.add(event)

    if payload.event_type == "deces":
        animal.status = "decede"

    db.commit()
    db.refresh(event)
    return event


@app.post("/api/v1/admin/breeder-blocks", response_model=BreederBlockRead)
def set_breeder_block(
    payload: BreederBlockUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
) -> BreederBlock:
    existing = db.query(BreederBlock).filter(BreederBlock.breeder_id == payload.breeder_id).first()
    if existing:
        existing.blocked = payload.blocked
        existing.reason = payload.reason
        db.commit()
        db.refresh(existing)
        return existing

    block = BreederBlock(**payload.model_dump())
    db.add(block)
    db.commit()
    db.refresh(block)
    return block


@app.post("/api/v1/transactions", response_model=TransactionRead)
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.eleveur, UserRole.agent, UserRole.admin)),
) -> Transaction:
    breeder_block = db.query(BreederBlock).filter(BreederBlock.breeder_id == payload.breeder_id).first()

    if breeder_block and breeder_block.blocked:
        tx = Transaction(
            **payload.model_dump(),
            status=TransactionStatus.bloquee,
            reason=breeder_block.reason or "Blocage sanitaire administratif",
        )
        db.add(tx)
        db.commit()
        db.refresh(tx)
        return tx

    tx = Transaction(**payload.model_dump(), status=TransactionStatus.approuvee)
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx

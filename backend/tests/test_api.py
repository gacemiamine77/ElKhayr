from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

client = TestClient(app)


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _register_and_login(username: str, password: str, role: str) -> str:
    register = client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "full_name": f"{username} user",
            "password": password,
            "role": role,
        },
    )
    assert register.status_code == 200

    login = client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def test_healthcheck() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_auth_and_create_animal() -> None:
    token = _register_and_login("eleveur1", "Password123", "eleveur")

    create = client.post(
        "/api/v1/animals",
        json={
            "tag_id": "DZ-0001",
            "species": "bovin",
            "breed": "Local",
            "sex": "F",
            "birth_date": "2026-01-10",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert create.status_code == 200


def test_only_admin_can_block_breeder() -> None:
    eleveur_token = _register_and_login("eleveur2", "Password123", "eleveur")

    denied = client.post(
        "/api/v1/admin/breeder-blocks",
        json={"breeder_id": "BR-01", "blocked": True, "reason": "Suspicion maladie"},
        headers={"Authorization": f"Bearer {eleveur_token}"},
    )
    assert denied.status_code == 403

    admin_token = _register_and_login("admin1", "Password123", "admin")
    allowed = client.post(
        "/api/v1/admin/breeder-blocks",
        json={"breeder_id": "BR-01", "blocked": True, "reason": "Suspicion maladie"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert allowed.status_code == 200


def test_blocked_breeder_transaction_is_blocked() -> None:
    admin_token = _register_and_login("admin2", "Password123", "admin")
    tx_token = _register_and_login("agent1", "Password123", "agent")

    block = client.post(
        "/api/v1/admin/breeder-blocks",
        json={"breeder_id": "BR-22", "blocked": True, "reason": "Maladie déclarée"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert block.status_code == 200

    tx = client.post(
        "/api/v1/transactions",
        json={
            "tx_type": "vente",
            "breeder_id": "BR-22",
            "counterparty_id": "BR-02",
            "amount_dzd": 95000,
        },
        headers={"Authorization": f"Bearer {tx_token}"},
    )
    assert tx.status_code == 200
    assert tx.json()["status"] == "bloquee"

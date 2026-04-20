"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-04-20
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


species_enum = sa.Enum("ovin", "bovin", "caprin", "camelin", name="species")
animal_status_enum = sa.Enum("actif", "vendu", "decede", name="animalstatus")
user_role_enum = sa.Enum("eleveur", "agent", "veterinaire", "admin", name="userrole")
transaction_type_enum = sa.Enum("achat", "vente", name="transactiontype")
transaction_status_enum = sa.Enum("approuvee", "bloquee", name="transactionstatus")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("full_name", sa.String(length=128), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", user_role_enum, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    op.create_table(
        "animals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tag_id", sa.String(length=64), nullable=False),
        sa.Column("species", species_enum, nullable=False),
        sa.Column("breed", sa.String(length=128), nullable=False),
        sa.Column("sex", sa.String(length=16), nullable=False),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column("status", animal_status_enum, nullable=False),
    )
    op.create_index("ix_animals_tag_id", "animals", ["tag_id"], unique=True)

    op.create_table(
        "breeder_blocks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("breeder_id", sa.String(length=64), nullable=False),
        sa.Column("blocked", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("reason", sa.String(length=255), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_breeder_blocks_breeder_id", "breeder_blocks", ["breeder_id"], unique=True)

    op.create_table(
        "transactions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tx_type", transaction_type_enum, nullable=False),
        sa.Column("breeder_id", sa.String(length=64), nullable=False),
        sa.Column("counterparty_id", sa.String(length=64), nullable=False),
        sa.Column("amount_dzd", sa.Numeric(12, 2), nullable=False),
        sa.Column("status", transaction_status_enum, nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "life_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("animal_id", sa.Integer(), sa.ForeignKey("animals.id"), nullable=False),
        sa.Column("event_type", sa.String(length=32), nullable=False),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("veterinarian_id", sa.String(length=64), nullable=False),
        sa.Column("notes", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("life_events")
    op.drop_table("transactions")
    op.drop_index("ix_breeder_blocks_breeder_id", table_name="breeder_blocks")
    op.drop_table("breeder_blocks")
    op.drop_index("ix_animals_tag_id", table_name="animals")
    op.drop_table("animals")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")

    transaction_status_enum.drop(op.get_bind(), checkfirst=False)
    transaction_type_enum.drop(op.get_bind(), checkfirst=False)
    user_role_enum.drop(op.get_bind(), checkfirst=False)
    animal_status_enum.drop(op.get_bind(), checkfirst=False)
    species_enum.drop(op.get_bind(), checkfirst=False)

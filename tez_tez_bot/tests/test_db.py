import os
import pytest
from config import load_config
from db import Database

SUPER_ADMIN = 100
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")


def test_load_config_normalizes_postgres_scheme(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "123:abc")
    monkeypatch.setenv("SUPER_ADMIN_ID", "100")
    monkeypatch.setenv("DATABASE_URL", "postgres://user:pass@host:5432/dbname")
    cfg = load_config()
    assert cfg.database_url == "postgresql://user:pass@host:5432/dbname"
    assert cfg.super_admin_id == 100


@pytest.mark.skipif(not TEST_DATABASE_URL, reason="Set TEST_DATABASE_URL to run PostgreSQL integration tests")
@pytest.mark.asyncio
async def test_postgres_full_flow():
    db = Database(TEST_DATABASE_URL)
    await db.init()
    try:
        async with db.pool.acquire() as conn:
            await conn.execute("TRUNCATE TABLE orders, tickets, users RESTART IDENTITY")

        await db.upsert_user_lang(1, "uz")
        await db.save_profile(
            tg_id=1,
            client_id="TZ-402",
            phone="+998901234567",
            latitude=40.3842,
            longitude=71.7843,
            address_note="Ориентир: Корзинка",
        )
        user = await db.get_user(1)
        assert user["lang"] == "uz"
        assert user["client_id"] == "TZ-402"

        await db.set_admin(222, True)
        assert await db.is_admin(222, SUPER_ADMIN) is True
        assert set(await db.list_admin_ids(SUPER_ADMIN)) == {SUPER_ADMIN, 222}

        order_id = await db.create_order(
            user_tg_id=1,
            client_id="TZ-402",
            phone="+998901234567",
            latitude=None,
            longitude=None,
            address_note="ул. Алишера Навои, 10",
            time_slot="morning",
            comment="2 посылки",
            payment_method="uzum",
            delivery_price=20000,
        )
        assert (await db.get_order(order_id))["payment_method"] == "uzum"
        cancel_id = await db.create_order(
            user_tg_id=1, client_id="TZ-402", phone="+998901234567", latitude=None,
            longitude=None, address_note=None, time_slot="18:00", comment=None,
        )
        assert await db.cancel_order_by_user(cancel_id, user_tg_id=999) is None
        cancelled = await db.cancel_order_by_user(cancel_id, user_tg_id=1)
        assert cancelled and cancelled["status"] == "cancelled"
        assert await db.cancel_order_by_user(cancel_id, user_tg_id=1) is None
        assert await db.claim_order(order_id, admin_id=201) is True
        assert await db.claim_order(order_id, admin_id=202) is False
        await db.update_order_status(order_id, "delivered")
        assert await db.list_active_orders() == []
        user_orders = await db.list_user_orders(1)
        assert len(user_orders) == 1 and user_orders[0]["status"] == "delivered"

        ticket_id = await db.create_ticket(1, "Когда приедет курьер?")
        assert await db.reply_ticket(ticket_id, 201, "Через 30 минут.") is True
        assert await db.reply_ticket(ticket_id, 202, "Повтор") is False
        assert await db.list_open_tickets() == []
    finally:
        await db.close()

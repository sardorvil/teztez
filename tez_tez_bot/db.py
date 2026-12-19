from typing import Any
import asyncpg


class Database:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url
        self._pool: asyncpg.Pool | None = None

    async def init(self) -> None:
        self._pool = await asyncpg.create_pool(self.database_url, min_size=1, max_size=10)
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    tg_id BIGINT PRIMARY KEY,
                    lang TEXT NOT NULL DEFAULT 'ru',
                    client_id TEXT,
                    phone TEXT,
                    latitude DOUBLE PRECISION,
                    longitude DOUBLE PRECISION,
                    address_note TEXT,
                    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
                    username TEXT,
                    first_name TEXT,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );

                ALTER TABLE users ADD COLUMN IF NOT EXISTS username TEXT;
                ALTER TABLE users ADD COLUMN IF NOT EXISTS first_name TEXT;

                CREATE TABLE IF NOT EXISTS orders (
                    id SERIAL PRIMARY KEY,
                    user_tg_id BIGINT NOT NULL,
                    client_id TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    latitude DOUBLE PRECISION,
                    longitude DOUBLE PRECISION,
                    address_note TEXT,
                    time_slot TEXT NOT NULL,
                    comment TEXT,
                    status TEXT NOT NULL DEFAULT 'new',
                    assigned_admin_id BIGINT,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );

                ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_method TEXT;
                ALTER TABLE orders ADD COLUMN IF NOT EXISTS delivery_price INTEGER;

                CREATE TABLE IF NOT EXISTS tickets (
                    id SERIAL PRIMARY KEY,
                    user_tg_id BIGINT NOT NULL,
                    question_text TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'open',
                    replied_by BIGINT,
                    reply_text TEXT,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS admin_messages (
                    entity_type TEXT NOT NULL,
                    entity_id INTEGER NOT NULL,
                    admin_id BIGINT NOT NULL,
                    message_id BIGINT NOT NULL,
                    PRIMARY KEY (entity_type, entity_id, admin_id)
                );
                """
            )

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()
            self._pool = None

    @property
    def pool(self) -> asyncpg.Pool:
        if self._pool is None:
            raise RuntimeError("Database pool is not initialized. Call await db.init() first.")
        return self._pool

    async def register_user_start(
        self, tg_id: int, username: str | None, first_name: str | None
    ) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO users (tg_id, username, first_name)
                VALUES ($1, $2, $3)
                ON CONFLICT (tg_id) DO UPDATE SET
                    username = COALESCE(EXCLUDED.username, users.username),
                    first_name = COALESCE(EXCLUDED.first_name, users.first_name)
                """,
                tg_id,
                username,
                first_name,
            )

    async def get_users_stats(self) -> dict[str, int]:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT
                    COUNT(*)::int AS total,
                    COUNT(*) FILTER (
                        WHERE client_id IS NOT NULL AND phone IS NOT NULL
                    )::int AS with_profile
                FROM users
                """
            )
            return {"total": int(row["total"]), "with_profile": int(row["with_profile"])}

    async def list_recent_users(self, limit: int = 20) -> list[dict[str, Any]]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT tg_id, username, first_name, lang, client_id, phone, created_at
                FROM users
                ORDER BY created_at DESC
                LIMIT $1
                """,
                limit,
            )
            return [dict(row) for row in rows]

    async def upsert_user_lang(self, tg_id: int, lang: str) -> None:
        safe_lang = "uz" if lang == "uz" else "ru"
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO users (tg_id, lang)
                VALUES ($1, $2)
                ON CONFLICT (tg_id) DO UPDATE SET lang = EXCLUDED.lang
                """,
                tg_id,
                safe_lang,
            )

    async def get_user(self, tg_id: int) -> dict[str, Any] | None:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("SELECT * FROM users WHERE tg_id = $1", tg_id)
            return dict(row) if row else None

    async def save_profile(
        self,
        tg_id: int,
        client_id: str,
        phone: str,
        latitude: float | None,
        longitude: float | None,
        address_note: str | None,
    ) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO users (tg_id, client_id, phone, latitude, longitude, address_note)
                VALUES ($1, $2, $3, $4, $5, $6)
                ON CONFLICT (tg_id) DO UPDATE SET
                    client_id = EXCLUDED.client_id,
                    phone = EXCLUDED.phone,
                    latitude = EXCLUDED.latitude,
                    longitude = EXCLUDED.longitude,
                    address_note = EXCLUDED.address_note
                """,
                tg_id,
                client_id,
                phone,
                latitude,
                longitude,
                address_note,
            )

    async def update_profile_field(self, tg_id: int, field: str, value: Any) -> None:
        allowed = {"client_id", "phone", "address_note"}
        if field not in allowed:
            raise ValueError(f"Unsupported profile field: {field}")
        async with self.pool.acquire() as conn:
            await conn.execute(
                f"UPDATE users SET {field} = $1 WHERE tg_id = $2",
                value,
                tg_id,
            )

    async def update_location(
        self,
        tg_id: int,
        latitude: float | None,
        longitude: float | None,
        address_note: str | None = None,
    ) -> None:
        async with self.pool.acquire() as conn:
            if address_note is not None:
                await conn.execute(
                    "UPDATE users SET latitude = $1, longitude = $2, address_note = $3 WHERE tg_id = $4",
                    latitude,
                    longitude,
                    address_note,
                    tg_id,
                )
            else:
                await conn.execute(
                    "UPDATE users SET latitude = $1, longitude = $2 WHERE tg_id = $3",
                    latitude,
                    longitude,
                    tg_id,
                )

    async def is_admin(self, tg_id: int, super_admin_id: int) -> bool:
        if tg_id == super_admin_id:
            return True
        user = await self.get_user(tg_id)
        return bool(user and user.get("is_admin"))

    async def set_admin(self, tg_id: int, enabled: bool) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO users (tg_id, is_admin)
                VALUES ($1, $2)
                ON CONFLICT (tg_id) DO UPDATE SET is_admin = EXCLUDED.is_admin
                """,
                tg_id,
                enabled,
            )

    async def list_admin_ids(self, super_admin_id: int) -> list[int]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("SELECT tg_id FROM users WHERE is_admin = TRUE ORDER BY tg_id")
            admin_ids = {super_admin_id}
            admin_ids.update(int(row["tg_id"]) for row in rows)
            return sorted(admin_ids)

    async def create_order(
        self,
        user_tg_id: int,
        client_id: str,
        phone: str,
        latitude: float | None,
        longitude: float | None,
        address_note: str | None,
        time_slot: str,
        comment: str | None,
        payment_method: str | None = None,
        delivery_price: int | None = None,
    ) -> int:
        async with self.pool.acquire() as conn:
            order_id = await conn.fetchval(
                """
                INSERT INTO orders (
                    user_tg_id, client_id, phone, latitude, longitude,
                    address_note, time_slot, comment, payment_method,
                    delivery_price, status
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, 'new')
                RETURNING id
                """,
                user_tg_id,
                client_id,
                phone,
                latitude,
                longitude,
                address_note,
                time_slot,
                comment,
                payment_method,
                delivery_price,
            )
            return int(order_id)

    async def get_order(self, order_id: int) -> dict[str, Any] | None:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("SELECT * FROM orders WHERE id = $1", order_id)
            return dict(row) if row else None

    async def list_active_orders(self) -> list[dict[str, Any]]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM orders
                WHERE status IN ('new', 'accepted', 'on_the_way')
                ORDER BY id DESC
                LIMIT 20
                """
            )
            return [dict(row) for row in rows]

    async def list_user_orders(self, user_tg_id: int, limit: int = 10) -> list[dict[str, Any]]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM orders
                WHERE user_tg_id = $1
                ORDER BY id DESC
                LIMIT $2
                """,
                user_tg_id,
                limit,
            )
            return [dict(row) for row in rows]

    async def cancel_order_by_user(self, order_id: int, user_tg_id: int) -> dict[str, Any] | None:
        """Cancel the client's own order while it is still new or accepted.

        Returns the updated order, or None if it is not the user's, or can no
        longer be cancelled (already on the way / delivered / cancelled).
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                UPDATE orders
                SET status = 'cancelled'
                WHERE id = $1 AND user_tg_id = $2 AND status IN ('new', 'accepted')
                RETURNING *
                """,
                order_id,
                user_tg_id,
            )
            return dict(row) if row else None

    async def claim_order(self, order_id: int, admin_id: int) -> bool:
        """Atomically assign a new order to the first admin who accepts it."""
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                """
                UPDATE orders
                SET status = 'accepted', assigned_admin_id = $1
                WHERE id = $2 AND status = 'new'
                """,
                admin_id,
                order_id,
            )
            return result == "UPDATE 1"

    async def update_order_time(self, order_id: int, time_text: str) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE orders SET time_slot = $1 WHERE id = $2",
                time_text,
                order_id,
            )

    async def update_order_status(self, order_id: int, status: str) -> None:
        allowed = {"accepted", "on_the_way", "delivered", "cancelled"}
        if status not in allowed:
            raise ValueError(f"Unsupported order status: {status}")
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE orders SET status = $1 WHERE id = $2",
                status,
                order_id,
            )

    async def create_ticket(self, user_tg_id: int, question_text: str) -> int:
        async with self.pool.acquire() as conn:
            ticket_id = await conn.fetchval(
                """
                INSERT INTO tickets (user_tg_id, question_text, status)
                VALUES ($1, $2, 'open')
                RETURNING id
                """,
                user_tg_id,
                question_text,
            )
            return int(ticket_id)

    async def get_ticket(self, ticket_id: int) -> dict[str, Any] | None:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("SELECT * FROM tickets WHERE id = $1", ticket_id)
            return dict(row) if row else None

    async def list_open_tickets(self) -> list[dict[str, Any]]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM tickets WHERE status = 'open' ORDER BY id DESC LIMIT 20"
            )
            return [dict(row) for row in rows]

    async def reply_ticket(self, ticket_id: int, admin_id: int, reply_text: str) -> bool:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                """
                UPDATE tickets
                SET status = 'answered', replied_by = $1, reply_text = $2
                WHERE id = $3 AND status = 'open'
                """,
                admin_id,
                reply_text,
                ticket_id,
            )
            return result == "UPDATE 1"

    async def save_admin_message(
        self, entity_type: str, entity_id: int, admin_id: int, message_id: int
    ) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO admin_messages (entity_type, entity_id, admin_id, message_id)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (entity_type, entity_id, admin_id)
                DO UPDATE SET message_id = EXCLUDED.message_id
                """,
                entity_type,
                entity_id,
                admin_id,
                message_id,
            )

    async def get_admin_messages(
        self, entity_type: str, entity_id: int
    ) -> list[dict[str, Any]]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT admin_id, message_id
                FROM admin_messages
                WHERE entity_type = $1 AND entity_id = $2
                """,
                entity_type,
                entity_id,
            )
            return [dict(row) for row in rows]

    async def list_users_page(
        self, page: int = 0, page_size: int = 5
    ) -> tuple[list[dict[str, Any]], int]:
        offset = max(page, 0) * page_size
        async with self.pool.acquire() as conn:
            total = int(await conn.fetchval("SELECT COUNT(*) FROM users"))
            rows = await conn.fetch(
                """
                SELECT tg_id, username, first_name, lang, client_id, phone, created_at
                FROM users
                ORDER BY created_at DESC
                LIMIT $1 OFFSET $2
                """,
                page_size,
                offset,
            )
            return [dict(row) for row in rows], total

    async def list_active_orders_page(
        self, page: int = 0, page_size: int = 5
    ) -> tuple[list[dict[str, Any]], int]:
        offset = max(page, 0) * page_size
        async with self.pool.acquire() as conn:
            total = int(
                await conn.fetchval(
                    "SELECT COUNT(*) FROM orders WHERE status IN ('new', 'accepted', 'on_the_way')"
                )
            )
            rows = await conn.fetch(
                """
                SELECT * FROM orders
                WHERE status IN ('new', 'accepted', 'on_the_way')
                ORDER BY
                    CASE status WHEN 'new' THEN 0 WHEN 'accepted' THEN 1 ELSE 2 END,
                    id DESC
                LIMIT $1 OFFSET $2
                """,
                page_size,
                offset,
            )
            return [dict(row) for row in rows], total

    async def list_tickets_page(
        self, page: int = 0, page_size: int = 5
    ) -> tuple[list[dict[str, Any]], int]:
        offset = max(page, 0) * page_size
        async with self.pool.acquire() as conn:
            total = int(await conn.fetchval("SELECT COUNT(*) FROM tickets"))
            rows = await conn.fetch(
                """
                SELECT * FROM tickets
                ORDER BY
                    CASE status WHEN 'open' THEN 0 ELSE 1 END,
                    id DESC
                LIMIT $1 OFFSET $2
                """,
                page_size,
                offset,
            )
            return [dict(row) for row in rows], total

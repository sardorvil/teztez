# Tez Tez (Фергана) — Telegram-бот (PostgreSQL + GitHub)

Двуязычный бот (`O‘zbekcha` / `Русский`) на `aiogram 3` и **PostgreSQL** (`asyncpg`).
Подходит для запуска через связку **GitHub → Railway** (или любой другой облачный сервис / VPS).

---

## Шаг 1. Подготовка в Telegram

1. Откройте **@BotFather** → отправьте `/newbot` → задайте имя и username (например, `TezTezFerganaBot`).
2. Скопируйте выданный **токен** (`BOT_TOKEN`).
3. Узнайте свой числовой Telegram ID (через **@userinfobot** или **@getmyid_bot**) — это будет `SUPER_ADMIN_ID`.

> Важно: каждый новый админ/курьер, которого вы потом добавите внутри бота, должен хотя бы раз нажать `/start` в вашем боте, чтобы Telegram разрешил отправлять ему заказы и вопросы клиентов.

---

## Шаг 2. Загрузка кода в приватный GitHub-репозиторий

1. Создайте новый **Private** репозиторий на GitHub (например, `tez-tez-bot`).
2. Распакуйте архив `tez_tez_bot.zip` и загрузите содержимое папки `tez_tez_bot/` в корень репозитория:
   - через сайт GitHub: **Add file → Upload files** (выберите все файлы, включая `Dockerfile`, `Procfile`, `.gitignore`);
   - **или** через терминал:
     ```bash
     cd tez_tez_bot
     git init
     git add .
     git commit -m "Initial Tez Tez bot (PostgreSQL)"
     git branch -M main
     git remote add origin https://github.com/ВАШ_НИК/tez-tez-bot.git
     git push -u origin main
     ```
3. **Никогда не загружайте `.env` на GitHub** — он уже добавлен в `.gitignore`.

---

## Шаг 3. Запуск 24/7 через Railway + PostgreSQL (самый простой способ)

1. Зайдите на [railway.app](https://railway.app) и войдите через GitHub.
2. Нажмите **New Project → Deploy from GitHub repo** и выберите ваш репозиторий `tez-tez-bot`.
3. Нажмите **+ Create → Database → Add PostgreSQL** в том же проекте.
4. Откройте сервис бота → вкладка **Variables** → добавьте три переменные:
   - `BOT_TOKEN` = токен от @BotFather
   - `SUPER_ADMIN_ID` = ваш числовой Telegram ID
   - `DATABASE_URL` = нажмите **Reference** / скопируйте `DATABASE_URL` из сервиса PostgreSQL (в Railway можно указать `${{Postgres.DATABASE_URL}}`)
5. Railway автоматически соберёт `Dockerfile` (или запустит `worker: python main.py` из `Procfile`).
6. При первом запуске бот **сам создаст все таблицы** (`users`, `orders`, `tickets`) в PostgreSQL.
7. Проверьте логи (вкладка **Deployments → View Logs**): должна появиться строка `Starting Tez Tez Fergana delivery bot (PostgreSQL)...`.

Теперь при каждом обновлении кода в GitHub бот будет перезапускаться автоматически, а **все профили, заказы и список админов останутся в PostgreSQL**.

---

## Шаг 4. Проверка и добавление админов

1. Откройте своего бота в Telegram и отправьте `/start`.
2. Выберите язык (`O‘zbekcha` или `Русский`).
3. У вас (как у `SUPER_ADMIN_ID`) появится кнопка **«🛠 Админ-панель»**.
4. Для добавления курьеров/операторов: **Админ-панель → Управление админами → Добавить админа** → отправьте их числовой Telegram ID.

---

## Альтернатива: запуск на Ubuntu VPS с PostgreSQL

```bash
sudo apt update && sudo apt install -y python3 python3-venv postgresql postgresql-contrib
sudo -u postgres psql -c "CREATE DATABASE tez_tez;"
sudo -u postgres psql -c "CREATE USER tez_bot WITH PASSWORD 'ЗАМЕНИТЕ_ПАРОЛЬ';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE tez_tez TO tez_bot;"
```

Клонируйте репозиторий в `/opt/tez_tez_bot`, установите зависимости и создайте `.env`:

```bash
cd /opt/tez_tez_bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
```

В `.env` укажите:

```env
BOT_TOKEN=1234567890:AA...ваш_токен...
SUPER_ADMIN_ID=123456789
DATABASE_URL=postgresql://tez_bot:ЗАМЕНИТЕ_ПАРОЛЬ@localhost:5432/tez_tez
```

Создайте сервис `systemd` (`/etc/systemd/system/tez-tez-bot.service`):

```ini
[Unit]
Description=Tez Tez Fergana Delivery Bot
After=network.target postgresql.service

[Service]
Type=simple
WorkingDirectory=/opt/tez_tez_bot
ExecStart=/opt/tez_tez_bot/.venv/bin/python /opt/tez_tez_bot/main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Запустите:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now tez-tez-bot
journalctl -u tez-tez-bot -f
```

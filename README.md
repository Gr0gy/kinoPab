# kinoPab

Приложение интернет-магазина билетов в кинотеатры Москвы на **PyQt6 + PostgreSQL**.

## Возможности

- каталог из 6 фильмов с постерами: горизонтальные карточки по 5 на странице;
- постраничная навигация «Назад / Вперёд»;
- выбор сеанса и свободного места;
- корзина: добавление и удаление билетов, подсчёт суммы;
- оформление заказа: запись в `orders`, `tickets` и `payments`;
- авторизация по email и паролю и регистрация новых пользователей (`QDialog`);
- личный кабинет: просмотр и редактирование данных;
- смена пароля;
- меню «О пользователе / Каталог / Выйти».

Постеры фильмов взяты из открытых источников (Wikipedia / IMDb) исключительно
для учебного проекта.

## Структура

```text
kinoPab/
├── main.py
├── mainWindow.py
├── db_units/
│   └── qwer_plpgsql.py
├── ui_units/
│   ├── __init__.py
│   ├── mainWidget.py
│   ├── authDialog.py
│   ├── aboutUserWidget.py
│   ├── passEditDialog.py
│   ├── sessionDialog.py
│   └── cartDialog.py
├── resources/images/
├── sql/
│   ├── create_db.sql
│   └── reset_db.sql
├── .env.example
├── requirements.txt
└── README.md
```

## Запуск

1. Установить зависимости:

   ```bash
   pip install -r requirements.txt
   ```

2. Создать `.env` на основе `.env.example` и указать параметры подключения
   (по умолчанию база `kinopab`, пользователь `postgres`, пустой пароль):

   ```bash
   copy .env.example .env
   ```

3. Создать базу данных (если её ещё нет):

   ```bash
   psql -U postgres -f sql/create_db.sql
   ```

4. Создать таблицы и заполнить тестовыми данными:

   ```bash
   psql -U postgres -d kinopab -f sql/reset_db.sql
   ```

5. Запустить приложение:

   ```bash
   python main.py
   ```

## Тестовые пользователи

| Email | Пароль | ФИО |
|---|---|---|
| ivanov@example.com | 12345 | Иванов Иван Иванович |
| petrova@example.com | 12345 | Петрова Мария Сергеевна |
| sidorov@example.com | 12345 | Сидоров Алексей Петрович |

Также можно зарегистрировать нового пользователя кнопкой «Регистрация».

Пароли в тестовых данных хранятся в открытом виде — только для учебного проекта.

# kinoPab

Приложение интернет-магазина билетов в кинотеатры Москвы на **PyQt6 + PostgreSQL**.

## Возможности

- каталог из 6 фильмов с постерами: горизонтальные карточки по 5 на странице;
- постраничная навигация кнопками `<<<` и `>>>`;
- собственная иконка приложения;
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
├── resources/
│   ├── images/
│   └── icons/
│       ├── kinoPab.ico
│       └── kinoPab.png
├── sql/
│   ├── create_db.sql
│   └── reset_db.sql
├── .env.example
├── build_exe.bat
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

## Сборка exe

Установить PyInstaller (если ещё не установлен):

```bash
pip install pyinstaller
```

Собрать одним файлом без консольного окна (команда из `build_exe.bat`):

```powershell
pyinstaller --noconfirm --clean --onefile --windowed `
  --add-data "resources/images;resources/images" `
  --add-data "resources/icons;resources/icons" `
  --add-data ".env;." `
  --name "kinoPab" `
  --icon="resources/icons/kinoPab.ico" `
  main.py
```

Готовый файл: `dist\kinoPab.exe`.

Постеры, иконка и `.env` упаковываются внутрь exe и находятся через
`resource_path` (`sys._MEIPASS`). Если рядом с `kinoPab.exe` положить свой
`.env`, приложение возьмёт настройки из него.

## Тестовые пользователи

| Email | Пароль | ФИО |
|---|---|---|
| ivanov@example.com | 12345 | Иванов Иван Иванович |
| petrova@example.com | 12345 | Петрова Мария Сергеевна |
| sidorov@example.com | 12345 | Сидоров Алексей Петрович |

Также можно зарегистрировать нового пользователя кнопкой «Регистрация».

Пароли в тестовых данных хранятся в открытом виде — только для учебного проекта.

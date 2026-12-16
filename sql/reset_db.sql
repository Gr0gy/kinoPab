-- ============================================================
-- kinoPab — пересоздание базы данных kinopab
-- Запуск: psql -U postgres -d kinopab -f sql/reset_db.sql
-- ============================================================

-- 1. Удаление старых таблиц
DROP TABLE IF EXISTS payments     CASCADE;
DROP TABLE IF EXISTS tickets      CASCADE;
DROP TABLE IF EXISTS orders       CASCADE;
DROP TABLE IF EXISTS sessions     CASCADE;
DROP TABLE IF EXISTS movie_genres CASCADE;
DROP TABLE IF EXISTS movies       CASCADE;
DROP TABLE IF EXISTS seats        CASCADE;
DROP TABLE IF EXISTS halls        CASCADE;
DROP TABLE IF EXISTS cinemas      CASCADE;
DROP TABLE IF EXISTS cities       CASCADE;
DROP TABLE IF EXISTS users        CASCADE;
DROP TABLE IF EXISTS age_ratings  CASCADE;
DROP TABLE IF EXISTS genres       CASCADE;

-- 2. Создание таблиц
CREATE TABLE genres (
    genre_id SERIAL PRIMARY KEY,
    name     VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE age_ratings (
    rating_id   SERIAL PRIMARY KEY,
    code        VARCHAR(5) NOT NULL UNIQUE,
    description VARCHAR(100)
);

CREATE TABLE cities (
    city_id SERIAL PRIMARY KEY,
    name    VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE cinemas (
    cinema_id  SERIAL PRIMARY KEY,
    city_id    INT NOT NULL REFERENCES cities(city_id),
    name       VARCHAR(150) NOT NULL,
    address    VARCHAR(255) NOT NULL,
    phone      VARCHAR(20),
    email      VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE halls (
    hall_id       SERIAL PRIMARY KEY,
    cinema_id     INT NOT NULL REFERENCES cinemas(cinema_id) ON DELETE CASCADE,
    name          VARCHAR(50) NOT NULL,
    rows_count    INT NOT NULL CHECK (rows_count > 0),
    seats_per_row INT NOT NULL CHECK (seats_per_row > 0),
    UNIQUE (cinema_id, name)
);

CREATE TABLE seats (
    seat_id     SERIAL PRIMARY KEY,
    hall_id     INT NOT NULL REFERENCES halls(hall_id) ON DELETE CASCADE,
    row_number  INT NOT NULL CHECK (row_number > 0),
    seat_number INT NOT NULL CHECK (seat_number > 0),
    seat_type   VARCHAR(20) NOT NULL DEFAULT 'standard'
                CHECK (seat_type IN ('standard', 'vip', 'sofa')),
    UNIQUE (hall_id, row_number, seat_number)
);

CREATE TABLE movies (
    movie_id       SERIAL PRIMARY KEY,
    title          VARCHAR(200) NOT NULL,
    original_title VARCHAR(200),
    duration_min   INT NOT NULL CHECK (duration_min > 0),
    release_date   DATE,
    rating_id      INT REFERENCES age_ratings(rating_id),
    description    TEXT,
    poster_url     VARCHAR(500)
);

CREATE TABLE movie_genres (
    movie_id INT NOT NULL REFERENCES movies(movie_id) ON DELETE CASCADE,
    genre_id INT NOT NULL REFERENCES genres(genre_id) ON DELETE CASCADE,
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE sessions (
    session_id SERIAL PRIMARY KEY,
    movie_id   INT NOT NULL REFERENCES movies(movie_id) ON DELETE CASCADE,
    hall_id    INT NOT NULL REFERENCES halls(hall_id) ON DELETE CASCADE,
    starts_at  TIMESTAMPTZ NOT NULL,
    ends_at    TIMESTAMPTZ NOT NULL,
    base_price NUMERIC(10, 2) NOT NULL CHECK (base_price >= 0),
    CHECK (ends_at > starts_at)
);
CREATE INDEX idx_sessions_starts_at ON sessions(starts_at);
CREATE INDEX idx_sessions_movie     ON sessions(movie_id);

CREATE TABLE users (
    user_id       SERIAL PRIMARY KEY,
    email         VARCHAR(150) NOT NULL UNIQUE,
    phone         VARCHAR(20),
    full_name     VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    registered_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    is_active     BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE orders (
    order_id     SERIAL PRIMARY KEY,
    user_id      INT NOT NULL REFERENCES users(user_id),
    session_id   INT NOT NULL REFERENCES sessions(session_id),
    status       VARCHAR(20) NOT NULL DEFAULT 'pending'
                 CHECK (status IN ('pending', 'paid', 'cancelled', 'refunded')),
    total_amount NUMERIC(10, 2) NOT NULL DEFAULT 0,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    paid_at      TIMESTAMPTZ
);

CREATE TABLE tickets (
    ticket_id   SERIAL PRIMARY KEY,
    order_id    INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    seat_id     INT NOT NULL REFERENCES seats(seat_id),
    session_id  INT NOT NULL REFERENCES sessions(session_id),
    price       NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    ticket_code VARCHAR(50) NOT NULL UNIQUE,
    UNIQUE (session_id, seat_id)
);

CREATE TABLE payments (
    payment_id  SERIAL PRIMARY KEY,
    order_id    INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    amount      NUMERIC(10, 2) NOT NULL CHECK (amount >= 0),
    method      VARCHAR(20) NOT NULL
                CHECK (method IN ('card', 'sbp', 'apple_pay', 'google_pay')),
    status      VARCHAR(20) NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'success', 'failed', 'refunded')),
    paid_at     TIMESTAMPTZ,
    external_id VARCHAR(100)
);

-- 3. Справочники
INSERT INTO genres (name) VALUES
('боевик'), ('комедия'), ('драма'), ('фантастика'),
('ужасы'), ('мультфильм'), ('триллер'), ('мелодрама');

INSERT INTO age_ratings (code, description) VALUES
('0+',  'Для любой зрительской аудитории'),
('6+',  'Для детей старше 6 лет'),
('12+', 'Для детей старше 12 лет'),
('16+', 'Для детей старше 16 лет'),
('18+', 'Запрещено для детей');

INSERT INTO cities (name) VALUES ('Москва');

-- 4. Кинотеатры
INSERT INTO cinemas (city_id, name, address, phone, email) VALUES
(1, 'Октябрь', 'ул. Новый Арбат, 24',     '+7 495 111-22-33', 'oktyabr@cinema.ru'),
(1, 'Пионер',  'Кутузовский просп., 21',  '+7 495 222-33-44', 'pioner@cinema.ru');

-- 5. Залы
INSERT INTO halls (cinema_id, name, rows_count, seats_per_row) VALUES
(1, 'Красный', 5, 8),
(1, 'Синий',   4, 6),
(2, 'Зал 1',   6, 10);

-- 6. Места
INSERT INTO seats (hall_id, row_number, seat_number, seat_type)
SELECT
    h.hall_id,
    r.n,
    s.n,
    CASE
        WHEN r.n = 1 AND h.rows_count > 3 THEN 'vip'
        WHEN r.n = h.rows_count AND h.rows_count > 2 THEN 'sofa'
        ELSE 'standard'
    END
FROM halls h
CROSS JOIN LATERAL generate_series(1, h.rows_count) AS r(n)
CROSS JOIN LATERAL generate_series(1, h.seats_per_row) AS s(n);

-- 7. Фильмы
INSERT INTO movies (title, original_title, duration_min, release_date, rating_id, description, poster_url) VALUES
('Человек-паук: Нет пути домой',
 'Spider-Man: No Way Home',
 148, '2021-12-16', 4,
 'Питер Паркер обращается за помощью к Доктору Стрэнджу, чтобы все забыли, кто он такой.',
 'spider_man.jpg'),

('Бэтмен',
 'The Batman',
 176, '2022-03-04', 4,
 'Брюс Уэйн встаёт на путь мести, пытаясь раскрыть серию жестоких преступлений в Готэме.',
 'batman.jpg'),

('Интерстеллар',
 'Interstellar',
 169, '2014-11-07', 3,
 'Когда Земля становится непригодной для жизни, бывший пилот Джозеф Купер отправляется в межзвёздную экспедицию за новым домом для человечества.',
 'interstellar.jpg'),

('Оппенгеймер',
 'Oppenheimer',
 180, '2023-07-21', 5,
 'История Роберта Оппенгеймера — создателя атомной бомбы — и моральной цены его открытия.',
 'oppenheimer.jpg'),

('Джон Уик 4',
 'John Wick: Chapter 4',
 169, '2023-03-24', 5,
 'Джон Уик снова вступает в борьбу с Правлением, чтобы обрести свободу.',
 'john_wick_4.jpg'),

('Аватар: Путь воды',
 'Avatar: The Way of Water',
 192, '2022-12-16', 3,
 'Джейк Салли и его семья находят убежище у рифовых племён Пандоры.',
 'avatar_way_of_water.jpg');

INSERT INTO movie_genres (movie_id, genre_id) VALUES
(1, 1), (1, 4),
(2, 1), (2, 7),
(3, 4), (3, 3),
(4, 3), (4, 7),
(5, 1), (5, 7),
(6, 4), (6, 1);

-- 8. Сеансы
INSERT INTO sessions (movie_id, hall_id, starts_at, ends_at, base_price) VALUES
(1, 1,
 now() + interval '1 day' + interval '10 hours',
 now() + interval '1 day' + interval '12 hours 28 min', 550.00),
(1, 2,
 now() + interval '2 days' + interval '19 hours',
 now() + interval '2 days' + interval '21 hours 28 min', 600.00),
(2, 3,
 now() + interval '1 day' + interval '15 hours',
 now() + interval '1 day' + interval '18 hours', 700.00),
(2, 3,
 now() + interval '3 days' + interval '21 hours',
 now() + interval '4 days' + interval '00 hours', 650.00),
(3, 1,
 now() + interval '1 day' + interval '9 hours',
 now() + interval '1 day' + interval '11 hours 49 min', 500.00),
(3, 3,
 now() + interval '4 days' + interval '16 hours',
 now() + interval '4 days' + interval '18 hours 49 min', 550.00),
(4, 3,
 now() + interval '2 days' + interval '18 hours',
 now() + interval '2 days' + interval '21 hours', 750.00),
(5, 1,
 now() + interval '3 days' + interval '21 hours',
 now() + interval '3 days' + interval '23 hours 49 min', 650.00),
(6, 2,
 now() + interval '2 days' + interval '12 hours',
 now() + interval '2 days' + interval '15 hours 12 min', 700.00);

-- 9. Пользователи (тестовый пароль — 12345)
INSERT INTO users (email, phone, full_name, password_hash) VALUES
('ivanov@example.com',  '+7 916 111-11-11', 'Иванов Иван Иванович',     '12345'),
('petrova@example.com', '+7 916 222-22-22', 'Петрова Мария Сергеевна',  '12345'),
('sidorov@example.com', '+7 916 333-33-33', 'Сидоров Алексей Петрович', '12345');

-- 10. Тестовые заказы
INSERT INTO orders (user_id, session_id, status, total_amount, paid_at)
VALUES (1, 1, 'paid', 1100.00, now());

INSERT INTO tickets (order_id, seat_id, session_id, price, ticket_code)
SELECT
    1,
    s.seat_id,
    1,
    550.00,
    'TKT-0001-' || s.seat_id
FROM seats s
JOIN halls h ON h.hall_id = s.hall_id
WHERE h.cinema_id = 1
  AND h.name = 'Красный'
  AND s.row_number = 1
  AND s.seat_number IN (1, 2);

INSERT INTO payments (order_id, amount, method, status, paid_at, external_id)
VALUES (1, 1100.00, 'card', 'success', now(), 'PAY-EXT-0001');

INSERT INTO orders (user_id, session_id, status, total_amount)
VALUES (2, 3, 'pending', 700.00);

INSERT INTO tickets (order_id, seat_id, session_id, price, ticket_code)
SELECT
    2,
    s.seat_id,
    3,
    700.00,
    'TKT-0002-' || s.seat_id
FROM seats s
JOIN halls h ON h.hall_id = s.hall_id
WHERE h.cinema_id = 2
  AND h.name = 'Зал 1'
  AND s.row_number = 1
  AND s.seat_number = 1;

INSERT INTO payments (order_id, amount, method, status)
VALUES (2, 700.00, 'sbp', 'pending');

INSERT INTO orders (user_id, session_id, status, total_amount)
VALUES (3, 2, 'cancelled', 600.00);

INSERT INTO payments (order_id, amount, method, status)
VALUES (3, 600.00, 'apple_pay', 'failed');

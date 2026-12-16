import os
import sys
import uuid

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv


def _load_env():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = []
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)
        candidates.append(os.path.join(exe_dir, ".env"))
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(os.path.join(meipass, ".env"))
    candidates.append(os.path.join(project_root, ".env"))

    for path in candidates:
        if os.path.exists(path):
            load_dotenv(path, override=True)
            return
    load_dotenv()


_load_env()


class QwerysSql:
    def __init__(self):
        self.conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
            dbname=os.getenv("DB_NAME", "kinopab"),
        )
        self.conn.autocommit = True
        self.cursor = self.conn.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        )

    # Каталог
    def get_films(self):
        sql = "select * from movies order by movie_id"
        self.cursor.execute(sql)
        return self.cursor.fetchall()

    def get_film(self, movie_id):
        sql = "select * from movies where movie_id = %s"
        self.cursor.execute(sql, (movie_id,))
        return self.cursor.fetchone()

    def get_sessions(self, movie_id):
        sql = """
            select s.session_id, s.starts_at, s.base_price,
                   c.name as cinema, c.address, h.name as hall
            from sessions s
            join halls h   on h.hall_id = s.hall_id
            join cinemas c on c.cinema_id = h.cinema_id
            where s.movie_id = %s and s.starts_at > now()
            order by s.starts_at
        """
        self.cursor.execute(sql, (movie_id,))
        return self.cursor.fetchall()

    def get_free_seats(self, session_id):
        sql = """
            select s.seat_id, s.row_number, s.seat_number, s.seat_type
            from seats s
            join sessions ss on ss.hall_id = s.hall_id
            where ss.session_id = %s
              and s.seat_id not in (
                  select seat_id from tickets where session_id = %s
              )
            order by s.row_number, s.seat_number
        """
        self.cursor.execute(sql, (session_id, session_id))
        return self.cursor.fetchall()

    def create_order(self, user_id, items):
        total_by_session = {}
        for item in items:
            total_by_session[item["session_id"]] = (
                total_by_session.get(item["session_id"], 0)
                + float(item["price"])
            )

        self.conn.autocommit = False
        try:
            cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            order_ids = []

            for session_id, total in total_by_session.items():
                cur.execute(
                    """
                    insert into orders (user_id, session_id, status, total_amount, paid_at)
                    values (%s, %s, 'paid', %s, now())
                    returning order_id
                    """,
                    (user_id, session_id, total),
                )
                order_id = cur.fetchone()["order_id"]
                order_ids.append(order_id)

                for item in items:
                    if item["session_id"] != session_id:
                        continue
                    ticket_code = f"TKT-{order_id}-{item['seat_id']}-{uuid.uuid4().hex[:6]}"
                    cur.execute(
                        """
                        insert into tickets (order_id, seat_id, session_id, price, ticket_code)
                        values (%s, %s, %s, %s, %s)
                        """,
                        (order_id, item["seat_id"], session_id, item["price"], ticket_code),
                    )

                cur.execute(
                    """
                    insert into payments (order_id, amount, method, status, paid_at, external_id)
                    values (%s, %s, 'card', 'success', now(), %s)
                    """,
                    (order_id, total, f"PAY-{order_id}-{uuid.uuid4().hex[:6]}"),
                )

            self.conn.commit()
            return order_ids
        except Exception:
            self.conn.rollback()
            raise
        finally:
            self.conn.autocommit = True

    # Авторизация
    def register_user(self, email, phone, full_name, password):
        sql = """
            insert into users (email, phone, full_name, password_hash)
            values (%s, %s, %s, %s)
            returning user_id
        """
        try:
            self.cursor.execute(sql, (email, phone, full_name, password))
        except psycopg2.errors.UniqueViolation:
            return None
        return self.cursor.fetchone()["user_id"]

    def check_user(self, email, password):
        sql = """
            select user_id from users
            where email = %s and password_hash = %s and is_active = true
        """
        self.cursor.execute(sql, (email, password))
        row = self.cursor.fetchone()
        return row["user_id"] if row else None

    # Личный кабинет
    def get_user(self, user_id):
        sql = """
            select user_id, email, phone, full_name
            from users where user_id = %s
        """
        self.cursor.execute(sql, (user_id,))
        return self.cursor.fetchone()

    def update_user(self, user_id, email, phone, full_name):
        sql = """
            update users
            set email = %s, phone = %s, full_name = %s
            where user_id = %s
        """
        self.cursor.execute(sql, (email, phone, full_name, user_id))

    def update_password(self, user_id, old_password, new_password):
        sql = "select password_hash from users where user_id = %s"
        self.cursor.execute(sql, (user_id,))
        row = self.cursor.fetchone()
        if not row or row["password_hash"] != old_password:
            return False
        sql = "update users set password_hash = %s where user_id = %s"
        self.cursor.execute(sql, (new_password, user_id))
        return True

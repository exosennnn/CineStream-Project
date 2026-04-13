import mysql.connector
from mysql.connector import Error

# --- CONNECTION ---

def get_connection():
    """Establishes connection to the XAMPP MariaDB server."""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='cinestream_db'
        )
        return connection
    except Error as e:
        print(f"Error connecting to MariaDB: {e}")
        return None

# --- AUTH ---

def login_user(username, password):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, username, role FROM users WHERE username = %s AND password = %s",
                (username, password)
            )
            return cursor.fetchone()
        except Error as e:
            print(f"Login error: {e}")
            return None
        finally:
            conn.close()
    return None

# --- SIGN UP ---

def username_exists(username):
    """Returns True if the username is already taken."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM users WHERE username = %s",
                (username,)
            )
            return cursor.fetchone() is not None
        except Error as e:
            print(f"Username check error: {e}")
            return False
        finally:
            conn.close()
    return False

def email_exists(email):
    """Returns True if the email is already registered."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM users WHERE email = %s",
                (email,)
            )
            return cursor.fetchone() is not None
        except Error as e:
            print(f"Email check error: {e}")
            return False
        finally:
            conn.close()
    return False

def register_user(username, password, email, full_name, contact=''):
    """
    Registers a new customer user account.
    Also creates a matching entry in the customers table.
    Role is set to 'customer' by default.
    Returns True on success, False on failure.
    """
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()

            # Insert into users table
            cursor.execute(
                """INSERT INTO users (username, password, email, role)
                   VALUES (%s, %s, %s, 'customer')""",
                (username, password, email)
            )
            user_id = cursor.lastrowid

            # Also insert into customers table so booking history works
            cursor.execute(
                """INSERT INTO customers (name, contact, email, is_senior, is_pwd)
                   VALUES (%s, %s, %s, 0, 0)""",
                (full_name, contact, email)
            )

            conn.commit()
            return True
        except Error as e:
            print(f"Register user error: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    return False

# --- SCHEDULES ---

def fetch_schedules():
    conn = get_connection()
    schedules = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.id, m.title, s.show_time, h.name AS hall_name
            FROM schedules s
            JOIN movies m ON s.movie_id = m.id
            LEFT JOIN halls h ON s.hall_id = h.id
            WHERE s.is_deleted = 0 AND m.is_deleted = 0
            ORDER BY s.show_time ASC
        """)
        schedules = cursor.fetchall()
        conn.close()
    return schedules

def get_booked_seats(schedule_id):
    conn = get_connection()
    booked_seats = []
    if conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT seat_number FROM bookings WHERE schedule_id = %s AND is_deleted = 0",
            (schedule_id,)
        )
        booked_seats = [row[0] for row in cursor.fetchall()]
        conn.close()
    return booked_seats

def save_booking(schedule_id, customer_name, seat_number, price):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM bookings WHERE schedule_id = %s AND seat_number = %s AND is_deleted = 0",
                (schedule_id, seat_number)
            )
            if cursor.fetchone():
                return False
            cursor.execute(
                "INSERT INTO bookings (schedule_id, customer_name, seat_number, price) VALUES (%s, %s, %s, %s)",
                (schedule_id, customer_name, seat_number, price)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"Failed to save booking: {e}")
            return False
        finally:
            conn.close()
    return False

def fetch_all_tickets():
    conn = get_connection()
    tickets = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                s.id AS schedule_id,
                m.title AS movie_title,
                s.show_time,
                b.id AS ticket_id,
                b.seat_number,
                b.customer_name,
                b.price,
                b.booked_at
            FROM schedules s
            JOIN movies m ON s.movie_id = m.id
            LEFT JOIN bookings b ON s.id = b.schedule_id AND b.is_deleted = 0
            WHERE s.is_deleted = 0 AND m.is_deleted = 0
            ORDER BY b.booked_at IS NULL, b.booked_at ASC
        """)
        tickets = cursor.fetchall()
        conn.close()
    return tickets

def delete_ticket(ticket_id):
    """Soft deletes a ticket."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE bookings SET is_deleted = 1 WHERE id = %s", (ticket_id,))
            conn.commit()
            return True
        except Error as e:
            print(f"Error deleting ticket: {e}")
            return False
        finally:
            conn.close()
    return False

# --- MOVIE CRUD ---

def fetch_all_movies():
    conn = get_connection()
    movies = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, title, genre, duration, description FROM movies WHERE is_deleted = 0 ORDER BY title ASC"
        )
        movies = cursor.fetchall()
        conn.close()
    return movies

def insert_movie(title, genre, duration, description):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO movies (title, genre, duration, description) VALUES (%s, %s, %s, %s)",
                (title, genre, duration, description)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Insert movie error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_movie(movie_id, title, genre, duration, description):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE movies SET title=%s, genre=%s, duration=%s, description=%s WHERE id=%s AND is_deleted = 0",
                (title, genre, duration, description, movie_id)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Update movie error: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_movie(movie_id):
    """Soft deletes a movie."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE movies SET is_deleted = 1 WHERE id = %s", (movie_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Delete movie error: {e}")
            return False
        finally:
            conn.close()
    return False

# --- SCHEDULE CRUD ---

def fetch_all_schedules():
    conn = get_connection()
    schedules = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.id, m.title, s.show_time, h.name AS hall_name
            FROM schedules s
            JOIN movies m ON s.movie_id = m.id
            LEFT JOIN halls h ON s.hall_id = h.id
            WHERE s.is_deleted = 0 AND m.is_deleted = 0
            ORDER BY s.show_time ASC
        """)
        schedules = cursor.fetchall()
        conn.close()
    return schedules

def insert_schedule(movie_id, show_time, hall_id):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO schedules (movie_id, show_time, hall_id) VALUES (%s, %s, %s)",
                (movie_id, show_time, hall_id)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Insert schedule error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_schedule(schedule_id, movie_id, show_time, hall_id):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE schedules SET movie_id=%s, show_time=%s, hall_id=%s WHERE id=%s AND is_deleted = 0",
                (movie_id, show_time, hall_id, schedule_id)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Update schedule error: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_schedule(schedule_id):
    """Soft deletes a schedule and its bookings."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE bookings SET is_deleted = 1 WHERE schedule_id = %s", (schedule_id,))
            cursor.execute("UPDATE schedules SET is_deleted = 1 WHERE id = %s", (schedule_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Delete schedule error: {e}")
            return False
        finally:
            conn.close()
    return False

# --- CUSTOMER CRUD ---

def fetch_all_customers():
    conn = get_connection()
    customers = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, name, contact, email, is_senior, is_pwd FROM customers WHERE is_deleted = 0 ORDER BY name ASC"
        )
        customers = cursor.fetchall()
        conn.close()
    return customers

def fetch_customer_by_name(name):
    conn = get_connection()
    customers = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, name, contact, is_senior, is_pwd FROM customers WHERE name LIKE %s AND is_deleted = 0",
            (f"%{name}%",)
        )
        customers = cursor.fetchall()
        conn.close()
    return customers

def insert_customer(name, contact, email, is_senior, is_pwd):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO customers (name, contact, email, is_senior, is_pwd) VALUES (%s, %s, %s, %s, %s)",
                (name, contact, email, is_senior, is_pwd)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Insert customer error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_customer(customer_id, name, contact, email, is_senior, is_pwd):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE customers SET name=%s, contact=%s, email=%s, is_senior=%s, is_pwd=%s WHERE id=%s AND is_deleted = 0",
                (name, contact, email, is_senior, is_pwd, customer_id)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Update customer error: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_customer(customer_id):
    """Soft deletes a customer."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE customers SET is_deleted = 1 WHERE id = %s", (customer_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Delete customer error: {e}")
            return False
        finally:
            conn.close()
    return False

def fetch_customer_bookings(customer_id):
    """Returns all bookings for a customer by matching name."""
    conn = get_connection()
    bookings = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT name FROM customers WHERE id = %s", (customer_id,))
            customer = cursor.fetchone()
            if not customer:
                return []
            cursor.execute("""
                SELECT b.id AS ticket_id, m.title AS movie_title,
                       s.show_time, b.seat_number, b.price, b.booked_at
                FROM bookings b
                JOIN schedules s ON b.schedule_id = s.id
                JOIN movies m ON s.movie_id = m.id
                WHERE b.customer_name = %s AND b.is_deleted = 0
                ORDER BY b.booked_at DESC
            """, (customer['name'],))
            bookings = cursor.fetchall()
        except Exception as e:
            print(f"Fetch customer bookings error: {e}")
        finally:
            conn.close()
    return bookings

# --- SALES REPORT ---

def fetch_sales_by_date(date_str):
    conn = get_connection()
    records = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT b.id AS ticket_id, m.title AS movie_title,
                   s.show_time, b.seat_number, b.customer_name, b.price
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.id
            JOIN movies m ON s.movie_id = m.id
            WHERE DATE(b.booked_at) = %s AND b.is_deleted = 0
            ORDER BY b.booked_at ASC
        """, (date_str,))
        records = cursor.fetchall()
        conn.close()
    return records

# --- AUDIT LOG ---

def log_action(user_id, username, action, details=""):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO audit_log (user_id, username, action, details) VALUES (%s, %s, %s, %s)",
                (user_id, username, action, details)
            )
            conn.commit()
        except Exception as e:
            print(f"Audit log error: {e}")
        finally:
            conn.close()

def fetch_audit_log(date_str=None):
    conn = get_connection()
    records = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        if date_str:
            cursor.execute(
                "SELECT * FROM audit_log WHERE DATE(performed_at) = %s ORDER BY performed_at DESC",
                (date_str,)
            )
        else:
            cursor.execute("SELECT * FROM audit_log ORDER BY performed_at DESC LIMIT 500")
        records = cursor.fetchall()
        conn.close()
    return records

# --- SEAT LAYOUT ---

def fetch_seat_layout(hall_name='Hall 1'):
    conn = get_connection()
    seats = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT seat_code, category, is_blocked
            FROM seat_layout
            WHERE hall_name = %s
            ORDER BY seat_code ASC
        """, (hall_name,))
        seats = cursor.fetchall()
        conn.close()
    return seats

def fetch_seat_stats(schedule_id):
    conn = get_connection()
    stats = {'total': 0, 'booked': 0, 'available': 0}
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) as total FROM seat_layout WHERE is_active = 1")
        stats['total'] = cursor.fetchone()['total']
        cursor.execute(
            "SELECT COUNT(*) as booked FROM bookings WHERE schedule_id = %s AND is_deleted = 0",
            (schedule_id,)
        )
        stats['booked'] = cursor.fetchone()['booked']
        stats['available'] = stats['total'] - stats['booked']
        conn.close()
    return stats

def fetch_booked_seats_for_schedule(schedule_id):
    conn = get_connection()
    booked = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT seat_number, customer_name
            FROM bookings
            WHERE schedule_id = %s AND is_deleted = 0
        """, (schedule_id,))
        booked = cursor.fetchall()
        conn.close()
    return booked

def save_multiple_bookings(schedule_id, customer_name, seats, price_per_seat):
    conn = get_connection()
    ticket_ids = []
    if conn:
        try:
            cursor = conn.cursor()
            for seat_code, category, price in seats:
                cursor.execute(
                    "SELECT id FROM bookings WHERE schedule_id=%s AND seat_number=%s AND is_deleted = 0",
                    (schedule_id, seat_code)
                )
                if cursor.fetchone():
                    conn.rollback()
                    return False, []
                cursor.execute("""
                    INSERT INTO bookings (schedule_id, customer_name, seat_number, price, seat_category)
                    VALUES (%s, %s, %s, %s, %s)
                """, (schedule_id, customer_name, seat_code, price, category))
                ticket_ids.append(cursor.lastrowid)
            conn.commit()
            return True, ticket_ids
        except Exception as e:
            print(f"Save multiple bookings error: {e}")
            conn.rollback()
            return False, []
        finally:
            conn.close()
    return False, []

# --- PROMO CODES ---

def fetch_promo_code(code):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM promo_codes WHERE code = %s", (code,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Fetch promo error: {e}")
            return None
        finally:
            conn.close()
    return None

def increment_promo_usage(code):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE promo_codes SET used_count = used_count + 1 WHERE code = %s", (code,)
            )
            conn.commit()
        except Exception as e:
            print(f"Increment promo error: {e}")
        finally:
            conn.close()

def save_multiple_bookings_with_payment(schedule_id, customer_name, seats, payment_info, user_id=None, customer_email=None):
    conn = get_connection()
    ticket_ids = []
    if conn:
        try:
            cursor = conn.cursor()
            for seat_code, category, price in seats:
                cursor.execute(
                    "SELECT id FROM bookings WHERE schedule_id=%s AND seat_number=%s AND is_deleted = 0",
                    (schedule_id, seat_code)
                )
                if cursor.fetchone():
                    conn.rollback()
                    return False, []
                cursor.execute("""
                    INSERT INTO bookings
                    (schedule_id, customer_name, seat_number, price, seat_category,
                     payment_method, booking_fee, promo_code, amount_tendered, change_amount,
                     user_id, customer_email)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    schedule_id, customer_name, seat_code, price, category,
                    payment_info['payment_method'],
                    payment_info['booking_fee'] / len(seats),
                    payment_info['promo_code'],
                    payment_info['amount_tendered'],
                    payment_info['change_amount'],
                    user_id,
                    customer_email
                ))
                ticket_ids.append(cursor.lastrowid)
            conn.commit()
            if payment_info.get('promo_code'):
                increment_promo_usage(payment_info['promo_code'])
            return True, ticket_ids
        except Exception as e:
            print(f"Save bookings with payment error: {e}")
            conn.rollback()
            return False, []
        finally:
            conn.close()
    return False, []

# --- PROMO CRUD ---

def fetch_all_promos():
    conn = get_connection()
    promos = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM promo_codes WHERE is_deleted = 0 ORDER BY id ASC")
        promos = cursor.fetchall()
        conn.close()
    return promos

def insert_promo(code, discount_type, discount_value, min_purchase, usage_limit, is_active):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO promo_codes (code, discount_type, discount_value, min_purchase, usage_limit, is_active)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (code, discount_type, discount_value, min_purchase, usage_limit, is_active))
            conn.commit()
            return True
        except Exception as e:
            print(f"Insert promo error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_promo(promo_id, code, discount_type, discount_value, min_purchase, usage_limit, is_active):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE promo_codes SET code=%s, discount_type=%s, discount_value=%s,
                min_purchase=%s, usage_limit=%s, is_active=%s WHERE id=%s
            """, (code, discount_type, discount_value, min_purchase, usage_limit, is_active, promo_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Update promo error: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_promo(promo_id):
    """Soft deletes a promo code."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE promo_codes SET is_deleted = 1 WHERE id = %s", (promo_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Delete promo error: {e}")
            return False
        finally:
            conn.close()
    return False

# --- CUSTOMER PROFILE & LOYALTY ---

def fetch_customer_full(customer_id):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT id, name, contact, email, is_senior, is_pwd,
                       loyalty_points, total_spent, member_since
                FROM customers WHERE id = %s AND is_deleted = 0
            """, (customer_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Fetch customer full error: {e}")
            return None
        finally:
            conn.close()
    return None

def fetch_customer_bookings_full(customer_id):
    conn = get_connection()
    bookings = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT b.id AS ticket_id, m.title AS movie_title,
                       s.show_time, b.seat_number, b.price,
                       b.payment_method, b.booked_at
                FROM bookings b
                JOIN schedules s ON b.schedule_id = s.id
                JOIN movies m ON s.movie_id = m.id
                WHERE b.customer_id = %s AND b.is_deleted = 0
                ORDER BY b.booked_at DESC
            """, (customer_id,))
            bookings = cursor.fetchall()
        except Exception as e:
            print(f"Fetch customer bookings error: {e}")
        finally:
            conn.close()
    return bookings

def fetch_loyalty_log(customer_id):
    conn = get_connection()
    logs = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT points, reason, created_at
                FROM loyalty_log
                WHERE customer_id = %s
                ORDER BY created_at DESC
            """, (customer_id,))
            logs = cursor.fetchall()
        except Exception as e:
            print(f"Fetch loyalty log error: {e}")
        finally:
            conn.close()
    return logs

def add_loyalty_points(customer_id, points, reason):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE customers SET loyalty_points = loyalty_points + %s WHERE id = %s AND is_deleted = 0",
                (points, customer_id)
            )
            cursor.execute(
                "INSERT INTO loyalty_log (customer_id, points, reason) VALUES (%s, %s, %s)",
                (customer_id, points, reason)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Add loyalty points error: {e}")
            return False
        finally:
            conn.close()
    return False

def redeem_loyalty_points(customer_id, points):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE customers SET loyalty_points = loyalty_points - %s WHERE id = %s AND loyalty_points >= %s AND is_deleted = 0",
                (points, customer_id, points)
            )
            if cursor.rowcount == 0:
                return False
            cursor.execute(
                "INSERT INTO loyalty_log (customer_id, points, reason) VALUES (%s, %s, %s)",
                (customer_id, -points, f"Redeemed {points} points")
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Redeem loyalty points error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_customer_spending(customer_id, amount):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            points_earned = int(amount)
            cursor.execute("""
                UPDATE customers
                SET total_spent = total_spent + %s,
                    loyalty_points = loyalty_points + %s
                WHERE id = %s AND is_deleted = 0
            """, (amount, points_earned, customer_id))
            cursor.execute(
                "INSERT INTO loyalty_log (customer_id, points, reason) VALUES (%s, %s, %s)",
                (customer_id, points_earned, f"Earned from booking ₱{amount:.2f}")
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Update customer spending error: {e}")
            return False
        finally:
            conn.close()
    return False

def search_customer_for_booking(name):
    conn = get_connection()
    customers = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT id, name, contact, is_senior, is_pwd, loyalty_points, total_spent
                FROM customers WHERE name LIKE %s AND is_deleted = 0
                ORDER BY name ASC
            """, (f"%{name}%",))
            customers = cursor.fetchall()
        except Exception as e:
            print(f"Search customer error: {e}")
        finally:
            conn.close()
    return customers

# --- MOVIE FULL CRUD ---

def fetch_all_movies_full():
    conn = get_connection()
    movies = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT id, title, genre, duration, description,
                       director, cast_members, format, age_rating,
                       status, trailer_url, poster_path, release_date
                FROM movies WHERE is_deleted = 0 ORDER BY title ASC
            """)
            movies = cursor.fetchall()
        except Exception as e:
            print(f"Fetch all movies full error: {e}")
        finally:
            conn.close()
    return movies

def fetch_movie_full(movie_id):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT id, title, genre, duration, description,
                       director, cast_members, format, age_rating,
                       status, trailer_url, poster_path, release_date
                FROM movies WHERE id = %s AND is_deleted = 0
            """, (movie_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Fetch movie full error: {e}")
            return None
        finally:
            conn.close()
    return None

def insert_movie_full(data):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO movies
                (title, genre, duration, description, director, cast_members,
                 format, age_rating, status, trailer_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                data['title'], data['genre'], data['duration'],
                data['description'], data['director'], data['cast_members'],
                data['format'], data['age_rating'], data['status'],
                data['trailer_url']
            ))
            conn.commit()
            return True
        except Exception as e:
            print(f"Insert movie full error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_movie_full(movie_id, data):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE movies SET
                title=%s, genre=%s, duration=%s, description=%s,
                director=%s, cast_members=%s, format=%s,
                age_rating=%s, status=%s, trailer_url=%s
                WHERE id=%s AND is_deleted = 0
            """, (
                data['title'], data['genre'], data['duration'],
                data['description'], data['director'], data['cast_members'],
                data['format'], data['age_rating'], data['status'],
                data['trailer_url'], movie_id
            ))
            conn.commit()
            return True
        except Exception as e:
            print(f"Update movie full error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_movie_poster(movie_id, poster_path):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE movies SET poster_path = %s WHERE id = %s AND is_deleted = 0",
                (poster_path, movie_id)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Update poster error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_movie_trailer_url(movie_id, trailer_url):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE movies SET trailer_url = %s WHERE id = %s AND is_deleted = 0",
                (trailer_url, movie_id)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Update trailer URL error: {e}")
            return False
        finally:
            conn.close()
    return False

def fetch_schedules_for_movie(movie_id):
    conn = get_connection()
    schedules = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.id, s.show_time, h.name AS hall_name,
                (SELECT COUNT(*) FROM seat_layout WHERE hall_name = h.name) -
                (SELECT COUNT(*) FROM bookings WHERE schedule_id = s.id AND is_deleted = 0) AS available_seats
            FROM schedules s
            LEFT JOIN halls h ON s.hall_id = h.id
            WHERE s.movie_id = %s AND s.is_deleted = 0
            ORDER BY s.show_time ASC
        """, (movie_id,))
        schedules = cursor.fetchall()
        conn.close()
    return schedules

# --- HALL CRUD ---

def fetch_all_halls():
    conn = get_connection()
    halls = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM halls WHERE is_deleted = 0 ORDER BY id ASC")
        halls = cursor.fetchall()
        conn.close()
    return halls

def insert_hall(name, capacity, hall_type, is_active):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO halls (name, capacity, hall_type, is_active) VALUES (%s,%s,%s,%s)",
                (name, capacity, hall_type, is_active)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Insert hall error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_hall(hall_id, name, capacity, hall_type, is_active):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE halls SET name=%s, capacity=%s, hall_type=%s, is_active=%s WHERE id=%s",
                (name, capacity, hall_type, is_active, hall_id)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Update hall error: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_hall(hall_id):
    """Soft deletes a hall."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE halls SET is_deleted = 1 WHERE id = %s", (hall_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Delete hall error: {e}")
            return False
        finally:
            conn.close()
    return False

# --- PRICING RULES CRUD ---

def fetch_all_pricing_rules():
    conn = get_connection()
    rules = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM pricing_rules WHERE is_deleted = 0 ORDER BY day_type, time_slot ASC")
            rules = cursor.fetchall()
        except Exception as e:
            print(f"Fetch pricing rules error: {e}")
        finally:
            conn.close()
    return rules

def get_dynamic_price(base_price, show_time):
    import datetime
    if isinstance(show_time, str):
        try:
            show_time = datetime.datetime.strptime(show_time[:19], "%Y-%m-%d %H:%M:%S")
        except Exception:
            return base_price

    day_type = 'weekend' if show_time.weekday() >= 5 else 'weekday'
    hour = show_time.hour
    if hour < 12:
        time_slot = 'morning'
    elif hour < 17:
        time_slot = 'afternoon'
    elif hour < 21:
        time_slot = 'evening'
    else:
        time_slot = 'midnight'

    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT multiplier FROM pricing_rules
                WHERE day_type=%s AND time_slot=%s AND is_active=1 LIMIT 1
            """, (day_type, time_slot))
            rule = cursor.fetchone()
            if rule:
                return round(float(base_price) * float(rule['multiplier']), 2)
        except Exception as e:
            print(f"Get dynamic price error: {e}")
        finally:
            conn.close()
    return base_price

def insert_pricing_rule(rule_name, day_type, time_slot, multiplier, is_active):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO pricing_rules (rule_name, day_type, time_slot, multiplier, is_active)
                VALUES (%s,%s,%s,%s,%s)
            """, (rule_name, day_type, time_slot, multiplier, is_active))
            conn.commit()
            return True
        except Exception as e:
            print(f"Insert pricing rule error: {e}")
            return False
        finally:
            conn.close()
    return False

def update_pricing_rule(rule_id, rule_name, day_type, time_slot, multiplier, is_active):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE pricing_rules
                SET rule_name=%s, day_type=%s, time_slot=%s, multiplier=%s, is_active=%s
                WHERE id=%s
            """, (rule_name, day_type, time_slot, multiplier, is_active, rule_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Update pricing rule error: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_pricing_rule(rule_id):
    """Soft deletes a pricing rule."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE pricing_rules SET is_deleted = 1 WHERE id = %s", (rule_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Delete pricing rule error: {e}")
            return False
        finally:
            conn.close()
    return False

# --- ADMIN REPORTS ---

def fetch_overview_report(date_from, date_to):
    conn = get_connection()
    data = {'avg_occupancy': 0}
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT AVG(
                    (SELECT COUNT(*) FROM bookings WHERE schedule_id = s.id AND is_deleted = 0) /
                    NULLIF((SELECT COUNT(*) FROM seat_layout WHERE hall_name = 'Hall 1'), 0) * 100
                ) AS avg_occupancy
                FROM schedules s
                WHERE DATE(s.show_time) BETWEEN %s AND %s AND s.is_deleted = 0
            """, (date_from, date_to))
            result = cursor.fetchone()
            if result:
                data['avg_occupancy'] = float(result['avg_occupancy'] or 0)
        except Exception as e:
            print(f"Fetch overview error: {e}")
        finally:
            conn.close()
    return data

def fetch_daily_breakdown(date_from, date_to):
    conn = get_connection()
    records = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    DATE(b.booked_at) AS date,
                    COUNT(b.id) AS tickets,
                    COALESCE(SUM(b.price), 0) AS revenue,
                    (
                        SELECT m2.title FROM bookings b2
                        JOIN schedules s2 ON b2.schedule_id = s2.id
                        JOIN movies m2 ON s2.movie_id = m2.id
                        WHERE DATE(b2.booked_at) = DATE(b.booked_at) AND b2.is_deleted = 0
                        GROUP BY m2.title ORDER BY COUNT(*) DESC LIMIT 1
                    ) AS top_movie,
                    (COUNT(b.id) /
                     NULLIF((SELECT COUNT(*) FROM seat_layout WHERE hall_name='Hall 1'), 0) * 100
                    ) AS occupancy
                FROM bookings b
                WHERE DATE(b.booked_at) BETWEEN %s AND %s AND b.is_deleted = 0
                GROUP BY DATE(b.booked_at)
                ORDER BY date ASC
            """, (date_from, date_to))
            records = cursor.fetchall()
        except Exception as e:
            print(f"Fetch daily breakdown error: {e}")
        finally:
            conn.close()
    return records

def fetch_occupancy_by_date(date_str):
    conn = get_connection()
    records = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT m.title AS movie_title, s.show_time,
                       COUNT(b.id) AS booked,
                       (SELECT COUNT(*) FROM seat_layout WHERE hall_name='Hall 1') AS total_seats,
                       COALESCE(SUM(b.price), 0) AS revenue
                FROM schedules s
                JOIN movies m ON s.movie_id = m.id
                LEFT JOIN bookings b ON b.schedule_id = s.id AND b.is_deleted = 0
                WHERE DATE(s.show_time) = %s AND s.is_deleted = 0
                GROUP BY s.id, m.title, s.show_time
                ORDER BY s.show_time ASC
            """, (date_str,))
            records = cursor.fetchall()
        except Exception as e:
            print(f"Fetch occupancy error: {e}")
        finally:
            conn.close()
    return records

def fetch_best_sellers():
    conn = get_connection()
    records = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT m.title AS movie_title,
                       COUNT(b.id) AS tickets_sold,
                       COALESCE(SUM(b.price), 0) AS revenue,
                       COUNT(b.id) /
                       NULLIF((SELECT COUNT(*) FROM seat_layout WHERE hall_name='Hall 1'), 0) * 100
                       AS occupancy
                FROM movies m
                LEFT JOIN schedules s ON s.movie_id = m.id AND s.is_deleted = 0
                LEFT JOIN bookings b ON b.schedule_id = s.id AND b.is_deleted = 0
                WHERE m.is_deleted = 0
                GROUP BY m.id, m.title
                ORDER BY tickets_sold DESC
                LIMIT 20
            """)
            records = cursor.fetchall()
        except Exception as e:
            print(f"Fetch best sellers error: {e}")
        finally:
            conn.close()
    return records

def fetch_eod_data(date_str):
    conn = get_connection()
    data = {}
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT COUNT(b.id) AS total_tickets,
                       COALESCE(SUM(b.price), 0) AS total_revenue,
                       COUNT(DISTINCT b.schedule_id) AS total_bookings
                FROM bookings b
                WHERE DATE(b.booked_at) = %s AND b.is_deleted = 0
            """, (date_str,))
            data.update(cursor.fetchone())

            cursor.execute("""
                SELECT AVG(
                    (SELECT COUNT(*) FROM bookings WHERE schedule_id = s.id AND is_deleted = 0) /
                    NULLIF((SELECT COUNT(*) FROM seat_layout WHERE hall_name='Hall 1'), 0) * 100
                ) AS avg_occupancy
                FROM schedules s WHERE DATE(s.show_time) = %s AND s.is_deleted = 0
            """, (date_str,))
            occ = cursor.fetchone()
            data['avg_occupancy'] = float(occ['avg_occupancy'] or 0)

            cursor.execute("""
                SELECT m.title, COUNT(b.id) AS tickets, COALESCE(SUM(b.price), 0) AS revenue
                FROM bookings b
                JOIN schedules s ON b.schedule_id = s.id
                JOIN movies m ON s.movie_id = m.id
                WHERE DATE(b.booked_at) = %s AND b.is_deleted = 0
                GROUP BY m.id, m.title ORDER BY tickets DESC
            """, (date_str,))
            data['movies'] = cursor.fetchall()

            cursor.execute("""
                SELECT payment_method, COUNT(*) AS count, COALESCE(SUM(price), 0) AS amount
                FROM bookings WHERE DATE(booked_at) = %s AND is_deleted = 0
                GROUP BY payment_method
            """, (date_str,))
            data['payments'] = cursor.fetchall()

        except Exception as e:
            print(f"Fetch EOD data error: {e}")
        finally:
            conn.close()
    return data

def save_eod_report(date_str, total_tickets, total_revenue, total_bookings, generated_by):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO eod_reports
                (report_date, total_tickets, total_revenue, total_bookings, generated_by)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                total_tickets=%s, total_revenue=%s,
                total_bookings=%s, generated_by=%s,
                generated_at=NOW()
            """, (date_str, total_tickets, total_revenue, total_bookings, generated_by,
                  total_tickets, total_revenue, total_bookings, generated_by))
            conn.commit()
            return True
        except Exception as e:
            print(f"Save EOD error: {e}")
            return False
        finally:
            conn.close()
    return False

def fetch_eod_history():
    conn = get_connection()
    records = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM eod_reports ORDER BY report_date DESC LIMIT 30")
            records = cursor.fetchall()
        except Exception as e:
            print(f"Fetch EOD history error: {e}")
        finally:
            conn.close()
    return records

# --- USER / PASSWORD RESET ---

def fetch_user_by_username_or_email(identifier):
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username = %s OR email = %s",
            (identifier, identifier)
        )
        user = cursor.fetchone()
        conn.close()
        return user
    return None

def update_user_password(user_id, new_password):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET password = %s WHERE id = %s", (new_password, user_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Update password error: {e}")
            return False
        finally:
            conn.close()
    return False

# --- BOOKINGS BY USER / EMAIL ---

def fetch_bookings_by_user_id(user_id):
    conn = get_connection()
    bookings = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT b.id AS ticket_id, m.title AS movie_title, s.show_time,
                   b.seat_number, b.price, b.booked_at
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.id
            JOIN movies m ON s.movie_id = m.id
            WHERE b.user_id = %s AND b.is_deleted = 0
            ORDER BY b.booked_at DESC
        """, (user_id,))
        bookings = cursor.fetchall()
        conn.close()
    return bookings

def fetch_bookings_by_customer_email(email):
    conn = get_connection()
    bookings = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT b.id AS ticket_id, m.title AS movie_title, s.show_time,
                   b.seat_number, b.price, b.booked_at
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.id
            JOIN movies m ON s.movie_id = m.id
            WHERE b.customer_email = %s AND b.is_deleted = 0
            ORDER BY b.booked_at DESC
        """, (email,))
        bookings = cursor.fetchall()
        conn.close()
    return bookings

# --- SEAT LAYOUT BULK OPS ---

def insert_seat_layout_bulk(seats: list) -> bool:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT INTO seat_layout (hall_name, seat_code, category, is_blocked) VALUES (%s, %s, %s, %s)",
            seats
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[insert_seat_layout_bulk] Error: {e}")
        return False

def delete_seat_layout_for_hall(hall_name: str) -> bool:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM seat_layout WHERE hall_name = %s", (hall_name,))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[delete_seat_layout_for_hall] Error: {e}")
        return False
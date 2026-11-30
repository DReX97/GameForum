
import sqlite3
from flask import render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from .database import get_connection


def register_auth_routes(app):

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        error = None
        registered = False

        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')

            if not username or not password:
                error = "Username and password are required."
                app.logger.warning("Registration rejected: missing fields.")
            elif len(password) < 15:
                error = "Password must be at least 15 characters."
                app.logger.warning("Registration rejected: password too short.")
            else:
                conn = get_connection()

                try:
                    password_hash = generate_password_hash(password)

                    conn.execute(
                        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                        (username, password_hash)
                    )
                    conn.commit()
                    registered = True
                    app.logger.info("User registration successful")

                except sqlite3.IntegrityError:
                    error = "Username already exists."
                    app.logger.warning("Registration rejected: duplicate username.")

                finally:
                    conn.close()

        return render_template('register.html', error=error, registered=registered)


    #Authenticate the user
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        error = None

        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')

            conn = get_connection()
            user = conn.execute("SELECT * FROM users WHERE username = ?",
                (username,)).fetchone()
            conn.close()

            if user is None or not check_password_hash( user['password_hash'], password):
                error = "Invalid username or password."
                app.logger.warning("Failed login attempt")
            else:
                session.clear()
                session['user_id'] = user['id']
                session['username'] = user['username']

                app.logger.info("Successful login: user ID %s", user['id'])

                return redirect(url_for('home'))

        return render_template('login.html', error=error)

    #Log the user out
    @app.route('/logout', methods=['POST'])
    def logout():
        if 'user_id' in session:
            app.logger.info("Successful logout: user ID %s",
                            session['user_id'])
        session.clear()
        return redirect(url_for('home'))

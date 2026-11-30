from flask import render_template, session, request, redirect, url_for, abort
from .database import get_connection

def register_routes(app):
    #display the homepage and handle discussion searches
    @app.route('/')
    def home():
        search = request.args.get('search', '').strip()
        conn = get_connection()

        if search:
            #use parameterised queries to prevent SQL injection
            threads = conn.execute(
                "SELECT * FROM threads WHERE title LIKE ? OR category LIKE ?",
                ('%' + search + '%', '%' + search + '%')
            ).fetchall()
        else:
            #retrieve all discussions when no search term is provided
            threads = conn.execute(
                "SELECT * FROM threads"
            ).fetchall()

        conn.close()

        return render_template(
            'index.html',
            username=session.get('username'),
            threads=threads,
            search=search
        )

    #allow authenticated users to create discussions
    @app.route('/threads/new', methods=['GET', 'POST'])
    def create_thread():

        #prevent unauthenticated users from creating discussions
        if 'user_id' not in session:
            app.logger.warning("unauthorised access: create discussions")
            return redirect(url_for('login'))

        error = None

        categories = (
            'General', 'RPG', 'PC Gaming', 'FPS', 'Strategy',
            'Console', 'Horror', 'Adventure', 'Puzzle'
        )

        if request.method == 'POST':
            title = request.form.get('title', '').strip()
            category = request.form.get('category', '').strip()
            content = request.form.get('content', '').strip()

            # Validate user input on the server
            if not title or len(title) > 120:
                error = "Please enter a valid title."
                app.logger.warning("Discussion rejected: invalid title")
            elif category not in categories:
                error = "Please select a valid category."
                app.logger.warning("Discussion rejected: invalid category")
            elif not content or len(content) > 2000:
                error = "Please enter valid discussion content."
                app.logger.warning("Discussion rejected: invalid content")
            else:
                conn = get_connection()

                #safely insert the discussion using SQL parameters
                conn.execute(
                    "INSERT INTO threads (title, category, content) VALUES (?, ?, ?)",
                    (title, category, content)
                )

                conn.commit()
                conn.close()

                return redirect(url_for('home'))

        return render_template('create_thread.html', error=error, categories=categories)

    #Display an individual discussion and handle comments
    @app.route('/threads/<int:thread_id>', methods=['GET', 'POST'])
    def view_thread(thread_id):
        error = None
        conn = get_connection()

        try:
            # Retrieve the requested discussion
            thread = conn.execute(
                "SELECT * FROM threads WHERE id = ?",
                (thread_id,)
            ).fetchone()

            # Return 404 if the discussion does not exist
            if thread is None:
                abort(404)

            if request.method == 'POST':

                #only authenticated users can submit comments
                if 'user_id' not in session:
                    app.logger.warning("Unauthorised access: submit comment")
                    return redirect(url_for('login'))

                content = request.form.get('content', '').strip()

                #validate comment content on the server
                if not content or len(content) > 1000:
                    error = "Please enter a valid comment."
                    app.logger.warning("Comment rejected: invalid content")
                else:
                    # Safely store the comment using SQL parameters
                    conn.execute(
                        "INSERT INTO comments (thread_id, user_id, content) VALUES (?, ?, ?)",
                        (thread_id, session['user_id'], content)
                    )

                    conn.commit()

                    return redirect(url_for(
                        'view_thread', thread_id=thread_id
                    ))

            #retrieve comments and their authors
            comments = conn.execute("""
                SELECT comments.content, users.username
                FROM comments
                JOIN users ON comments.user_id = users.id
                WHERE comments.thread_id = ?
            """, (thread_id,)).fetchall()

        finally:
            conn.close()

        return render_template(
            'thread.html',
            thread=thread,
            comments=comments,
            username=session.get('username'),
            error=error
        )


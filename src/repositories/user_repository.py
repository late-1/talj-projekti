from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from config import db
from entities.user import User
from util import UserInputError


def create_user(username, password, is_admin=False):
    sql = text(
        "INSERT INTO users (username, password_hash, is_admin) "
        "VALUES (:username, :password_hash, :is_admin)"
    )
    params = {
        "username": username,
        "password_hash": generate_password_hash(password),
        "is_admin": int(is_admin),
    }

    try:
        result = db.session.execute(sql, params)
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise UserInputError("Username already in use, pick another one") from error

    return User(result.lastrowid, username, is_admin)


def get_user(user_id):
    sql = text("SELECT id, username, is_admin FROM users WHERE id = :id")
    row = db.session.execute(sql, {"id": user_id}).fetchone()
    return User(*row) if row else None


def get_user_by_username(username):
    sql = text("SELECT id, username, is_admin FROM users WHERE username = :username")
    row = db.session.execute(sql, {"username": username}).fetchone()
    return User(*row) if row else None


def get_users():
    """All users in the order of their usernames, with the number of their references"""
    sql = text(
        "SELECT users.id, users.username, users.is_admin, COUNT(bib_references.id) "
        "FROM users LEFT JOIN bib_references ON bib_references.user_id = users.id "
        "GROUP BY users.id ORDER BY users.username"
    )
    return [(User(*row[:3]), row[3]) for row in db.session.execute(sql).fetchall()]


def check_login(username, password):
    """Returns the user when the credentials are correct, otherwise None"""
    sql = text(
        "SELECT id, username, password_hash, is_admin FROM users WHERE username = :username"
    )
    row = db.session.execute(sql, {"username": username}).fetchone()

    if not row or not check_password_hash(row[2], password):
        return None

    return User(row[0], row[1], row[3])


def check_password(user_id, password):
    """Whether the password is the user's current password"""
    sql = text("SELECT password_hash FROM users WHERE id = :id")
    row = db.session.execute(sql, {"id": user_id}).fetchone()
    return bool(row) and check_password_hash(row[0], password)


def change_password(user_id, password):
    sql = text("UPDATE users SET password_hash = :password_hash WHERE id = :id")
    db.session.execute(sql, {"id": user_id, "password_hash": generate_password_hash(password)})
    db.session.commit()


def delete_user(user_id):
    """
    Deletes the user with all the references and tags of the user, all or
    nothing. The tags of the references go with the references.
    """
    params = {"id": user_id}
    try:
        db.session.execute(text("DELETE FROM bib_references WHERE user_id = :id"), params)
        db.session.execute(text("DELETE FROM tags WHERE user_id = :id"), params)
        db.session.execute(text("DELETE FROM users WHERE id = :id"), params)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

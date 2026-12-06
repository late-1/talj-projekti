"""
Creates an administrator, or sets a new password for one.

Usage: uv run python src/admin.py <username>

The password is asked twice without showing it, so it never ends up in the
code, the configuration or the shell history. An administrator manages the
users on the users page and has no references, so an ordinary user cannot
be made an administrator.
"""
import sys
from getpass import getpass

from config import app
from db_helper import setup_db_if_missing
from repositories import user_repository
from util import UserInputError, validate_password, validate_username


def set_admin(username, password, password_confirmation):
    """Creates the administrator or changes its password; returns what was done"""
    validate_username(username)
    validate_password(password, password_confirmation)
    user = user_repository.get_user_by_username(username)
    if user is None:
        user_repository.create_user(username, password, is_admin=True)
        return f"Administrator {username} created"
    if not user.is_admin:
        raise UserInputError(f"{username} is an ordinary user and cannot be made an administrator")
    user_repository.change_password(user.id, password)
    return f"New password set for the administrator {username}"


def main(arguments, ask=getpass):
    if len(arguments) != 1:
        print("Usage: uv run python src/admin.py <username>", file=sys.stderr)
        return 2
    password = ask("Password: ")
    password_confirmation = ask("Password again: ")
    with app.app_context():
        # the database of a new installation may not have the tables yet
        setup_db_if_missing()
        try:
            print(set_admin(arguments[0].strip(), password, password_confirmation))
        except UserInputError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

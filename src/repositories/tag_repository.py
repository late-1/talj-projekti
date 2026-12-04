"""
Tags of references. Every user has their own tags. A tag exists only while
it is on at least one reference: delete_unused_tags removes the others, and
it is called whenever a tag can lose its last reference (a tag is removed,
the tags of a reference are replaced, or references are deleted).
Tags are listed the most used first, and tags used equally often by name.
"""
from sqlalchemy import bindparam, text

from config import db

# how many references of the user each tag is on
USES = (
    "(SELECT tag_id, COUNT(*) AS uses FROM reference_tags GROUP BY tag_id) AS tag_uses"
)

OWN_REFERENCE = "SELECT id FROM bib_references WHERE id = :reference_id AND user_id = :user_id"


def get_tags(user_id):
    """The tags of the user, the most used first"""
    sql = text(
        f"SELECT tags.name FROM tags JOIN {USES} ON tag_uses.tag_id = tags.id "
        "WHERE tags.user_id = :user_id ORDER BY tag_uses.uses DESC, tags.name"
    )
    return [row[0] for row in db.session.execute(sql, {"user_id": user_id}).fetchall()]


def get_tags_of_references(user_id, reference_ids):
    """
    The tags of the given references of the user:
    reference id -> tags, the most used first
    """
    if not reference_ids:
        return {}
    sql = text(
        "SELECT reference_tags.reference_id, tags.name FROM reference_tags "
        "JOIN tags ON tags.id = reference_tags.tag_id "
        f"JOIN {USES} ON tag_uses.tag_id = tags.id "
        "WHERE tags.user_id = :user_id AND reference_tags.reference_id IN :ids "
        "ORDER BY tag_uses.uses DESC, tags.name"
    ).bindparams(bindparam("ids", expanding=True))
    result = db.session.execute(sql, {"user_id": user_id, "ids": list(reference_ids)})
    tags = {}
    for reference_id, name in result.fetchall():
        tags.setdefault(reference_id, []).append(name)
    return tags


def add_tags_to(user_id, references):
    """Sets reference.tags of each reference; returns the references"""
    tags = get_tags_of_references(user_id, [reference.id for reference in references])
    for reference in references:
        reference.tags = tags.get(reference.id, [])
    return references


def _is_own_reference(user_id, reference_id):
    params = {"reference_id": reference_id, "user_id": user_id}
    return db.session.execute(text(OWN_REFERENCE), params).fetchone() is not None


def _attach(user_id, reference_id, name):
    """Puts a validated tag on a reference; the tag is created when the user has none"""
    params = {"user_id": user_id, "reference_id": reference_id, "name": name}
    db.session.execute(text(
        "INSERT INTO tags (user_id, name) VALUES (:user_id, :name) "
        "ON CONFLICT (user_id, name) DO NOTHING"
    ), params)
    db.session.execute(text(
        "INSERT OR IGNORE INTO reference_tags (reference_id, tag_id) "
        "SELECT :reference_id, id FROM tags WHERE user_id = :user_id AND name = :name"
    ), params)


def delete_unused_tags(user_id):
    """Removes the tags of the user that are not on any reference. Does not commit."""
    db.session.execute(text(
        "DELETE FROM tags WHERE user_id = :user_id "
        "AND id NOT IN (SELECT tag_id FROM reference_tags)"
    ), {"user_id": user_id})


def set_tags(user_id, reference_id, names):
    """
    Replaces the tags of a reference of the user with the given validated tags.
    Returns False when the user has no such reference.
    """
    if not _is_own_reference(user_id, reference_id):
        return False
    db.session.execute(
        text("DELETE FROM reference_tags WHERE reference_id = :reference_id"),
        {"reference_id": reference_id},
    )
    for name in names:
        _attach(user_id, reference_id, name)
    delete_unused_tags(user_id)
    db.session.commit()
    return True


def add_tags_to_references(user_id, reference_ids, names):
    """
    Puts the validated tags on every given reference of the user at once;
    the tags a reference already has are kept. Others' references are skipped.
    Returns how many references got the tags.
    """
    count = 0
    for reference_id in reference_ids:
        if _is_own_reference(user_id, reference_id):
            for name in names:
                _attach(user_id, reference_id, name)
            count += 1
    db.session.commit()
    return count


def add_tag(user_id, reference_id, name):
    """
    Puts a validated tag on a reference of the user.
    Returns False when the user has no such reference.
    """
    if not _is_own_reference(user_id, reference_id):
        return False
    _attach(user_id, reference_id, name)
    db.session.commit()
    return True


def remove_tag(user_id, reference_id, name):
    """
    Takes a tag off a reference of the user. The tag itself is removed when
    no other reference has it. Returns False when the reference did not have it.
    """
    result = db.session.execute(text(
        "DELETE FROM reference_tags WHERE reference_id = :reference_id "
        f"AND reference_id IN ({OWN_REFERENCE}) "
        "AND tag_id IN (SELECT id FROM tags WHERE user_id = :user_id AND name = :name)"
    ), {"user_id": user_id, "reference_id": reference_id, "name": name})
    delete_unused_tags(user_id)
    db.session.commit()
    return result.rowcount > 0

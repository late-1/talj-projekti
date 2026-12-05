import re
import unicodedata

from reference_types import ENTRY_TYPES, FIELDS, LONG_FIELDS, fields_of

USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 30
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 100

USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_.-]+")

FIELD_MAX_LENGTH = 200
LONG_FIELD_MAX_LENGTH = 1000
CITE_KEY_MAX_LENGTH = 50
# the DOI or link of the add page, which is not saved
DOI_QUERY_MAX_LENGTH = 1000
NOTES_MAX_LENGTH = 5000
TAG_MAX_LENGTH = 30
TAGS_MAX = 20
SEARCH_MAX_LENGTH = 200
SEARCH_MAX_WORDS = 20
SELECTED_MAX = 500

YEAR_PATTERN = re.compile(r"[0-9]{4}")
CITE_KEY_PATTERN = re.compile(r"[A-Za-z0-9_:.+/-]+")


class UserInputError(Exception):
    pass


def validate_username(username):
    if not USERNAME_MIN_LENGTH <= len(username) <= USERNAME_MAX_LENGTH:
        raise UserInputError(
            f"Username must be {USERNAME_MIN_LENGTH}-{USERNAME_MAX_LENGTH} characters long"
        )

    if not USERNAME_PATTERN.fullmatch(username):
        raise UserInputError(
            "Username can only contain letters, numbers and the characters _ - ."
        )


def validate_password(password, password_confirmation):
    if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        raise UserInputError(
            f"Password must be {PASSWORD_MIN_LENGTH}-{PASSWORD_MAX_LENGTH} characters long"
        )

    if password != password_confirmation:
        raise UserInputError("Passwords do not match")


def search_words(query):
    """
    Splits the search into words. Every word has to be found in the reference.
    Upper and lower case letters are equal, and the same word is used only once.
    """
    words = []
    for word in query[:SEARCH_MAX_LENGTH].casefold().split():
        if word not in words:
            words.append(word)
    return words[:SEARCH_MAX_WORDS]


# Search fields of the address /references?query=...&author=...
SEARCH_TEXT_FILTERS = ["author", "title", "venue", "key"]
SEARCH_YEAR_FILTERS = ["year_from", "year_to"]
ADVANCED_SEARCH_PARAMS = SEARCH_TEXT_FILTERS + SEARCH_YEAR_FILTERS + ["type"]
# tag: the list shows the references with that tag (a tag was clicked)
SEARCH_PARAMS = ["query"] + ADVANCED_SEARCH_PARAMS + ["tag"]


def clean_search_params(args):
    """
    Returns the search fields that have a value, with extra whitespace
    removed and too long values shortened.
    """
    params = {}
    for name in SEARCH_PARAMS:
        value = " ".join((args.get(name) or "").split())[:SEARCH_MAX_LENGTH].strip()
        if value:
            params[name] = value
    return params


def search_filters(params):
    """
    Picks the valid advanced search fields from the cleaned search fields.
    Returns the filters and the error messages of the fields that are left out.
    """
    filters = {}
    errors = []

    for name in SEARCH_TEXT_FILTERS:
        if name in params:
            filters[name] = params[name]

    for name in SEARCH_YEAR_FILTERS:
        if name in params:
            if YEAR_PATTERN.fullmatch(params[name]):
                filters[name] = params[name]
            elif "Years must be four-digit numbers" not in errors:
                errors.append("Years must be four-digit numbers")

    if "type" in params:
        if params["type"] in ENTRY_TYPES:
            filters["type"] = params["type"]
        else:
            errors.append("Unknown reference type")

    if "tag" in params:
        filters["tag"] = params["tag"].lower()

    return filters, errors


# the colors of the pages, in the order of the theme menu
THEMES = ["dark", "light", "purple", "blue", "green"]
DEFAULT_THEME = "light"


def theme_of(value):
    """The colors of the pages: one of THEMES; anything else is light"""
    return value if value in THEMES else DEFAULT_THEME


def local_url(url):
    """
    An address of a page of this application to return to, such as
    /references?query=x. Other addresses (another site, //site) give /.
    """
    url = url or ""
    if url.endswith("?"):
        url = url[:-1]
    if not url.startswith("/") or url.startswith("//") or url.startswith("/\\"):
        return "/"
    return url


def selected_ids(values):
    """
    The ids of the references selected on the list: whole positive numbers
    only, each once, at most SELECTED_MAX. Other values are dropped.
    """
    ids = []
    for value in values:
        if value.isascii() and value.isdecimal() and int(value) > 0 and int(value) not in ids:
            ids.append(int(value))
    return ids[:SELECTED_MAX]


def field_max_length(name):
    return LONG_FIELD_MAX_LENGTH if name in LONG_FIELDS else FIELD_MAX_LENGTH


def field_name(name):
    """Name of the field for error messages, for example 'Book title'"""
    label = FIELDS[name].split(" (")[0].replace("(s)", "")
    return label[0].upper() + label[1:]


def validate_reference(entry_type, form):
    """
    Checks the fields of a new reference.
    Returns the values of the fields that belong to the entry type,
    whitespace removed and empty values left out.
    """
    if entry_type not in ENTRY_TYPES:
        raise UserInputError("Unknown reference type")

    required = ENTRY_TYPES[entry_type]["required"]
    fields = {}

    for name in fields_of(entry_type):
        value = " ".join((form.get(name) or "").split())

        if not value:
            if name in required:
                raise UserInputError(f"{field_name(name)} is required")
            continue

        if len(value) > field_max_length(name):
            raise UserInputError(
                f"{field_name(name)} can be at most {field_max_length(name)} characters long"
            )

        if not has_balanced_braces(value):
            raise UserInputError(
                f"{field_name(name)} has curly braces {{ }} that do not match"
            )

        fields[name] = value

    if "year" in fields and not YEAR_PATTERN.fullmatch(fields["year"]):
        raise UserInputError("Year must be a four-digit number")

    return fields


def validate_notes(notes):
    """
    The user's own notes of a reference: free text that keeps its line breaks.
    Returns the notes without whitespace at the start and the end, or None
    when there are none.
    """
    notes = (notes or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if len(notes) > NOTES_MAX_LENGTH:
        raise UserInputError(f"Notes can be at most {NOTES_MAX_LENGTH} characters long")
    return notes or None


def validate_tag(name):
    """
    A tag of a reference: lower case, whitespace inside shortened to one
    space. A comma separates tags, and + is the button for adding a tag,
    so neither can be a tag.
    """
    name = " ".join((name or "").split()).lower()
    if not name:
        raise UserInputError("Tag cannot be empty")
    if name == "+":
        raise UserInputError('"+" cannot be used as a tag')
    if "," in name:
        raise UserInputError("Tag cannot contain a comma")
    if len(name) > TAG_MAX_LENGTH:
        raise UserInputError(f"Tag can be at most {TAG_MAX_LENGTH} characters long")
    return name


def validate_tags(text):
    """
    The tags of the add and edit forms, separated by commas. Returns the
    tags in the given order, each once; empty parts are skipped.
    """
    tags = []
    for part in (text or "").split(","):
        if part.strip():
            tag = validate_tag(part)
            if tag not in tags:
                tags.append(tag)
    if len(tags) > TAGS_MAX:
        raise UserInputError(f"A reference can have at most {TAGS_MAX} tags")
    return tags


def has_balanced_braces(value):
    """
    Checks that every { has a matching }. Unmatched braces would break the
    BibTeX entry. Braces escaped with a backslash are not counted.
    """
    depth = 0
    for character in re.sub(r"\\.", "", value):
        if character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def validate_cite_key(cite_key):
    if len(cite_key) > CITE_KEY_MAX_LENGTH:
        raise UserInputError(f"Key can be at most {CITE_KEY_MAX_LENGTH} characters long")

    if not CITE_KEY_PATTERN.fullmatch(cite_key):
        raise UserInputError(
            "Key can only contain letters a-z, numbers and the characters _ - : . + /"
        )


def first_author_last_name(author):
    """
    Returns the last name of the first author. Understands the BibTeX name
    formats 'Last, First' and 'First Last' and several authors joined with 'and'.
    """
    first_author = re.split(r"\s+and\s+", author.strip(), maxsplit=1, flags=re.IGNORECASE)[0]

    if "," in first_author:
        return first_author.split(",")[0].strip()

    words = first_author.split()
    return words[-1] if words else ""


def _key_part(text):
    """Letters a-z and numbers only: Müller -> muller"""
    text = unicodedata.normalize("NFKD", text)
    return re.sub(r"[^a-z0-9]", "", text.lower())


def cite_key_base(author, year, title=None):
    """
    Returns the start of a generated key, for example 'martin2008'.
    Without an author, the first word of the title is used, and without
    a year, the key has no year.
    """
    name = _key_part(first_author_last_name(author)) if author else ""
    if not name and title:
        name = next((part for part in map(_key_part, title.split()) if part), "")
    return (name or "ref") + (year or "")


def key_source(fields):
    """The values that a generated key is made of: (author, year, title)"""
    return (fields.get("author") or fields.get("editor"), fields.get("year"),
            fields.get("title"))


def cite_key_candidates(author, year, title=None):
    """Generates martin2008, martin2008a, ..., martin2008z, martin2008aa, ..."""
    base = cite_key_base(author, year, title)
    yield base

    length = 1
    while True:
        for number in range(26 ** length):
            suffix = ""
            for _ in range(length):
                number, letter = divmod(number, 26)
                suffix = chr(ord("a") + letter) + suffix
            yield base + suffix
        length += 1

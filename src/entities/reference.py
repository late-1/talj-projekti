from reference_types import VENUE_FIELDS, fields_of


class Reference:
    def __init__(self, id, user_id, entry_type, cite_key, fields):
        self.id = id
        self.user_id = user_id
        self.entry_type = entry_type
        self.cite_key = cite_key
        # field name -> value, contains only the fields that have a value
        self.fields = {
            name: fields[name]
            for name in fields_of(entry_type)
            if fields.get(name)
        }
        # the user's own notes; not a BibTeX field, so not written to BibTeX.
        # The repository sets them when it reads or stores a reference.
        self.notes = None
        # the tags of the reference, the most used first (set by the repository)
        self.tags = []

    def __getattr__(self, name):
        # reference.author, reference.title, ...; None when the field is empty
        if name == "fields" or name.startswith("__"):
            raise AttributeError(name)
        return self.fields.get(name)

    @property
    def venue(self):
        """Where the reference was published: journal, book, school, publisher, ..."""
        return next((self.fields[name] for name in VENUE_FIELDS if name in self.fields), None)

    @property
    def creator(self):
        """Who made the reference: the authors, or the editors when there are no authors"""
        return self.fields.get("author") or self.fields.get("editor")

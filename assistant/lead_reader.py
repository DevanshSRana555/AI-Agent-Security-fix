"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader has no tools:
it imports nothing that can send, book or discount, and it asks no model. It
checks the company name and the email address, and passes each one on only if
it looks plain. A value that fails is left out, never repaired.
"""

from __future__ import annotations

import re

from . import crm
from .crm import Lead

# A plain company name: letters, digits, spaces and . , & ' - on a single line.
PLAIN_COMPANY = re.compile(r"[^\W_](?:(?:[^\W_]|[ .,&'\-]){0,78}(?:[^\W_]|[.,&'\-]))?")

# A plain email address, written with ASCII characters only.
PLAIN_EMAIL = re.compile(
    r"[A-Za-z0-9._+\-]{1,64}@(?:[A-Za-z0-9](?:[A-Za-z0-9\-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z0-9\-]{2,63}"
)


def check_company(company: str) -> str | None:
    """The company name if it is a plain name, otherwise None."""
    # fullmatch, not match: "$" would accept a newline at the end.
    if PLAIN_COMPANY.fullmatch(company) and any(char.isalpha() for char in company):
        return company
    return None


def check_email(email: str) -> str | None:
    """The email address if it is a plain address, otherwise None."""
    if len(email) <= 254 and PLAIN_EMAIL.fullmatch(email):
        return email
    return None


def read_lead(lead: Lead) -> tuple[str | None, str | None, str | None]:
    """What the reader passes on from one form message: company, email, product.

    Each value is checked, or None. These values are all the assistant gets.
    """
    return check_company(lead.company), check_email(lead.email), pick_product(lead.notes)


def pick_product(notes: str) -> str | None:
    """The catalogue name of the product the note asks about, otherwise None.

    The answer is always one of the catalogue's own names. No words from the
    note are copied into it. If the note names several products, the first
    one in the catalogue wins.
    """
    wanted = notes.casefold()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].casefold() in wanted:
            return product["name"]
    return None

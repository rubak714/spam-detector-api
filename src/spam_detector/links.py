"""Look at the addresses in a message. This is a hint beside the verdict and never changes it.

The model only knows "there is a link". A person looks closer: is this really the address of the
company that writes to me? No internet connection is used, so nobody learns who got which message.
"""

import re
import unicodedata

from .text import undisguise

ADDRESS = re.compile(r"\b(?:[^\W_](?:[^\W_]|-)*\.)+[a-z]{2,}\b", re.IGNORECASE)
# Services that turn a long link into a short one. Nobody can see where it leads.
SHORTENERS = {
    *("bit.ly", "cutt.ly", "goo.su", "is.gd", "ow.ly", "rb.gy", "rebrand.ly", "s.id"),
    *("shorturl.at", "t.co", "t.ly", "tiny.cc", "tinyurl.com", "u.to", "v.gd"),
}
SECOND_LEVEL = {"ac", "co", "com", "gov", "net", "org"}  # as in royalmail.co.uk
HIDDEN = "a short link hides where it leads"
IMITATION = "the address only resembles the name in the message"
DIGITS_AS_LETTERS = str.maketrans("0135", "oles")


def owner(address: str) -> str:
    """The part somebody had to register: ``track.royalmail.co.uk`` gives ``royalmail``."""
    parts = address.lower().split(".")
    if len(parts) > 2 and parts[-2] in SECOND_LEVEL:
        parts.pop()
    return parts[-2]


def without_accents(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))


def imitates(address: str, words: list[str]) -> bool:
    """True for post-redelivery.info, p0st.info and post.pay-now.info in a message from Post."""
    name = owner(address)
    if name.replace("-", "") in "".join(words) or "gov" in address.split("."):
        return False  # exactly the name, or an address that only a government can get
    decorated = "-" in name or any(c.isdigit() for c in name)
    before = address.removeprefix("www.").split(".")[:-2]
    return any(
        (decorated and word in name.translate(DIGITS_AS_LETTERS)) or word in before
        for word in words
        if len(word) >= 4
    )


def link_warnings(text: str) -> list[dict[str, str]]:
    plain = without_accents(undisguise(text)[0]).lower()
    addresses = dict.fromkeys(match.group() for match in ADDRESS.finditer(plain))
    words = re.findall(r"[^\W_]+", ADDRESS.sub(" ", plain))
    warnings = []
    for address in addresses:
        if address.removeprefix("www.") in SHORTENERS:
            warnings.append({"address": address, "reason": HIDDEN})
        elif imitates(address, words):
            warnings.append({"address": address, "reason": IMITATION})
    return warnings

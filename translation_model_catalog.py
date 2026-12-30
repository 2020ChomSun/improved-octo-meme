"""Supported offline English-to-target languages for the mailing-list app."""

TARGET_LANGUAGES = (
    ("English", "en"),
    ("Bulgarian", "bg"),
    ("Croatian", "hr"),
    ("Czech", "cs"),
    ("Danish", "da"),
    ("Dutch", "nl"),
    ("Estonian", "et"),
    ("Finnish", "fi"),
    ("French", "fr"),
    ("German", "de"),
    ("Greek", "el"),
    ("Hungarian", "hu"),
    ("Irish", "ga"),
    ("Italian", "it"),
    ("Latvian", "lv"),
    ("Lithuanian", "lt"),
    ("Maltese", "mt"),
    ("Polish", "pl"),
    ("Portuguese", "pt"),
    ("Romanian", "ro"),
    ("Slovak", "sk"),
    ("Slovenian", "sl"),
    ("Spanish", "es"),
    ("Swedish", "sv"),
    ("Korean", "ko"),
)

UNAVAILABLE_TARGETS = {
    "de": "German",
    "et": "Estonian",
    "hr": "Croatian",
    "mt": "Maltese",
}

SUPPORTED_TRANSLATION_CODES = frozenset(
    code
    for _name, code in TARGET_LANGUAGES
    if code != "en" and code not in UNAVAILABLE_TARGETS
)

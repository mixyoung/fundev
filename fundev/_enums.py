"""Keep public enum labels stable when moving from mixed-in str to StrEnum."""

from enum import Enum, StrEnum


class QualifiedStrEnum(StrEnum):
    """Preserve Class.MEMBER in logs and format strings, and raw values in JSON."""

    __str__ = Enum.__str__
    __format__ = Enum.__format__

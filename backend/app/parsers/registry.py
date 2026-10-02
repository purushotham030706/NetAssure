"""Centralized parser registry and factory.

Maps detected vendor identifiers to their respective syntax family parser.
Avoids scattered vendor if/else checks across the codebase.
"""

from app.parsers.base import BaseParser
from app.parsers.fortios_block import FortiosBlockParser
from app.parsers.indent_cli import IndentCliParser
from app.parsers.junos_set import JunosSetParser
from app.parsers.generic_text import GenericTextParser


class UnsupportedVendorError(Exception):
    """Raised when parsing is requested for an unsupported or unknown vendor."""

    pass


class ParserRegistry:
    """Registry mapping vendor strings to BaseParser implementations."""

    def __init__(self) -> None:
        self._parsers: dict[str, BaseParser] = {}

    def register(self, vendor: str, parser: BaseParser) -> None:
        """Register a parser for a canonical vendor identifier or alias."""
        self._parsers[vendor.strip().lower()] = parser

    def get(self, vendor: str | None) -> BaseParser | None:
        """Retrieve parser for vendor if supported, else return Generic fallback."""
        if not vendor or vendor.upper() == "UNKNOWN":
            return GenericTextParser()
        parser = self._parsers.get(vendor.strip().lower())
        if not parser:
            return GenericTextParser()
        return parser

    def get_or_raise(self, vendor: str | None) -> BaseParser:
        """Retrieve parser or raise UnsupportedVendorError."""
        parser = self.get(vendor)
        if not parser:
            raise UnsupportedVendorError(
                f"No structure parser registered for vendor '{vendor}'. Supported vendors: {', '.join(sorted(self.supported_vendors()))}"
            )
        return parser

    def has_parser(self, vendor: str | None) -> bool:
        """Check if parser is registered for the specified vendor."""
        return self.get(vendor) is not None

    def supported_vendors(self) -> list[str]:
        """Return list of distinct supported vendor identifiers."""
        return sorted(list(self._parsers.keys()))


# Initialize default registry with built-in vendor parsers
default_registry = ParserRegistry()

# Cisco family
_cisco_parser = IndentCliParser()
default_registry.register("cisco", _cisco_parser)
default_registry.register("cisco_iosxe", _cisco_parser)
default_registry.register("cisco_ios", _cisco_parser)

# Fortinet family
_fortinet_parser = FortiosBlockParser()
default_registry.register("fortinet", _fortinet_parser)
default_registry.register("fortios", _fortinet_parser)

# Juniper family
_juniper_parser = JunosSetParser()
default_registry.register("juniper", _juniper_parser)
default_registry.register("junos", _juniper_parser)


def get_parser(vendor: str | None) -> BaseParser:
    """Convenience helper to retrieve the registered parser for a vendor."""
    return default_registry.get(vendor)

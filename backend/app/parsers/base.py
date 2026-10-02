"""Abstract base class for structure parsers."""

from abc import ABC, abstractmethod

from app.models.statement import Statement


class BaseParser(ABC):
    """Abstract base parser interface.

    All syntax family parsers must implement this contract.
    Parsers MUST be pure deterministic functions without security semantics or command execution.
    """

    @property
    @abstractmethod
    def parser_type(self) -> str:
        """Identifier for this parser implementation."""
        pass

    @property
    @abstractmethod
    def vendor(self) -> str:
        """Canonical vendor handled by this parser."""
        pass

    @abstractmethod
    def parse(self, text: str, configuration_id: str | None = None) -> list[Statement]:
        """Parse raw configuration text into an ordered list of Statement objects.

        Args:
            text: Raw device configuration file content.
            configuration_id: Optional ID of the configuration artifact for provenance.

        Returns:
            list[Statement]: Ordered statements with preserved line numbers,
            raw content, context paths, tokens, and provenance.
        """
        pass

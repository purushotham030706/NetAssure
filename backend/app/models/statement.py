"""Generic configuration statement model."""

from pydantic import BaseModel, Field


class Statement(BaseModel):
    """Represents a single parsed line of configuration without semantic interpretation.

    The parser preserves line numbers, raw text, hierarchical context,
    tokens, and origin provenance without assigning security meaning.
    """

    line_no: int = Field(..., ge=1, description="1-indexed line number in the original file")
    raw: str = Field(..., description="Original raw line from configuration")
    context: list[str] = Field(
        default_factory=list,
        description="Hierarchy of parent block statements",
    )
    tokens: list[str] = Field(
        default_factory=list,
        description="Tokenized components of the line",
    )
    normalized_path: str = Field(
        default="",
        description="Hierarchical normalized path representation",
    )
    vendor: str | None = Field(
        default=None,
        description="Vendor identifier (e.g. 'cisco', 'fortinet', 'juniper')",
    )
    parser_type: str | None = Field(
        default=None,
        description="Identifier of the parser that processed this statement",
    )
    configuration_id: str | None = Field(
        default=None,
        description="Linked configuration ID when bound to an ingested artifact",
    )

    @property
    def context_path(self) -> str:
        """Formatted representation of the parent context chain."""
        return " > ".join(self.context) if self.context else ""

    model_config = {
        "frozen": True,
        "extra": "forbid",
    }

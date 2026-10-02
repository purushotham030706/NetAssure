from app.parsers.base import BaseParser
from app.models.statement import Statement

class GenericTextParser(BaseParser):
    """Generic fallback parser for unknown vendors.
    
    Treats each non-empty line as an independent flat statement.
    Does not attempt to infer hierarchical context.
    """
    
    @property
    def vendor(self) -> str:
        return "UNKNOWN"
        
    @property
    def parser_type(self) -> str:
        return "GENERIC_TEXT"

    def parse(self, redacted_text: str, configuration_id: str | None = None) -> list[Statement]:
        """Convert raw text into generic flat statements."""
        statements = []
        lines = redacted_text.splitlines()
        
        for idx, line in enumerate(lines):
            stripped = line.strip()
            # Ignore empty lines and generic comments (starts with # or !)
            if not stripped or stripped.startswith("!") or stripped.startswith("#"):
                continue
                
            stmt = Statement(
                line_no=idx + 1,
                raw=line,
                context=[],
                configuration_id=configuration_id,
            )
            statements.append(stmt)
            
        return statements

"""Indentation-based CLI configuration parser.

Primarily targets Cisco IOS / IOS-XE style hierarchical configurations.
Preserves original line numbers, raw statements, block context hierarchy,
tokens, and origin provenance without semantic interpretation or execution.
"""

import shlex
from app.models.statement import Statement
from app.parsers.base import BaseParser


def tokenize_statement(text: str) -> list[str]:
    """Safely tokenize statement text, falling back to whitespace splitting on quotes errors."""
    try:
        return shlex.split(text)
    except Exception:
        return text.split()


class IndentCliParser(BaseParser):
    """Parser for indentation-hierarchical network device configurations (Cisco IOS/IOS-XE)."""

    COMMENT_PREFIXES = ("!", "#")

    @property
    def parser_type(self) -> str:
        return "indent_cli"

    @property
    def vendor(self) -> str:
        return "cisco"

    def parse(self, text: str, configuration_id: str | None = None) -> list[Statement]:
        """Parse configuration text into an ordered list of Statement objects.

        Rules:
        - 1-indexed line numbers matching the original text
        - Raw line preservation (trailing carriage return/newline stripped)
        - Blank lines ignored
        - Comment lines starting with '!' or '#' ignored
        - Indentation determines context hierarchy
        - Column-0 comments ('!') reset context block hierarchy
        - Pure syntactic analysis: no security interpretation, no command execution
        """
        statements: list[Statement] = []
        lines = text.splitlines()

        # Stack holds (indent_level, stripped_text) for active parent blocks
        stack: list[tuple[int, str]] = []

        for line_no, raw_line in enumerate(lines, start=1):
            # Clean off trailing CR/LF while preserving leading indentation
            clean_raw = raw_line.rstrip("\r\n")
            stripped = clean_raw.strip()

            # Ignore blank lines
            if not stripped:
                continue

            # Tab normalization for uniform indentation measurement (4 spaces per tab)
            normalized_for_indent = clean_raw.replace("\t", "    ")
            indent = len(normalized_for_indent) - len(normalized_for_indent.lstrip(" "))

            # Handle comment lines
            if any(stripped.startswith(prefix) for prefix in self.COMMENT_PREFIXES):
                # An unindented comment delimiter (like '!' in Cisco IOS) resets block context
                if indent == 0:
                    stack.clear()
                continue

            if indent == 0:
                # Top-level command
                stack.clear()
                context: list[str] = []
                stack.append((0, stripped))
            else:
                # Child command: pop any entries in stack at or above current indent level
                while stack and stack[-1][0] >= indent:
                    stack.pop()

                # Current context hierarchy is all parents remaining on stack
                context = [parent_text for _, parent_text in stack]

                # Push this command to stack as a potential parent for deeper indentation
                stack.append((indent, stripped))

            tokens = tokenize_statement(stripped)
            normalized_path = " > ".join(context + [stripped]) if context else stripped

            statements.append(
                Statement(
                    line_no=line_no,
                    raw=clean_raw,
                    context=context,
                    tokens=tokens,
                    normalized_path=normalized_path,
                    vendor=self.vendor,
                    parser_type=self.parser_type,
                    configuration_id=configuration_id,
                )
            )

        return statements

"""Fortinet FortiOS block-based configuration parser.

Parses FortiOS hierarchical block structures (config ... edit ... set ... next ... end).
Preserves 1-indexed line numbers, raw statements, block context hierarchy,
tokens, and origin provenance without semantic interpretation or command execution.
"""

import shlex
from app.models.statement import Statement
from app.parsers.base import BaseParser


def tokenize_statement(text: str) -> list[str]:
    """Safely tokenize statement text, preserving quoted values."""
    try:
        return shlex.split(text)
    except Exception:
        return text.split()


class FortiosBlockParser(BaseParser):
    """Parser for Fortinet FortiOS block-structured configurations."""

    COMMENT_PREFIXES = ("#",)

    @property
    def parser_type(self) -> str:
        return "fortios_block"

    @property
    def vendor(self) -> str:
        return "fortinet"

    def parse(self, text: str, configuration_id: str | None = None) -> list[Statement]:
        """Parse FortiOS configuration text into an ordered list of Statement objects.

        Rules:
        - 1-indexed line numbers matching original text
        - Blank lines ignored
        - Comments starting with '#' ignored while advancing line numbers
        - 'config <section>' enters a configuration section
        - 'edit <id>' enters a table/entity edit scope
        - 'set <param> <value>' and 'unset <param>' configure parameters
        - 'next' concludes the innermost 'edit' scope
        - 'end' concludes the innermost 'config' scope (and any unclosed edits)
        - Pure syntax parsing: no security semantics, no execution
        """
        statements: list[Statement] = []
        lines = text.splitlines()

        # Stack holds (kind, block_label) e.g. ('config', 'config firewall policy'), ('edit', 'edit 1')
        stack: list[tuple[str, str]] = []

        for line_no, raw_line in enumerate(lines, start=1):
            clean_raw = raw_line.rstrip("\r\n")
            stripped = clean_raw.strip()

            if not stripped:
                continue

            # Skip comment lines
            if any(stripped.startswith(prefix) for prefix in self.COMMENT_PREFIXES):
                continue

            tokens = tokenize_statement(stripped)
            first_word = tokens[0].lower() if tokens else ""

            # Capture context hierarchy before state mutations for this statement
            current_context = [label for _, label in stack]

            normalized_path = " > ".join(current_context + [stripped]) if current_context else stripped

            stmt = Statement(
                line_no=line_no,
                raw=clean_raw,
                context=current_context,
                tokens=tokens,
                normalized_path=normalized_path,
                vendor=self.vendor,
                parser_type=self.parser_type,
                configuration_id=configuration_id,
            )
            statements.append(stmt)

            # State transition handling for block scope
            if first_word == "config":
                stack.append(("config", stripped))
            elif first_word == "edit":
                stack.append(("edit", stripped))
            elif first_word == "next":
                # Close innermost edit scope
                while stack:
                    kind, _ = stack.pop()
                    if kind == "edit":
                        break
            elif first_word == "end":
                # Close innermost config scope (and any unclosed edits inside)
                while stack:
                    kind, _ = stack.pop()
                    if kind == "config":
                        break

        return statements

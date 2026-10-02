"""Juniper Junos set-format configuration parser.

Parses Junos flat 'set' configuration directives.
Preserves 1-indexed line numbers, raw statements, block context hierarchy,
tokens, and origin provenance without semantic interpretation or command execution.
"""

import shlex
from app.models.statement import Statement
from app.parsers.base import BaseParser


def tokenize_statement(text: str) -> list[str]:
    """Safely tokenize statement text, preserving quoted strings."""
    try:
        return shlex.split(text)
    except Exception:
        return text.split()


class JunosSetParser(BaseParser):
    """Parser for Juniper Junos 'set' style configurations."""

    @property
    def parser_type(self) -> str:
        return "junos_set"

    @property
    def vendor(self) -> str:
        return "juniper"

    def parse(self, text: str, configuration_id: str | None = None) -> list[Statement]:
        """Parse Junos configuration text into an ordered list of Statement objects.

        Rules:
        - 1-indexed line numbers matching original file
        - Blank lines ignored
        - Single-line comments (# or // or /* ... */) ignored while advancing line numbers
        - Multi-line block comments (/* ... */) safely skipped across lines
        - 'set' keyword prefixes configuration path directives
        - Extracts hierarchical context from command path segments
        - Preserves normalized path: e.g. 'system > services > ssh > root-login > deny'
        - Pure syntax parsing: no security semantics, no execution
        """
        statements: list[Statement] = []
        lines = text.splitlines()

        in_multiline_comment = False

        for line_no, raw_line in enumerate(lines, start=1):
            clean_raw = raw_line.rstrip("\r\n")
            stripped = clean_raw.strip()

            # Advance on empty lines
            if not stripped:
                continue

            # Multi-line comment state handling
            if in_multiline_comment:
                if "*/" in stripped:
                    in_multiline_comment = False
                continue

            if stripped.startswith("/*"):
                if "*/" in stripped:
                    # Single-line block comment
                    continue
                else:
                    in_multiline_comment = True
                    continue

            # Single-line comment handling
            if stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("##"):
                continue

            tokens = tokenize_statement(stripped)
            if not tokens:
                continue

            # Extract hierarchy and context for set-style directives
            # Example: 'set system services ssh root-login deny'
            # path tokens: ['system', 'services', 'ssh', 'root-login', 'deny']
            if tokens[0].lower() == "set":
                path_tokens = tokens[1:]
                normalized_path = " > ".join(path_tokens) if path_tokens else stripped

                # Hierarchical context derivation
                if len(path_tokens) >= 3 and path_tokens[0] == "system" and path_tokens[1] in ("services", "syslog", "login", "ntp", "scripts"):
                    context = path_tokens[:3]
                elif len(path_tokens) >= 3 and path_tokens[0] in ("interfaces", "protocols", "security", "chassis"):
                    context = path_tokens[:3]
                elif len(path_tokens) >= 2:
                    context = [path_tokens[0]]
                elif len(path_tokens) == 1:
                    context = [path_tokens[0]]
                else:
                    context = []
            else:
                normalized_path = stripped
                context = []

            stmt = Statement(
                line_no=line_no,
                raw=clean_raw,
                context=context,
                tokens=tokens,
                normalized_path=normalized_path,
                vendor=self.vendor,
                parser_type=self.parser_type,
                configuration_id=configuration_id,
            )
            statements.append(stmt)

        return statements

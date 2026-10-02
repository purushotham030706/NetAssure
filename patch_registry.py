import re

with open('backend/app/parsers/registry.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('from app.parsers.junos_set import JunosSetParser', 'from app.parsers.junos_set import JunosSetParser\nfrom app.parsers.generic_text import GenericTextParser')

text = re.sub(
    r'def get\(self, vendor: str \| None\) -> BaseParser \| None:.*?return self\._parsers\.get\(vendor\.strip\(\)\.lower\(\)\)',
    '''def get(self, vendor: str | None) -> BaseParser | None:
        """Retrieve parser for vendor if supported, else return Generic fallback."""
        if not vendor or vendor.upper() == "UNKNOWN":
            return GenericTextParser()
        parser = self._parsers.get(vendor.strip().lower())
        if not parser:
            return GenericTextParser()
        return parser''',
    text,
    flags=re.DOTALL
)

# And get_parser might be affected if we change return type
text = text.replace('def get_parser(vendor: str | None) -> BaseParser | None:', 'def get_parser(vendor: str | None) -> BaseParser:')

with open('backend/app/parsers/registry.py', 'w', encoding='utf-8') as f:
    f.write(text)

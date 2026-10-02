"""Safe YAML loader and pack registry for declarative vendor packs."""

from pathlib import Path
from typing import Any
import yaml
from pydantic import ValidationError

from app.mapping.schema import PackDefinition

DEFAULT_PACKS_DIR = Path(__file__).resolve().parent.parent / "packs"


def load_pack_from_yaml(yaml_content: str) -> PackDefinition:
    """Safely parse and validate a YAML vendor mapping pack.

    Security constraints:
    - Strictly uses yaml.safe_load()
    - Forbids arbitrary Python object constructors
    - Enforces schema validation via Pydantic PackDefinition
    """
    if not yaml_content or not yaml_content.strip():
        raise ValueError("Mapping pack content cannot be empty")

    try:
        data: Any = yaml.safe_load(yaml_content)
    except yaml.YAMLError as exc:
        raise ValueError(f"Malformed YAML in mapping pack: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("Mapping pack root must be a YAML dictionary")

    try:
        return PackDefinition.model_validate(data)
    except ValidationError as exc:
        raise ValueError(f"Mapping pack schema validation failed: {exc}") from exc


def load_pack_from_file(filepath: Path | str) -> PackDefinition:
    """Load a mapping pack from a filesystem path safely."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Mapping pack file not found at: {path}")

    content = path.read_text(encoding="utf-8")
    return load_pack_from_yaml(content)


class PackRegistry:
    """Registry maintaining loaded declarative vendor packs."""

    def __init__(self, packs_dir: Path | None = None) -> None:
        self.packs_dir = packs_dir or DEFAULT_PACKS_DIR
        self._packs_by_vendor: dict[str, PackDefinition] = {}
        self.load_all()

    def register(self, pack: PackDefinition) -> None:
        """Register a pack for its vendor and common vendor aliases."""
        vendor_key = pack.vendor.strip().lower()
        self._packs_by_vendor[vendor_key] = pack

        # Handle vendor family aliases
        if vendor_key in ("cisco", "cisco_iosxe", "cisco_ios"):
            self._packs_by_vendor["cisco"] = pack
            self._packs_by_vendor["cisco_iosxe"] = pack
            self._packs_by_vendor["cisco_ios"] = pack
        elif vendor_key in ("fortinet", "fortios", "fortinet_fortios"):
            self._packs_by_vendor["fortinet"] = pack
            self._packs_by_vendor["fortios"] = pack
            self._packs_by_vendor["fortinet_fortios"] = pack
        elif vendor_key in ("juniper", "junos", "juniper_junos"):
            self._packs_by_vendor["juniper"] = pack
            self._packs_by_vendor["junos"] = pack
            self._packs_by_vendor["juniper_junos"] = pack

    def get(self, vendor: str | None) -> PackDefinition | None:
        """Retrieve pack for vendor if available."""
        if not vendor:
            return None
        return self._packs_by_vendor.get(vendor.strip().lower())

    def load_all(self) -> None:
        """Scan packs directory and load all .yaml / .yml files."""
        if not self.packs_dir.exists():
            return

        for pack_file in self.packs_dir.glob("*.yaml"):
            try:
                pack = load_pack_from_file(pack_file)
                self.register(pack)
            except Exception:
                # Malformed pack files logged/skipped during discovery
                pass

        for pack_file in self.packs_dir.glob("*.yml"):
            try:
                pack = load_pack_from_file(pack_file)
                self.register(pack)
            except Exception:
                pass


# Global singleton pack registry
default_pack_registry = PackRegistry()

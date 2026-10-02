"""Versioned YAML mapping pack persistence, serialization, and rollback manager.

Manages versioned mapping packs under:
backend/app/packs/learned/{vendor}/
  pack.yaml (active symlink/copy)
  versions/
    v1.yaml
    v2.yaml
"""

from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import re
from typing import Any
import yaml

from app.learning.schemas import LearnedPackDetailResponse, LearnedPackVersionInfo
from app.mapping.loader import (
    DEFAULT_PACKS_DIR,
    default_pack_registry,
    load_pack_from_file,
    load_pack_from_yaml,
)
from app.mapping.schema import EmittedFactSpec, MappingRule, MatchCriteria, PackDefinition

logger = logging.getLogger(__name__)

LEARNED_PACKS_BASE_DIR = DEFAULT_PACKS_DIR / "learned"


class PackPersistenceService:
    """Handles safe disk persistence, version archiving, and rollback of learned packs."""

    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or LEARNED_PACKS_BASE_DIR
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _sanitize_vendor(self, vendor: str) -> str:
        """Sanitize vendor name to prevent directory traversal vulnerabilities."""
        clean = re.sub(r"[^a-zA-Z0-9_-]", "_", vendor.strip().lower())
        if not clean or clean in (".", ".."):
            raise ValueError(f"Invalid vendor identifier '{vendor}'")
        return clean

    def get_vendor_dir(self, vendor: str) -> Path:
        """Get target vendor directory."""
        v_name = self._sanitize_vendor(vendor)
        v_dir = self.base_dir / v_name
        v_dir.mkdir(parents=True, exist_ok=True)
        (v_dir / "versions").mkdir(parents=True, exist_ok=True)
        return v_dir

    def get_active_pack_path(self, vendor: str) -> Path:
        """Path to current active pack.yaml for vendor."""
        return self.get_vendor_dir(vendor) / "pack.yaml"

    def get_versions_dir(self, vendor: str) -> Path:
        """Path to versions directory for vendor."""
        return self.get_vendor_dir(vendor) / "versions"

    def list_versions(self, vendor: str) -> list[LearnedPackVersionInfo]:
        """List all archived versions for a vendor."""
        v_dir = self.get_versions_dir(vendor)
        version_files = sorted(v_dir.glob("v*.yaml"), key=lambda p: p.name)

        active_path = self.get_active_pack_path(vendor)
        active_version = 0
        if active_path.exists():
            try:
                active_pack = load_pack_from_file(active_path)
                # extract version number (e.g. '1.0' -> 1)
                ver_match = re.search(r"(\d+)", active_pack.version)
                if ver_match:
                    active_version = int(ver_match.group(1))
            except Exception:
                pass

        results: list[LearnedPackVersionInfo] = []
        for vf in version_files:
            match = re.match(r"^v(\d+)\.yaml$", vf.name)
            if not match:
                continue
            ver_num = int(match.group(1))
            mtime = datetime.fromtimestamp(vf.stat().st_mtime, tz=timezone.utc)
            try:
                pack = load_pack_from_file(vf)
                r_count = len(pack.rules)
            except Exception:
                r_count = 0

            results.append(
                LearnedPackVersionInfo(
                    version=ver_num,
                    filename=vf.name,
                    created_at=mtime,
                    rules_count=r_count,
                    is_active=(ver_num == active_version),
                )
            )

        return sorted(results, key=lambda v: v.version, reverse=True)

    def load_active_pack(self, vendor: str) -> PackDefinition | None:
        """Load the currently active learned pack for vendor, or None if none exists."""
        active_path = self.get_active_pack_path(vendor)
        if not active_path.exists():
            return None
        try:
            return load_pack_from_file(active_path)
        except Exception as exc:
            logger.error("Failed to load active pack for %s: %s", vendor, exc)
            return None

    def append_rule_and_save(
        self,
        vendor: str,
        rule: MappingRule,
        notes: str | None = None,
    ) -> tuple[PackDefinition, int]:
        """Add an approved MappingRule to vendor's learned pack, creating a new version.

        Returns:
            tuple[PackDefinition, int]: Updated pack and new version number.
        """
        clean_vendor = self._sanitize_vendor(vendor)
        v_dir = self.get_vendor_dir(clean_vendor)
        versions_dir = self.get_versions_dir(clean_vendor)

        # 1. Load existing active pack or initialize fresh learned pack
        current_pack = self.load_active_pack(clean_vendor)
        existing_versions = self.list_versions(clean_vendor)
        next_version_num = (
            max([v.version for v in existing_versions], default=0) + 1
        )

        if current_pack:
            # Filter out any existing rule with same ID to allow clean update
            existing_rules = [r for r in current_pack.rules if r.id != rule.id]
            new_rules = existing_rules + [rule]
            covers = list(
                dict.fromkeys(current_pack.covers + [rule.emits.field])
            )
            updated_pack = PackDefinition(
                vendor=clean_vendor,
                pack_name=f"{clean_vendor}_learned",
                version=f"{next_version_num}.0",
                description=f"Learned human-approved mappings for {clean_vendor} (v{next_version_num}.0)",
                covers=covers,
                rules=new_rules,
            )
        else:
            updated_pack = PackDefinition(
                vendor=clean_vendor,
                pack_name=f"{clean_vendor}_learned",
                version=f"{next_version_num}.0",
                description=f"Learned human-approved mappings for {clean_vendor} (v{next_version_num}.0)",
                covers=[rule.emits.field],
                rules=[rule],
            )

        # 2. Serialize to safe YAML
        yaml_str = self.serialize_pack_to_yaml(updated_pack)

        # 3. Archive to versions/v{N}.yaml
        version_file = versions_dir / f"v{next_version_num}.yaml"
        version_file.write_text(yaml_str, encoding="utf-8")

        # 4. Overwrite active pack.yaml
        active_file = v_dir / "pack.yaml"
        active_file.write_text(yaml_str, encoding="utf-8")

        # 5. Reload in default pack registry immediately
        default_pack_registry.register(updated_pack)

        return updated_pack, next_version_num

    def rollback(self, vendor: str, target_version: int) -> PackDefinition | None:
        """Roll back vendor's learned pack to a designated version.

        If target_version == 0, completely deactivates learned pack.
        """
        clean_vendor = self._sanitize_vendor(vendor)
        active_file = self.get_active_pack_path(clean_vendor)

        if target_version == 0:
            if active_file.exists():
                active_file.unlink()
            # Reload base registry
            default_pack_registry.load_all()
            return None

        version_file = self.get_versions_dir(clean_vendor) / f"v{target_version}.yaml"
        if not version_file.exists():
            raise FileNotFoundError(
                f"Version v{target_version} not found for vendor '{vendor}'"
            )

        content = version_file.read_text(encoding="utf-8")
        pack = load_pack_from_yaml(content)

        # Activate by copying to pack.yaml
        active_file.write_text(content, encoding="utf-8")

        # Register in active pack registry
        default_pack_registry.register(pack)
        return pack

    def serialize_pack_to_yaml(self, pack: PackDefinition) -> str:
        """Deterministically serialize validated PackDefinition to safe YAML string."""
        raw_dict = pack.model_dump(mode="json", exclude_none=True)
        return yaml.dump(
            raw_dict,
            sort_keys=False,
            default_flow_style=False,
            allow_unicode=True,
        )

    def get_pack_details(self, vendor: str) -> LearnedPackDetailResponse:
        """Retrieve complete inspection details and version history for a vendor."""
        clean_vendor = self._sanitize_vendor(vendor)
        versions = self.list_versions(clean_vendor)
        active_pack = self.load_active_pack(clean_vendor)

        active_ver = 0
        r_count = 0
        yaml_content = ""

        if active_pack:
            ver_match = re.search(r"(\d+)", active_pack.version)
            if ver_match:
                active_ver = int(ver_match.group(1))
            r_count = len(active_pack.rules)
            yaml_content = self.serialize_pack_to_yaml(active_pack)

        return LearnedPackDetailResponse(
            vendor=clean_vendor,
            pack_name=f"{clean_vendor}_learned",
            active_version=active_ver,
            rules_count=r_count,
            versions=versions,
            active_pack_yaml=yaml_content,
        )


# Global singleton instance
default_pack_persistence = PackPersistenceService()

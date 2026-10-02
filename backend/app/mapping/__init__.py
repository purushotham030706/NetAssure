"""Declarative vendor mapping pack module."""

from app.mapping.engine import MappingEngine, default_mapping_engine
from app.mapping.loader import PackRegistry, default_pack_registry, load_pack_from_file, load_pack_from_yaml
from app.mapping.matcher import StatementMatcher
from app.mapping.schema import EmittedFactSpec, MappingRule, MatchCriteria, PackDefinition

__all__ = [
    "MappingEngine",
    "default_mapping_engine",
    "PackRegistry",
    "default_pack_registry",
    "load_pack_from_file",
    "load_pack_from_yaml",
    "StatementMatcher",
    "EmittedFactSpec",
    "MappingRule",
    "MatchCriteria",
    "PackDefinition",
]

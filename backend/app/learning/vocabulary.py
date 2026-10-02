"""Vocabulary constants for canonical facts and security categories in NetAssure."""

from app.models.fact import FactCategory

# Exhaustive list of valid canonical dotted fact names supported by NetAssure Phase 4 & 5
SUPPORTED_CANONICAL_FIELDS: set[str] = {
    # Management & Remote Access
    "management.http.enabled",
    "management.https.enabled",
    "management.ssh.enabled",
    "management.ssh.version",
    "management.ssh.port",
    "management.ssh.timeout_seconds",
    "management.telnet.enabled",
    # Authentication & Authorization
    "authentication.aaa.enabled",
    "authentication.password_encryption.enabled",
    "authentication.login_block_failures",
    "authentication.ssh.root_login",
    # Session Management & Warnings
    "session.exec_timeout_seconds",
    "session.login_banner.configured",
    # Network Telemetry & Monitoring
    "snmp.enabled",
    "snmp.community.configured",
    "snmp.v1_v2c.enabled",
    "snmp.v3.enabled",
    "logging.enabled",
    "logging.remote.enabled",
    "logging.buffered.enabled",
    # Time Synchronization
    "time.ntp.enabled",
    # Services
    "services.dns.domain_lookup",
    "services.finger.enabled",
    "services.small_servers.enabled",
    # Device Identification & Policy
    "device.hostname",
    "network_policy.firewall.configured",
}

# Mapping of canonical prefixes to FactCategory
PREFIX_TO_CATEGORY: dict[str, FactCategory] = {
    "management": FactCategory.MANAGEMENT,
    "authentication": FactCategory.AUTHENTICATION,
    "session": FactCategory.SESSION,
    "snmp": FactCategory.SNMP,
    "logging": FactCategory.LOGGING,
    "time": FactCategory.TIME,
    "services": FactCategory.SERVICES,
    "device": FactCategory.MANAGEMENT,
    "network_policy": FactCategory.NETWORK_POLICY,
}


def is_valid_canonical_field(field_name: str) -> bool:
    """Validate that field_name is part of the established NetAssure canonical vocabulary."""
    if not field_name:
        return False
    # Support both 'management' and 'mgmt' abbreviations, 'authentication' and 'auth', etc.
    canonical_alias = normalize_canonical_field(field_name)
    return canonical_alias in SUPPORTED_CANONICAL_FIELDS


def normalize_canonical_field(field_name: str) -> str:
    """Normalize short prefix aliases to long canonical forms."""
    aliases = [
        ("mgmt.", "management."),
        ("auth.", "authentication."),
        ("sess.", "session."),
    ]
    for short_p, long_p in aliases:
        if field_name.startswith(short_p):
            return long_p + field_name[len(short_p):]
    return field_name


def get_category_for_field(field_name: str) -> FactCategory:
    """Resolve FactCategory based on canonical field prefix."""
    normalized = normalize_canonical_field(field_name)
    prefix = normalized.split(".")[0]
    return PREFIX_TO_CATEGORY.get(prefix, FactCategory.MANAGEMENT)

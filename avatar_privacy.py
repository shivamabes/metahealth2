{"id":"48328","variant":"standard"}
# avatar_privacy.py
from typing import Dict

def sanitize_avatar_metadata(avatar_meta: Dict, requester_attrs: Dict) -> Dict:
    """
    Remove or obfuscate PII from avatar metadata according to policy.
    Example: if avatar_meta contains 'real_name' and requester is not allowed, remove it.
    """
    sanitized = avatar_meta.copy()
    if not requester_attrs.get("can_see_real_name"):
        sanitized.pop("real_name", None)
    if not requester_attrs.get("can_see_health_status"):
        sanitized.pop("health_status", None)
    # add more rules as required
    return sanitized

def avatar_interaction_allowed(avatar1: Dict, avatar2: Dict, consent_manager, data_context: Dict) -> bool:
    """
    Example: check if both avatars have valid consent for this context.
    consent_manager: instance of ConsentManager to verify consents by id in data_context
    data_context: {'consent_id': <id>}
    """
    cid = data_context.get("consent_id")
    if not cid:
        return False
    try:
        return consent_manager.is_consent_active(int(cid))
    except Exception:
        return False


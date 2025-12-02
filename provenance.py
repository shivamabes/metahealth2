{"id":"48326","variant":"standard"}
# provenance.py
import json
import hashlib
import time
from typing import Dict

def create_provenance_record(subject_id: str, activity: str, agent: str, extra: Dict = None) -> Dict:
    rec = {
        "@context": "https://www.w3.org/ns/prov",
        "prov:entity": subject_id,
        "prov:activity": activity,
        "prov:agent": agent,
        "prov:time": int(time.time()),
        "metadata": extra or {}
    }
    return rec

def hash_record(record: Dict) -> str:
    s = json.dumps(record, sort_keys=True).encode('utf-8')
    return hashlib.sha256(s).hexdigest()

# Simple signing placeholder (in prod use proper key management and signatures like Ed25519)
def sign_record(record: Dict, private_key_placeholder: str) -> Dict:
    record_copy = record.copy()
    record_copy["signature"] = hashlib.sha256((json.dumps(record, sort_keys=True) + private_key_placeholder).encode()).hexdigest()
    return record_copy


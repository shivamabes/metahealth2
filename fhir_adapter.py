{"id":"48327","variant":"standard"}

# fhir_adapter.py
from typing import Dict

def fhir_patient_to_nfht(fhir_patient: Dict) -> Dict:
    """
    Map a minimal FHIR Patient resource dict -> NFHT JSON representation.
    Extend mappings as required.
    """
    nfht = {
        "id": fhir_patient.get("id") or fhir_patient.get("identifier", [{}])[0].get("value", "unknown"),
        "name": " ".join([x.get("family","") + " " + " ".join(x.get("given",[])) for x in fhir_patient.get("name",[])]).strip(),
        "gender": fhir_patient.get("gender"),
        "birthDate": fhir_patient.get("birthDate"),
        # store remaining as clinicalRecord pointer
        "clinical": fhir_patient.get("extension", [])
    }
    return nfht

def nfht_to_fhir_patient(nfht: Dict) -> Dict:
    return {
        "resourceType": "Patient",
        "id": nfht.get("id"),
        "name": [{"text": nfht.get("name")}],
        "gender": nfht.get("gender"),
        "birthDate": nfht.get("birthDate"),
    }


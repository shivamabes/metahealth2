{"id":"48330","variant":"standard"}
# metahealth_chain.py
import hashlib, json
from typing import Dict, List, Any
from web3 import Web3

# existing imports
from zkp_lib import ZeroKnowledgeProof
from federated_learning import FederatedLearningEngine
from metaverse_sdk import AvatarInteractionEngine

# new modules
from consent_manager import ConsentManager
from ipfs_client import IPFSClient
from provenance import create_provenance_record, sign_record, hash_record
from fl.secure_aggregator import SecureAggregator
from avatar_privacy import avatar_interaction_allowed, sanitize_avatar_metadata

class MetaHealthChain:
    def __init__(self, blockchain_provider: str, network_nodes: List[str], contract_abi=None, contract_addr=None, deployer_account=None):
        """
        Initialize MetaHealth Chain with blockchain and network configuration
        """
        self.w3 = Web3(Web3.HTTPProvider(blockchain_provider))
        self.nodes = network_nodes
        self.zkp = ZeroKnowledgeProof()
        self.fl_engine = FederatedLearningEngine()
        self.avatar_engine = AvatarInteractionEngine()
        self.ipfs = IPFSClient()
        self.consents = ConsentManager(self.w3, contract_address=contract_addr, abi=contract_abi, deployer_account=deployer_account)
        self.secagg = SecureAggregator(dp_epsilon=1.0, dp_delta=1e-5, dp_clip=5.0)

    def tokenize_health_data(self, patient_data: Dict[str, Any]) -> str:
        serialized_data = json.dumps(patient_data, sort_keys=True)
        nfht = hashlib.sha256(serialized_data.encode()).hexdigest()
        return nfht

    def validate_consensus(self, nfht: str) -> bool:
        validation_results = [self._node_validate(node, nfht) for node in self.nodes]
        consensus_threshold = len(self.nodes) * 2/3
        return sum(validation_results) >= consensus_threshold

    def _node_validate(self, node: str, nfht: str) -> bool:
        return hashlib.sha256(node.encode() + nfht.encode()).hexdigest()[:2] == '00'

    def encrypt_data(self, data: Dict[str, Any], public_key: str) -> bytes:
        serialized_data = json.dumps(data).encode()
        return self.zkp.encrypt(serialized_data, public_key)

    def generate_zero_knowledge_proof(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return self.zkp.generate_proof(data)

    def avatar_interaction_handler(self, avatar1: Dict, avatar2: Dict, data_context: Dict) -> bool:
        # Example gating: verify consent id in data_context
        allowed = avatar_interaction_allowed(avatar1, avatar2, self.consents, data_context)
        if not allowed:
            return False
        interaction_proof = self.generate_zero_knowledge_proof(data_context)
        return self.avatar_engine.validate_interaction(avatar1, avatar2, interaction_proof)

    def federated_learning_train(self, datasets: List[Dict[str, Any]]) -> Dict:
        local_models = [self.fl_engine.train_local_model(dataset) for dataset in datasets]
        # secure aggregation (placeholder)
        updates = [m.get("model_weights", [0]) for m in local_models]
        aggregated = self.secagg.aggregate(updates)
        return aggregated

    def patient_data_access_control(self, nfht: str, user_permissions: List[str]) -> bool:
        return any(permission in user_permissions for permission in ['admin', 'medical_staff', 'patient'])

    # New helper: store NFHT + metadata to IPFS and anchor provenance
    def store_patient_record(self, patient_data: Dict[str, Any], signer_private_placeholder: str) -> Dict[str, str]:
        nfht = self.tokenize_health_data(patient_data)
        # store off-chain (IPFS)
        cid = self.ipfs.add_json({"nfht": nfht, "payload": patient_data})
        prov = create_provenance_record(subject_id=nfht, activity="store_patient_record", agent="metahealth_backend", extra={"cid": cid})
        signed = sign_record(prov, signer_private_placeholder)
        prov_hash = hash_record(signed)
        # Anchor provenance hash on-chain via consent manager or dedicated anchor contract (placeholder)
        return {"nfht": nfht, "cid": cid, "provenance_hash": prov_hash}


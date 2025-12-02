{"id":"48321","variant":"standard"}

# consent_manager.py
import json
import time
from web3 import Web3
from typing import Dict

class ConsentManager:
    def __init__(self, w3: Web3, contract_address: str = None, abi: Dict = None, deployer_account: str = None):
        """
        w3: Web3 instance
        contract_address: deployed ConsentRegistry address (optional: deploy via deploy_contract())
        abi: Contract ABI JSON (if contract_address provided)
        deployer_account: address used for deployment / admin ops (must be in w3.eth.account or unlocked)
        """
        self.w3 = w3
        self.deployer = deployer_account
        self.contract = None
        if contract_address and abi:
            self.contract = self.w3.eth.contract(address=contract_address, abi=abi)

    def deploy_contract(self, compiled_contract: Dict, tx_params: Dict):
        """
        Deploy contract using compiled artifact (from Hardhat/solc)
        compiled_contract: {'abi': ..., 'bytecode': '0x...'}
        tx_params: {'from': address, 'gas':..., 'gasPrice':...}
        """
        abi = compiled_contract['abi']
        bytecode = compiled_contract['bytecode']
        Contract = self.w3.eth.contract(abi=abi, bytecode=bytecode)
        tx_hash = Contract.constructor().transact(tx_params)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        self.contract = self.w3.eth.contract(address=receipt.contractAddress, abi=abi)
        return receipt.contractAddress

    def issue_consent(self, patient_addr: str, cid: str, purpose: str, expiry_ts: int):
        assert self.contract is not None, "Contract not initialized"
        tx = self.contract.functions.issueConsent(patient_addr, cid, purpose, expiry_ts).buildTransaction({
            'from': self.deployer,
            'nonce': self.w3.eth.get_transaction_count(self.deployer),
            'gas': 500000
        })
        signed = self.w3.eth.account.sign_transaction(tx, private_key=self._get_privkey(self.deployer))
        tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        # parse Transfer event to get tokenId if needed
        return receipt

    def revoke_consent(self, consent_id: int, caller: str):
        tx = self.contract.functions.revokeConsent(consent_id).buildTransaction({
            'from': caller,
            'nonce': self.w3.eth.get_transaction_count(caller),
            'gas': 200000
        })
        signed = self.w3.eth.account.sign_transaction(tx, private_key=self._get_privkey(caller))
        tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt

    def is_consent_active(self, consent_id: int) -> bool:
        return self.contract.functions.isConsentActive(consent_id).call()

    def get_consent_cid(self, consent_id: int) -> str:
        return self.contract.functions.getConsentCid(consent_id).call()

    def _get_privkey(self, address: str) -> str:
        """
        Placeholder: In dev use ephemeral private keys from Ganache or environment variables.
        DO NOT hardcode keys in production.
        """
        # Example: read from env or a secure vault
        raise NotImplementedError("Provide method to fetch private keys for signing transactions")


{"id":"48331","variant":"standard"}

# api_server.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import os

from metahealth_chain import MetaHealthChain

app = FastAPI()

# Config: use Ganache local RPC for dev
BLOCKCHAIN_PROVIDER = os.environ.get("BLOCKCHAIN_PROVIDER", "http://127.0.0.1:8545")
NETWORK_NODES = ["node1.healthcare.net", "node2.healthcare.net", "node3.healthcare.net"]

# NOTE: Provide compiled contract ABI and deployed address in env for real usage
CONTRACT_ABI = None
CONTRACT_ADDR = os.environ.get("CONSENT_CONTRACT_ADDR")
DEPLOYER = os.environ.get("DEPLOYER_ADDRESS")

mhc = MetaHealthChain(BLOCKCHAIN_PROVIDER, NETWORK_NODES, contract_abi=CONTRACT_ABI, contract_addr=CONTRACT_ADDR, deployer_account=DEPLOYER)

class PatientData(BaseModel):
    id: str
    medical_record: dict

class ConsentRequest(BaseModel):
    patient_addr: str
    cid: str
    purpose: str
    expiry_ts: int

class NFHTRequest(BaseModel):
    nfht: str

@app.post("/tokenize")
def tokenize(data: PatientData):
    nfht = mhc.tokenize_health_data(data.dict())
    return {"nfht": nfht}

@app.post("/store_record")
def store_record(data: PatientData):
    result = mhc.store_patient_record(data.dict(), signer_private_placeholder="dev_key")
    return result

@app.post("/train_fl")
def train_fl(datasets: List[Dict]):
    result = mhc.federated_learning_train(datasets)
    return result

@app.post("/avatar_interact")
def avatar_interact(avatar1: Dict, avatar2: Dict, data_context: Dict):
    allowed = mhc.avatar_interaction_handler(avatar1, avatar2, data_context)
    return {"allowed": allowed}


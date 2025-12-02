{"id":"48322","variant":"standard"}
# ipfs_client.py
import json
from typing import Tuple
try:
    import ipfshttpclient
except Exception:
    ipfshttpclient = None

class IPFSClient:
    def __init__(self, addr: str = "/ip4/127.0.0.1/tcp/5001/http"):
        if ipfshttpclient:
            self.client = ipfshttpclient.connect(addr)
        else:
            self.client = None

    def add_json(self, obj) -> str:
        """
        Add JSON object to IPFS, return CID.
        """
        if not self.client:
            raise RuntimeError("ipfshttpclient not installed or not connected")
        res = self.client.add_json(obj)
        return res

    def add_file(self, filepath: str) -> str:
        res = self.client.add(filepath)
        return res['Hash'] if isinstance(res, dict) and 'Hash' in res else res

    def get_json(self, cid: str):
        return self.client.get_json(cid)


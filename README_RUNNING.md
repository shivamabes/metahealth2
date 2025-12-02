{"id":"48332","variant":"standard"}

```markdown
# Quick run instructions (development)

1. Create and activate venv:

   # Windows (PowerShell)

   python -m venv .venv
   .venv\Scripts\Activate.ps1

2. Install Python deps:
   pip install --upgrade pip
   pip install web3 ipfshttpclient fastapi uvicorn requests py_ecc

   Optional libs (when you add real ZK / ABE / MPC):

   - circom + snarkjs (NodeJS)
   - charm-crypto (for ABE)
   - MPyC or CrypTen for MPC
   - TensorFlow / PyTorch for ML

3. Start local blockchain (Ganache):
   npm install -g ganache
   ganache

4. Start IPFS (optional, for actual IPFS storage):

   # Install IPFS desktop or go-ipfs

   ipfs init
   ipfs daemon

5. Deploy `ConsentRegistry.sol`:

   - Use Hardhat or Remix to compile and deploy to Ganache.
   - Save ABI and deployed address; set env var CONSENT_CONTRACT_ADDR and update CONTRACT_ABI in `api_server.py`/`consent_manager.py`.

6. Run FastAPI:
   uvicorn api_server:app --reload --host 0.0.0.0 --port 8000

7. Call endpoints:
   - POST /tokenize with JSON patient payload
   - POST /store_record to push to IPFS & create provenance hash
   - POST /train_fl with list of datasets (demo)

Notes:

- Many functions are placeholders and must be replaced by production-grade implementations.
- Private keys must be managed securely (not hard-coded). Use environment variables or a secrets manager.
- For ZK circuits, compile using circom/ZoKrates and implement the CLI calls in zk_interface.py.
```

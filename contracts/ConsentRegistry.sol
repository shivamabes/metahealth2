{"id":"48320","variant":"standard"}
```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.17;

/**
 * ConsentRegistry.sol
 * Very small consent registry for prototyping.
 * Each consent has an id, owner (patient), cid (off-chain signed consent receipt / JSON-LD),
 * status (active/revoked), purpose and expiry timestamp.
 *
 * In production: add access control, events, gas optimization, and formal verification.
 */

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract ConsentRegistry is ERC721, Ownable {
    struct Consent {
        string cid; // IPFS CID or URL to signed consent receipt
        string purpose;
        uint256 expiry; // unix timestamp
        bool revoked;
    }

    // consentId -> Consent
    mapping(uint256 => Consent) public consents;
    uint256 public nextConsentId = 1;

    event ConsentIssued(uint256 indexed consentId, address indexed patient, string cid);
    event ConsentRevoked(uint256 indexed consentId, address indexed patient);

    constructor() ERC721("ConsentRegistry", "CNST") {}

    function issueConsent(address patient, string calldata cid, string calldata purpose, uint256 expiry) external onlyOwner returns (uint256) {
        uint256 cidNum = nextConsentId++;
        consents[cidNum] = Consent({cid: cid, purpose: purpose, expiry: expiry, revoked: false});
        _mint(patient, cidNum);
        emit ConsentIssued(cidNum, patient, cid);
        return cidNum;
    }

    function revokeConsent(uint256 consentId) external {
        require(_exists(consentId), "Consent does not exist");
        address owner = ownerOf(consentId);
        require(msg.sender == owner || msg.sender == owner(), "Only owner or contract owner can revoke");
        consents[consentId].revoked = true;
        emit ConsentRevoked(consentId, owner);
    }

    function isConsentActive(uint256 consentId) external view returns (bool) {
        if (!_exists(consentId)) return false;
        Consent memory c = consents[consentId];
        if (c.revoked) return false;
        if (c.expiry != 0 && block.timestamp > c.expiry) return false;
        return true;
    }

    function getConsentCid(uint256 consentId) external view returns (string memory) {
        require(_exists(consentId), "Consent does not exist");
        return consents[consentId].cid;
    }
}
```

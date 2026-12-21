// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract StrawberryTraceability {
    struct Event {
        string batchId;
        string action;
        string location;
        uint256 timestamp;
        string vcHash;
        address performer;
    }

    mapping(string => Event[]) public batchHistory;
    
    event EventRecorded(string batchId, string action, string vcHash);

    function recordEvent(
        string memory _batchId,
        string memory _action,
        string memory _location,
        string memory _vcHash
    ) public {
        Event memory newEvent = Event({
            batchId: _batchId,
            action: _action,
            location: _location,
            timestamp: block.timestamp,
            vcHash: _vcHash,
            performer: msg.sender
        });
        
        batchHistory[_batchId].push(newEvent);
        emit EventRecorded(_batchId, _action, _vcHash);
    }

    function getHistory(string memory _batchId) public view returns (Event[] memory) {
        return batchHistory[_batchId];
    }
}

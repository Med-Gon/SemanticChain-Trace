"""Ledger back-ends used by the Semantic Bridge for hash anchoring.

HashChainLedger  : the original in-process SHA-256 hash chain
                   (app.core.blockchain), kept for offline demos.
EthereumLedger   : anchors through the StrawberryTraceability contract
                   (contracts/Traceability.sol) on an EVM JSON-RPC node,
                   e.g. a local Ganache instance. Each call waits for the
                   transaction receipt, so the measured time covers
                   submission and block inclusion.
"""
from __future__ import annotations

import time
from pathlib import Path

from app.core.blockchain import BlockchainService


class HashChainLedger:
    name = "hash-chain"

    def __init__(self):
        self._chain = BlockchainService()

    def anchor(self, batch_id: str, action: str, location: str,
               digest: str) -> dict:
        t0 = time.perf_counter()
        blk = self._chain.add_block({"batch": batch_id, "action": action,
                                     "location": location, "hash": digest})
        return {"ref": blk.hash, "block": blk.index,
                "submit_ms": (time.perf_counter() - t0) * 1000,
                "inclusion_ms": 0.0}

    def lookup(self, batch_id: str) -> list[str]:
        return [b.data["hash"] for b in self._chain.chain[1:]
                if isinstance(b.data, dict) and b.data.get("batch") == batch_id]


class EthereumLedger:
    name = "ethereum"

    def __init__(self, rpc_url: str, contract_path: str | Path,
                 solc_version: str = "0.8.19"):
        import solcx
        from web3 import Web3

        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 60}))
        if not self.w3.is_connected():
            raise ConnectionError(f"no EVM node at {rpc_url}")
        src = Path(contract_path).read_text(encoding="utf-8")
        out = solcx.compile_source(src, output_values=["abi", "bin"],
                                   solc_version=solc_version)
        _, iface = next(iter(out.items()))
        self.account = self.w3.eth.accounts[0]
        factory = self.w3.eth.contract(abi=iface["abi"], bytecode=iface["bin"])
        tx = factory.constructor().transact({"from": self.account})
        rcpt = self.w3.eth.wait_for_transaction_receipt(tx)
        self.contract = self.w3.eth.contract(address=rcpt.contractAddress,
                                             abi=iface["abi"])
        self.address = rcpt.contractAddress

    def anchor(self, batch_id: str, action: str, location: str,
               digest: str) -> dict:
        t0 = time.perf_counter()
        tx = self.contract.functions.recordEvent(
            batch_id, action, location, digest).transact({"from": self.account})
        t1 = time.perf_counter()
        rcpt = self.w3.eth.wait_for_transaction_receipt(tx, poll_latency=0.01)
        t2 = time.perf_counter()
        return {"ref": tx.hex(), "block": rcpt.blockNumber,
                "gas": rcpt.gasUsed,
                "submit_ms": (t1 - t0) * 1000,
                "inclusion_ms": (t2 - t1) * 1000}

    def lookup(self, batch_id: str) -> list[str]:
        return [e[4] for e in self.contract.functions.getHistory(batch_id).call()]

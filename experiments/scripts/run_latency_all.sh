#!/bin/bash
# Run every timing experiment in sequence on an otherwise idle machine.
set -e
cd "$(dirname "$0")/.."
source .venv/Scripts/activate
export PYTHONIOENCODING=utf-8
python scripts/04_pipeline_latency.py --ledger hashchain --n 500 --tag hashchain > logs_lat_hashchain.log 2>&1
docker rm -f sct-ganache >/dev/null 2>&1 || true
docker run -d --name sct-ganache -p 8545:8545 trufflesuite/ganache:v7.9.2 --wallet.deterministic --chain.chainId 1337 --logging.quiet >/dev/null
sleep 8
python scripts/04_pipeline_latency.py --ledger ganache --n 500 --tag ganache_instant > logs_lat_ganache_instant.log 2>&1
docker rm -f sct-ganache >/dev/null
docker run -d --name sct-ganache -p 8545:8545 trufflesuite/ganache:v7.9.2 --wallet.deterministic --chain.chainId 1337 --miner.blockTime 1 --logging.quiet >/dev/null
sleep 8
python scripts/04_pipeline_latency.py --ledger ganache --n 100 --warmup 5 --tag ganache_1s > logs_lat_ganache_1s.log 2>&1
docker rm -f sct-ganache >/dev/null
python scripts/06_reasoner_scaling.py > logs_microbench.log 2>&1
echo ALL_DONE

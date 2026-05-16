#!/usr/bin/env python3
"""chain-check: zero-config CLI for inspecting EVM wallets across chains."""
from __future__ import annotations

import argparse
import re
import sys
from typing import Any

import requests

CHAINS: dict[str, dict[str, str]] = {
    "eth":      {"name": "Ethereum",  "rpc": "https://ethereum-rpc.publicnode.com",     "symbol": "ETH"},
    "bsc":      {"name": "BNB Chain", "rpc": "https://bsc-rpc.publicnode.com",          "symbol": "BNB"},
    "polygon":  {"name": "Polygon",   "rpc": "https://polygon-bor-rpc.publicnode.com",  "symbol": "MATIC"},
    "arbitrum": {"name": "Arbitrum",  "rpc": "https://arbitrum-one-rpc.publicnode.com", "symbol": "ETH"},
    "base":     {"name": "Base",      "rpc": "https://base-rpc.publicnode.com",         "symbol": "ETH"},
    "optimism": {"name": "Optimism",  "rpc": "https://optimism-rpc.publicnode.com",     "symbol": "ETH"},
}

ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
TXHASH_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")


def rpc_call(url: str, method: str, params: list[Any] | None = None, timeout: float = 8.0) -> Any:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []}
    r = requests.post(url, json=payload, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(data["error"].get("message", "RPC error"))
    return data["result"]


def hex_to_int(h: str) -> int:
    return int(h, 16)


def wei_to_ether(wei: int) -> float:
    return wei / 1e18


def wei_to_gwei(wei: int) -> float:
    return wei / 1e9


def cmd_balance(args: argparse.Namespace) -> int:
    addr = args.address
    if not ADDRESS_RE.match(addr):
        print(f"error: invalid address: {addr}", file=sys.stderr)
        return 2
    print(f"balance for {addr}\n")
    for info in CHAINS.values():
        try:
            result = rpc_call(info["rpc"], "eth_getBalance", [addr, "latest"])
            bal = wei_to_ether(hex_to_int(result))
            print(f"  {info['name']:<10} {bal:>16.6f} {info['symbol']}")
        except Exception as e:  # noqa: BLE001
            print(f"  {info['name']:<10} error: {e}")
    return 0


def cmd_gas(_: argparse.Namespace) -> int:
    print("current gas prices\n")
    for info in CHAINS.values():
        try:
            result = rpc_call(info["rpc"], "eth_gasPrice")
            price = wei_to_gwei(hex_to_int(result))
            print(f"  {info['name']:<10} {price:>10.3f} gwei")
        except Exception as e:  # noqa: BLE001
            print(f"  {info['name']:<10} error: {e}")
    return 0


def cmd_tx(args: argparse.Namespace) -> int:
    chain = args.chain
    if chain not in CHAINS:
        print(f"error: unknown chain '{chain}'. options: {', '.join(CHAINS)}", file=sys.stderr)
        return 2
    txhash = args.txhash
    if not TXHASH_RE.match(txhash):
        print(f"error: invalid tx hash: {txhash}", file=sys.stderr)
        return 2
    info = CHAINS[chain]
    tx = rpc_call(info["rpc"], "eth_getTransactionByHash", [txhash])
    if tx is None:
        print(f"transaction not found on {info['name']}")
        return 1
    receipt = rpc_call(info["rpc"], "eth_getTransactionReceipt", [txhash])
    status = "pending"
    if receipt is not None:
        status = "success" if receipt.get("status") == "0x1" else "failed"
    print(f"chain    : {info['name']}")
    print(f"hash     : {tx['hash']}")
    print(f"status   : {status}")
    print(f"block    : {hex_to_int(tx['blockNumber']) if tx.get('blockNumber') else 'pending'}")
    print(f"from     : {tx['from']}")
    print(f"to       : {tx.get('to') or '(contract creation)'}")
    print(f"value    : {wei_to_ether(hex_to_int(tx['value'])):.6f} {info['symbol']}")
    print(f"gas      : {hex_to_int(tx['gas'])}")
    if tx.get("gasPrice"):
        print(f"gasPrice : {wei_to_gwei(hex_to_int(tx['gasPrice'])):.3f} gwei")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    addr = args.address
    if ADDRESS_RE.match(addr):
        print(f"valid: {addr.lower()}")
        return 0
    print(f"invalid: {addr}", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="chain-check", description="Quick EVM multi-chain wallet & gas inspector.")
    sub = p.add_subparsers(dest="command", required=True)

    b = sub.add_parser("balance", help="Show native balance across all chains")
    b.add_argument("address")
    b.set_defaults(func=cmd_balance)

    g = sub.add_parser("gas", help="Show current gas price on all chains")
    g.set_defaults(func=cmd_gas)

    t = sub.add_parser("tx", help="Show details of a transaction on a chain")
    t.add_argument("chain", choices=list(CHAINS))
    t.add_argument("txhash")
    t.set_defaults(func=cmd_tx)

    v = sub.add_parser("validate", help="Validate an EVM address format")
    v.add_argument("address")
    v.set_defaults(func=cmd_validate)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

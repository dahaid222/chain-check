# chain-check

A zero-config CLI for inspecting EVM wallets across multiple chains. One Python file, one dependency, no API keys.

## Why

You should not need a 20 MB Etherscan SDK to answer:

- "what's my balance on Polygon and Arbitrum right now?"
- "what's gas costing across chains?"
- "did this transaction succeed?"

`chain-check` calls public JSON-RPC endpoints directly and prints the answer.

## Install

```bash
git clone https://github.com/dahaid222/chain-check.git
cd chain-check
pip install -r requirements.txt
```

## Usage

```bash
# Native balance across Ethereum, BNB Chain, Polygon, Arbitrum, Base, Optimism
python chain_check.py balance 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045

# Current gas price on every supported chain
python chain_check.py gas

# Transaction details (chain key = eth / bsc / polygon / arbitrum / base / optimism)
python chain_check.py tx eth 0x...

# Quick address format validation
python chain_check.py validate 0x...
```

### Example output

```
$ python chain_check.py gas
current gas prices

  Ethereum        12.430 gwei
  BNB Chain        3.000 gwei
  Polygon         30.500 gwei
  Arbitrum         0.012 gwei
  Base             0.005 gwei
  Optimism         0.001 gwei
```

## Supported chains

| Key        | Chain     | RPC                                |
|------------|-----------|------------------------------------|
| `eth`      | Ethereum  | ethereum-rpc.publicnode.com        |
| `bsc`      | BNB Chain | bsc-rpc.publicnode.com             |
| `polygon`  | Polygon   | polygon-bor-rpc.publicnode.com     |
| `arbitrum` | Arbitrum  | arbitrum-one-rpc.publicnode.com    |
| `base`     | Base      | base-rpc.publicnode.com            |
| `optimism` | Optimism  | optimism-rpc.publicnode.com        |

All endpoints provided free by [publicnode.com](https://publicnode.com).

Add a chain by appending an entry to `CHAINS` in `chain_check.py`.

## Tests

```bash
pip install pytest
pytest
```

## License

MIT

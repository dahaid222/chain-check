import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chain_check  # noqa: E402


def test_address_regex_valid():
    assert chain_check.ADDRESS_RE.match("0x" + "a" * 40)
    assert chain_check.ADDRESS_RE.match("0x" + "0" * 40)


def test_address_regex_invalid():
    assert not chain_check.ADDRESS_RE.match("0x123")
    assert not chain_check.ADDRESS_RE.match("a" * 42)
    assert not chain_check.ADDRESS_RE.match("0xZZZ" + "a" * 37)


def test_txhash_regex():
    assert chain_check.TXHASH_RE.match("0x" + "a" * 64)
    assert not chain_check.TXHASH_RE.match("0x" + "a" * 63)


def test_wei_conversion():
    assert chain_check.wei_to_ether(10**18) == 1.0
    assert chain_check.wei_to_gwei(10**9) == 1.0


def test_hex_to_int():
    assert chain_check.hex_to_int("0x10") == 16
    assert chain_check.hex_to_int("0xff") == 255


def test_chains_have_required_fields():
    for info in chain_check.CHAINS.values():
        assert "name" in info
        assert "rpc" in info
        assert "symbol" in info
        assert info["rpc"].startswith("https://")

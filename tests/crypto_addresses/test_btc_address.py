"""Test BTC address."""

# external
import pytest

# local
from validators import ValidationError, btc_address


@pytest.mark.parametrize(
    "value",
    [
        # P2PKH (Pay-to-PubkeyHash) type
        "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2",
        # P2SH (Pay to script hash) type
        "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy",
        # Bech32/segwit type
        "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
        "bc1qc7slrfxkknqcq2jevvvkdgvrt8080852dfjewde450xdlk4ugp7szw5tk9",
        # Bech32/segwit testnet (tb prefix)
        "tb1qw508d6qejxtdg4y5r3zarvary0c5xw7kxpjzsx",
        "tb1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3q0sl5k7",
        # taproot (bech32m, witness v1)
        "bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr",
        "BC1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4",
    ],
)
def test_returns_true_on_valid_btc_address(value: str):
    """Test returns true on valid btc address."""
    assert btc_address(value)


@pytest.mark.parametrize(
    "value",
    [
        "ff3Cwgr2g7vsi1bXDUkpEnVoRLA9w4FZfC69",
        "b3Cgwgr2g7vsi1bXyjyDUkphEnVoRLA9w4FZfC69",
        # incorrect header
        "1BvBMsEYstWetqTFn5Au4m4GFg7xJaNVN2",
        # incorrect checksum
        "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLz",
        # segwit without the "1" separator / witness version
        "bc0" + "q" * 14,
        "bc3" + "q" * 20,
        # segwit with a corrupted checksum
        "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5",
        # mixed-case bech32 is invalid (BIP-173)
        "bc1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4",
    ],
)
def test_returns_failed_validation_on_invalid_btc_address(value: str):
    """Test returns failed validation on invalid btc address."""
    assert isinstance(btc_address(value), ValidationError)

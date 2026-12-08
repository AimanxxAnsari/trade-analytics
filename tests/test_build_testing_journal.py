"""The build script finds its account by the stored address hash, never by the address."""

import hashlib
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_testing_journal.py"


def _module():
    spec = importlib.util.spec_from_file_location("build_testing_journal", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_account_is_found_by_its_hash(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = _module()
    src = tmp_path / "fills.csv"
    pd.DataFrame({"Account": ["0xaaa", "0xbbb", "0xaaa"]}).to_csv(src, index=False)
    monkeypatch.setattr(mod, "ACCOUNT_SHA256", hashlib.sha256(b"0xbbb").hexdigest())
    assert mod.find_account(src) == "0xbbb"
    monkeypatch.setattr(mod, "ACCOUNT_SHA256", hashlib.sha256(b"0xccc").hexdigest())
    with pytest.raises(SystemExit):
        mod.find_account(src)


def test_no_wallet_address_is_stored() -> None:
    assert "0x" not in SCRIPT.read_text().split("ACCOUNT_SHA256 = ")[1].splitlines()[0]

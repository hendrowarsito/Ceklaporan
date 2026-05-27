import json
import os
import pytest
import Ceklaporan5


def test_load_data_returns_empty_dict_when_file_missing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = Ceklaporan5.load_data()
    assert result == {}


def test_save_and_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {"LaporanA": {"frasa satu": 2, "frasa dua": 3}}
    Ceklaporan5.save_data(data)
    assert Ceklaporan5.load_data() == data


def test_save_creates_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Ceklaporan5.save_data({"key": "value"})
    assert os.path.exists(tmp_path / "data_laporan.json")


def test_load_data_reads_existing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    expected = {"Laporan1": {"term": 5}}
    with open(tmp_path / "data_laporan.json", "w") as f:
        json.dump(expected, f)
    assert Ceklaporan5.load_data() == expected


def test_save_data_writes_valid_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Ceklaporan5.save_data({"a": 1, "b": [1, 2, 3]})
    with open(tmp_path / "data_laporan.json") as f:
        parsed = json.load(f)
    assert parsed == {"a": 1, "b": [1, 2, 3]}


def test_save_data_uses_indented_format(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Ceklaporan5.save_data({"x": 1})
    raw = (tmp_path / "data_laporan.json").read_text()
    assert "    " in raw


def test_save_data_overwrites_existing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Ceklaporan5.save_data({"first": True})
    Ceklaporan5.save_data({"second": True})
    assert Ceklaporan5.load_data() == {"second": True}


def test_save_and_load_empty_dict(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Ceklaporan5.save_data({})
    assert Ceklaporan5.load_data() == {}


def test_save_and_load_nested_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {
        "Laporan KJPP": {
            "nilai pasar": 3,
            "pendekatan data pasar": 1,
        }
    }
    Ceklaporan5.save_data(data)
    assert Ceklaporan5.load_data() == data


def test_load_data_does_not_create_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Ceklaporan5.load_data()
    assert not os.path.exists(tmp_path / "data_laporan.json")

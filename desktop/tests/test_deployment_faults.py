"""Regression tests for faults found while deploying Fortis on a clean machine."""
import os
import struct
import tempfile

import pytest

import engine.llama_engine as le
import engine.model_manager as mm
from core.config import settings
from engine.gguf_info import layer_count
from engine.runtime_check import incompatibility


@pytest.fixture
def models_dir(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "models_dir", str(tmp_path))
    monkeypatch.setattr(mm, "_STATE_FILE", str(tmp_path / "active_model.json"))
    return tmp_path


def _gguf(path, blocks):
    def text(s):
        return struct.pack("<Q", len(s)) + s

    body = b"GGUF" + struct.pack("<IQQ", 3, 0, 3)
    body += text(b"general.architecture") + struct.pack("<I", 8) + text(b"qwen35")
    body += text(b"general.tags") + struct.pack("<IIQ", 9, 8, 2) + text(b"a") + text(b"b")
    body += text(b"qwen35.block_count") + struct.pack("<II", 4, blocks)
    path.write_bytes(body)
    return str(path)


def test_suite_never_writes_to_the_real_data_folder():
    temp_root = os.path.realpath(tempfile.gettempdir())
    assert os.path.realpath(mm._STATE_FILE).startswith(temp_root)


@pytest.mark.parametrize("tier,filename", [
    ("4b", "Qwen3.5-4B-Q4_K_M.gguf"),
    ("2b", "Qwen3.5-2B-Q4_K_M.gguf"),
    ("0.8b", "Qwen3.5-0.8B-Q4_K_M.gguf"),
])
def test_downloaded_model_is_recognised(models_dir, tier, filename):
    (models_dir / filename).write_bytes(b"x")
    downloaded = [t for t, info in mm.tier_status().items() if info["downloaded"]]
    assert downloaded == [tier]


def test_existing_model_is_not_downloaded_again(models_dir, monkeypatch):
    from fastapi.testclient import TestClient
    from server.app import app

    (models_dir / "Qwen3.5-4B-Q4_K_M.gguf").write_bytes(b"x")
    started = []
    monkeypatch.setattr("server.app._download_worker", started.append)
    reply = TestClient(app).post("/api/model/download/4b").json()
    assert reply["status"] == "already_downloaded"
    assert started == []


def test_download_reports_progress(models_dir, monkeypatch):
    seen = []

    def fake_download(repo_id, filename, local_dir, tqdm_class=None, **_):
        with tqdm_class(total=100, disable=None) as bar:
            bar.update(25)
            bar.update(75)
        return os.path.join(local_dir, filename)

    monkeypatch.setattr("huggingface_hub.hf_hub_download", fake_download)
    monkeypatch.setattr(mm, "_pick_gguf_file", lambda repo, quant: "model.gguf")
    mm.download_tier("4b", progress_cb=seen.append)
    assert seen == [0.25, 1.0]


def test_layer_count(tmp_path):
    assert layer_count(_gguf(tmp_path / "m.gguf", 32)) == 32
    (tmp_path / "bad.gguf").write_bytes(b"GGUF\x03")
    assert layer_count(str(tmp_path / "bad.gguf")) is None
    assert layer_count(None) is None


def test_partial_offload_uses_real_layer_count(tmp_path, monkeypatch):
    path = _gguf(tmp_path / "m.gguf", 32)
    monkeypatch.setattr(settings, "n_gpu_layers", -1)
    monkeypatch.setattr(settings, "n_ctx", 8192)
    monkeypatch.setattr("engine.hardware.can_use_cuda", lambda: True)
    monkeypatch.setattr("engine.hardware.free_vram_gb", lambda: 1.35)
    monkeypatch.setattr(le, "_model_size_gb", lambda p: 2.0)  # needs 2.7 GB
    assert le._auto_gpu_layers(path) == 16


def test_out_of_memory_fallback_reduces_real_layers():
    assert le._oom_ladder(999, 33) == [24, 16, 0]


def test_avx512_build_rejected_on_cpu_without_it():
    assert incompatibility("CPU : AVX2 = 1 | AVX512 = 1 |", has_avx512=False)
    assert not incompatibility("CPU : AVX2 = 1 | AVX512 = 1 |", has_avx512=True)
    assert not incompatibility("CPU : AVX2 = 1 |", has_avx512=False)

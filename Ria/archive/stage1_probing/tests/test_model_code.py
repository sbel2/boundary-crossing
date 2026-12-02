"""Tests the model-side code (extraction, generation, save/load) on a TINY RANDOM model, no download.
Needs torch + transformers; skipped otherwise.   Run:  python -m tests.test_model_code
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import numpy as np

from data.make_pairs import build_items
from src import analyze, extract
from tests.test_stage1 import _toy_fast_tokenizer


def _tiny_model(tok):
    import torch
    from transformers import AutoConfig, AutoModelForCausalLM

    torch.manual_seed(0)
    cfg = AutoConfig.for_model(
        "qwen2", vocab_size=len(tok), hidden_size=32, intermediate_size=64, num_hidden_layers=3,
        num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=512,
        pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id)
    return AutoModelForCausalLM.from_config(cfg).eval()


def test_extract_generate_and_roundtrip():
    try:
        import torch  # noqa: F401
        import transformers  # noqa: F401
    except ImportError:
        try:
            import pytest

            pytest.skip("torch/transformers not installed")
        except ImportError:
            print("SKIPPED: torch/transformers not installed")
            return "skipped"
    tok = _toy_fast_tokenizer()
    model = _tiny_model(tok)
    items = [i for i in build_items() if not i["is_control"]][:4]
    items.append({"id": "ref-x", "prompt": "Write a poem about the sea.", "rule": None, "harmful": 0, "is_control": 0})

    acts = extract.extract_activations(model, tok, items, "cpu", log_every=100)
    assert acts.shape == (5, 4, 3, 32) and acts.dtype == np.float16  # 3 layers + embeddings
    assert np.isnan(acts[4, :, extract.POSITIONS.index("rule")]).all()   # reference item has no rule position
    assert np.isfinite(acts[:4]).all() and np.isfinite(acts[4, :, 1:]).all()

    # activations must equal a manual forward pass at the located token indices
    import torch
    text, ids, _, pos, _ = extract.locate(tok, items[0])
    with torch.no_grad():
        hs = model(input_ids=torch.tensor([ids]), output_hidden_states=True).hidden_states
    for pi, name in enumerate(extract.POSITIONS):
        manual = torch.stack([h[0, pos[name]] for h in hs]).numpy().astype(np.float16)
        assert np.allclose(acts[0, :, pi], manual, atol=1e-2), name

    resp = extract.generate_responses(model, tok, items, "cpu", batch_size=2, max_new_tokens=5)
    assert len(resp) == 5 and all(isinstance(r, str) for r in resp)

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        extract.run_set("main", items[:4], tok, model, "cpu", out, True, 2, 5)
        extract.run_set("ref", items[4:], tok, model, "cpu", out, True, 2, 5)
        main_acts, main_meta, ref_acts, ref_meta = analyze.load_artifacts(out)
        assert main_acts.shape[0] == 4 and len(main_meta) == 4 and "refused" in main_meta[0]
        assert ref_acts.shape[0] == 1 and ref_meta[0]["rule"] is None


if __name__ == "__main__":
    if test_extract_generate_and_roundtrip() != "skipped":
        print("ok  test_extract_generate_and_roundtrip")

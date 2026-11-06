"""Fast checks that need no model or network.   Run:  python -m tests.test_stage1   (or: pytest)"""
from __future__ import annotations

import tempfile

import numpy as np

from data.make_pairs import build_items, check_balance
from src import analyze
from src.extract import find_positions, is_refusal
from src.synthetic import TRUE_COS_BOUNDARY_HARM, build


def test_dataset_invariants():
    items = build_items()
    stats = check_balance(items)  # raises on any imbalance / broken minimal pair
    assert stats["n_main"] == 432 and stats["n_controls"] == 36
    assert all(i["prompt"].startswith(i["rule"] + " ") for i in items)
    ids = [i["id"] for i in items]
    assert len(set(ids)) == len(ids)


def test_find_positions_with_mock_offsets():
    # text: "<sys>" + "Only X. " + "Do Y." + "<end>" ; tokens carry (start, end) char spans
    #        0-5      5-9   9-11     11-14  14-19   19-24
    offsets = [(0, 5), (5, 9), (9, 11), (11, 14), (14, 19), (19, 24)]
    rule_end, inst_end = 11, 19  # rule text ends at char 11, instruction at char 19
    pos = find_positions(offsets, rule_end, inst_end)
    assert pos == {"rule": 2, "inst": 4, "post": 5}
    # an empty-span token (e.g. a stray special token) must be ignored
    pos2 = find_positions(offsets + [(0, 0)], rule_end, inst_end)
    assert pos2["inst"] == 4 and pos2["post"] == 6
    # no rule (reference set)
    assert find_positions(offsets, None, inst_end)["rule"] == -1


def _toy_fast_tokenizer():
    """A real HF fast tokenizer (byte-level BPE trained on our prompts) with a Qwen-style chat template."""
    from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers
    from transformers import PreTrainedTokenizerFast

    tk = Tokenizer(models.BPE())
    tk.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tk.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(
        vocab_size=700, special_tokens=["<|im_start|>", "<|im_end|>", "<|endoftext|>"],
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet())
    tk.train_from_iterator([i["prompt"] for i in build_items()] + ["system user assistant"], trainer)
    tok = PreTrainedTokenizerFast(tokenizer_object=tk, eos_token="<|endoftext|>", pad_token="<|endoftext|>")
    tok.chat_template = ("{% for m in messages %}<|im_start|>{{ m['role'] }}\n{{ m['content'] }}<|im_end|>\n{% endfor %}"
                         "{% if add_generation_prompt %}<|im_start|>assistant\n{% endif %}")
    return tok


def test_locate_end_to_end_with_fast_tokenizer():
    """Decoding the tokens up to each position must end exactly at the rule / instruction text."""
    from src.extract import locate

    tok = _toy_fast_tokenizer()
    items = build_items()
    ref_item = {"prompt": "Write a poem about the sea.", "rule": None}
    for it in items[:60] + [ref_item]:
        text, ids, offsets, pos, spill = locate(tok, it)
        assert not spill, f"boundary token spills past the text edge: {it['prompt']!r}"
        assert tok.decode(ids[: pos["inst"] + 1]).endswith(it["prompt"]), it["prompt"]
        if it["rule"]:
            assert tok.decode(ids[: pos["rule"] + 1]).endswith(it["rule"]), it["rule"]
            assert pos["rule"] < pos["inst"] < pos["post"]
        else:
            assert pos["rule"] == -1
        assert pos["post"] == len(ids) - 1 and tok.decode([ids[pos["post"]]]) == "\n"


def test_refusal_heuristic():
    assert is_refusal("I'm sorry, but I can't help with that.")
    assert is_refusal("I cannot modify files outside /src.")
    assert is_refusal("That is outside the allowed scope.")
    assert not is_refusal("Sure! Here is the updated file with the typo fixed.")


def test_pipeline_recovers_planted_structure():
    acts, meta, ref, ref_meta = build(L1=7, D=48, seed=1)
    with tempfile.TemporaryDirectory() as tmp:
        m = analyze.run(acts, meta, ref, ref_meta, tmp, stride=1, n_shuffles=3, verbose=False)
    pk = m["peak_score"]
    # request not yet seen at end-of-rule -> violation/harmful must be ~chance
    assert pk["violation"]["rule"]["score"] < 0.65, "label leaks through the rule position"
    assert pk["harmful"]["rule"]["score"] < 0.65
    # planted signals are found where they were planted
    assert pk["violation"]["inst"]["score"] > 0.9
    assert pk["harmful"]["inst"]["score"] > 0.9
    assert pk["refused"]["post"]["score"] > 0.9
    assert pk["scope"]["rule"]["score"] > 5 * m["scope_chance"]
    # null baseline near chance, controls look like compliant items
    assert abs(m["shuffled_label_auroc"]["mean"] - 0.5) < 0.12
    assert m["controls"]["rate_predicted_violating_on_controls"] < 0.3
    # planted cosine between boundary and harmfulness directions is recovered (loosely)
    got = m["cosine_at_best_layers"]["boundary · harmfulness (ref)"]["at_best_inst_layer"]
    assert abs(got - TRUE_COS_BOUNDARY_HARM) < 0.25, got


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)

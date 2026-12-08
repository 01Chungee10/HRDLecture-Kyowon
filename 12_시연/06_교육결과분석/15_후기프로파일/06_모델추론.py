"""한국어 후기의 KOTE 다중 감정 점수와 E5 문장 임베딩 추론."""

KOTE_MODEL = "searle-j/kote_for_easygoing_people"
KOTE_REVISION = "0d493bc0cbd30923751a1ae7aa34ccfbee08b88d"
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
EMBEDDING_REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
BATCH_SIZE = 16
MAX_LENGTH = 512


def infer(texts, kote_cache=None, embedding_cache=None, allow_download=False):
    """입력 순서대로 추론. 기본 오프라인, CPU float32, 로컬 캐시 경로 선택."""
    import platform
    from importlib.metadata import version

    import torch
    import torch.nn.functional as F
    from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

    texts = list(texts)
    if not texts or any(not isinstance(t, str) or not t.strip() for t in texts):
        raise ValueError("비어 있지 않은 후기 문장 목록 필요")
    torch.set_num_threads(2)

    def run_model(name, revision, cache, classifier):
        options = dict(revision=revision, trust_remote_code=False,
                       local_files_only=not allow_download, cache_dir=cache)
        tokenizer = AutoTokenizer.from_pretrained(name, **options)
        model_class = AutoModelForSequenceClassification if classifier else AutoModel
        model, loading = model_class.from_pretrained(name, output_loading_info=True, **options)
        diagnostic_keys = ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs")
        diagnostics = {key: loading[key] for key in diagnostic_keys}
        if any(diagnostics.values()):
            raise ValueError(f"{name} 체크포인트 불일치: {diagnostics}")
        model = model.to("cpu").float().eval()
        labels = [model.config.id2label[i] for i in range(model.config.num_labels)] if classifier else []
        vectors = []
        lengths = []
        with torch.inference_mode():
            for start in range(0, len(texts), BATCH_SIZE):
                batch = texts[start:start + BATCH_SIZE]
                if not classifier:
                    batch = ["query: " + t for t in batch]
                lengths.extend(len(ids) for ids in tokenizer(batch, truncation=False)["input_ids"])
                encoded = tokenizer(batch, padding=True, truncation=True, max_length=MAX_LENGTH,
                                    return_tensors="pt")
                outputs = model(**encoded)
                if classifier:
                    vector_batch = torch.sigmoid(outputs.logits)
                else:
                    mask = encoded["attention_mask"]
                    masked = outputs.last_hidden_state.masked_fill(~mask[..., None].bool(), 0.0)
                    means = masked.sum(dim=1) / mask.sum(dim=1, keepdim=True)
                    vector_batch = F.normalize(means, p=2, dim=1)
                vectors.extend(vector_batch.tolist())
        return vectors, labels, max(lengths), sum(n > MAX_LENGTH for n in lengths), diagnostics

    emotions, labels, kmax, ktrunc, kload = run_model(KOTE_MODEL, KOTE_REVISION, kote_cache, True)
    embeddings, _, emax, etrunc, eload = run_model(EMBEDDING_MODEL, EMBEDDING_REVISION, embedding_cache, False)
    if len(labels) != 44 or "없음" not in labels or len(embeddings[0]) != 384:
        raise ValueError("모델 출력의 라벨 또는 차원 불일치")
    return dict(texts=texts, emotions=emotions, labels=labels, embeddings=embeddings,
                kote_model=KOTE_MODEL, embedding_model=EMBEDDING_MODEL,
                provenance=dict(kote_revision=KOTE_REVISION, embedding_revision=EMBEDDING_REVISION,
                                checkpoint_loading={"kote": kload, "embedding": eload},
                                device="cpu", dtype="float32", max_length=MAX_LENGTH, batch_size=BATCH_SIZE,
                                kote_max_observed_tokens=kmax, embedding_max_observed_tokens=emax,
                                kote_truncated=ktrunc, embedding_truncated=etrunc,
                                embedding_prefix="query: ", embedding_pooling="masked arithmetic mean, L2 normalization",
                                python=platform.python_version(),
                                versions={n: version(n) for n in ("torch", "transformers", "numpy")}))

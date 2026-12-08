"""소규모 고유 후기의 코사인 평균연결 군집, 실루엣, 한 문장 제외 ARI."""
from collections import Counter
from importlib import import_module
from math import comb
from statistics import mean

cluster = import_module("09_임베딩군집_스니펫")
cosine_distances = cluster.cosine_distances
average_linkage = cluster.average_linkage
silhouette = cluster.silhouette


def adjusted_rand(original, replicate, ids):
    base = {i: g for g, group in enumerate(original) for i in group}
    trial = {i: g for g, group in enumerate(replicate) for i in group}

    def pairs(counter):
        return sum(comb(n, 2) for n in counter.values())

    both = pairs(Counter((base[i], trial[i]) for i in ids))
    left = pairs(Counter(base[i] for i in ids))
    right = pairs(Counter(trial[i] for i in ids))
    expected = left * right / comb(len(ids), 2)
    denominator = (left + right) / 2 - expected
    return (both - expected) / denominator if denominator else 1.0


def compare(vectors):
    d = cosine_distances(vectors)
    ids = list(range(len(vectors)))
    if len(ids) < 5:
        raise ValueError("후보 비교와 한 문장 제외 재적합에 고유 문장 5개 이상 필요")
    fits = average_linkage(ids, d, 2)
    candidates, choice = cluster.rank_partitions(fits, d)
    k = choice["k"]
    groups = fits[k]
    aris = []
    for dropped in ids:
        remaining = [i for i in ids if i != dropped]
        trial = average_linkage(remaining, d, k)[k]
        aris.append(adjusted_rand(groups, trial, remaining))
    return d, groups, dict(k=k, silhouette=choice["silhouette"],
                           candidates=candidates, loo_ari_mean=mean(aris),
                           loo_ari_min=min(aris), loo_ari_max=max(aris),
                           loo_ari_by_omitted_text=aris,
                           method="코사인 거리·평균연결·결정론적 계층 군집",
                           selection="각 군집 고유 2문장 이상인 분할 중 실루엣 최대. 전부 단일문장 군집 포함 시 모든 후보 비교. 동률 시 작은 k.")

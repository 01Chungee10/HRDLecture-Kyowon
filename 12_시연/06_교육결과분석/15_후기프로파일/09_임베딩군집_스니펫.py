"""후기 CSV와 문장 임베딩 JSON에서 군집을 직접 계산합니다."""

# HRD_KOREAN_TABLE_IO_BEGIN
import csv as _hrd_csv
_HRD_INTERNAL = {'응답번호': 'response_id', '주관식의견': 'comment'}

def _hrd_dict_reader(*args, **kwargs):
    reader = _hrd_csv.DictReader(*args, **kwargs)
    reader.fieldnames = [_HRD_INTERNAL.get(k, k) for k in (reader.fieldnames or [])]
    return reader

# HRD_KOREAN_TABLE_IO_END

import csv
import json
import re
from collections import defaultdict
from itertools import combinations
from math import atan2, cos, isfinite, sin, sqrt
from pathlib import Path
from statistics import mean


def response_label(response_id):
    match = re.fullmatch(r"AX_S([0-9]{3})", response_id)
    return f"응답 {int(match[1])}번" if match else response_id


def cosine_distances(vectors):
    rows = []
    for row in vectors:
        norm = sqrt(sum(x * x for x in row))
        if not isfinite(norm) or norm == 0:
            raise ValueError("코사인 거리를 계산하려면 유한한 0 이외의 벡터가 필요합니다.")
        rows.append([x / norm for x in row])
    return [[max(0.0, 1.0 - sum(a * b for a, b in zip(left, right)))
             for right in rows] for left in rows]


def average_linkage(ids, distances, min_k, merges=None):
    """동거리 병합 시 고유 문장의 첫 등장 순서 사용."""
    groups = [(i,) for i in ids]
    node_ids = {group: group[0] for group in groups}
    partitions = {len(groups): list(groups)}
    while len(groups) > min_k:
        def between(pair):
            left, right = pair
            return (mean(distances[i][j] for i in left for j in right), left, right)
        height, left, right = min(between(pair) for pair in combinations(groups, 2))
        joined = tuple(sorted(left + right))
        if merges is not None:
            node_ids[joined] = len(distances) + len(merges)
            merges.append(dict(id=node_ids[joined], left=node_ids[left], right=node_ids[right],
                               height=height, size=len(joined)))
        groups = [group for group in groups if group != left and group != right]
        groups.append(joined)
        groups.sort()
        partitions[len(groups)] = list(groups)
    return partitions


def silhouette(groups, distances):
    scores = []
    for group in groups:
        for i in group:
            if len(group) == 1:
                scores.append(0.0)
                continue
            within = mean(distances[i][j] for j in group if j != i)
            nearest = min(mean(distances[i][j] for j in other)
                          for other in groups if other != group)
            largest = max(within, nearest)
            scores.append((nearest - within) / largest if largest else 0.0)
    return mean(scores)


def rank_partitions(fits, distances):
    candidates = []
    n = len(distances)
    for k in range(2, min(5, n - 2) + 1):
        groups = fits[k]
        candidates.append(dict(k=k, min_unique=min(map(len, groups)),
                               silhouette=silhouette(groups, distances)))
    eligible = [row for row in candidates if row["min_unique"] >= 2] or candidates
    best = max(eligible, key=lambda row: (row["silhouette"], -row["k"]))
    return candidates, best


def pca_map(vectors):
    """중심화한 문장 간 내적 행렬을 Jacobi 회전으로 대각화해 PC1·PC2 산출."""
    n = len(vectors)
    center = [mean(column) for column in zip(*vectors)]
    centered = [[x - m for x, m in zip(row, center)] for row in vectors]
    gram = [[sum(x * y for x, y in zip(left, right)) for right in centered]
            for left in centered]
    axes = [[float(i == j) for j in range(n)] for i in range(n)]
    total = sum(gram[i][i] for i in range(n))
    tolerance = total * 1e-14
    for _ in range(50):
        changed = False
        for p, q in combinations(range(n), 2):
            cross = gram[p][q]
            if abs(cross) <= tolerance:
                continue
            changed = True
            a, b = gram[p][p], gram[q][q]
            angle = atan2(2 * cross, a - b) / 2
            c, s = cos(angle), sin(angle)
            for i in range(n):
                if i != p and i != q:
                    u, v = gram[i][p], gram[i][q]
                    gram[i][p] = gram[p][i] = c * u + s * v
                    gram[i][q] = gram[q][i] = -s * u + c * v
                u, v = axes[i][p], axes[i][q]
                axes[i][p], axes[i][q] = c * u + s * v, -s * u + c * v
            gram[p][p] = c * c * a + 2 * c * s * cross + s * s * b
            gram[q][q] = s * s * a - 2 * c * s * cross + c * c * b
            gram[p][q] = gram[q][p] = 0.0
        if not changed:
            break
    else:
        raise ArithmeticError("주성분 계산이 수렴하지 않았습니다.")

    coordinates, ratios = [], []
    for j in sorted(range(n), key=lambda i: -gram[i][i])[:2]:
        eigenvalue = gram[j][j] if gram[j][j] > tolerance else 0.0
        scores = [axes[i][j] * sqrt(eigenvalue) for i in range(n)]
        # 절댓값이 가장 큰 문장을 양의 방향에 두어 축 방향을 고정합니다.
        if max(scores, key=abs) < 0:
            scores = [-value for value in scores]
        coordinates.append(scores)
        ratios.append(min(1.0, eigenvalue / total) if total else 0.0)
    return list(zip(*coordinates)), ratios


def medoid_index(group, distances):
    return min(group, key=lambda i: sum(distances[i][j] for j in group if i != j))


def build_visualization(vectors, responses, groups, distances, score, merges=None):
    coordinates, ratios = pca_map(vectors)
    if merges is None:
        merges = []
        average_linkage(range(len(vectors)), distances, min_k=1, merges=merges)
    texts = list(responses)
    points = []
    for number, group in enumerate(groups, start=1):
        medoid = medoid_index(group, distances)
        for i in group:
            x, y = coordinates[i]
            ids = responses[texts[i]]
            points.append(dict(index=i, x=x, y=y, cluster=f"G{number}", text=texts[i],
                               response_ids=ids, n_responses=len(ids), is_medoid=i == medoid))
    return dict(version=1, n_unique=len(vectors), n_responses=sum(map(len, responses.values())),
                selected_k=len(groups), silhouette=score,
                projection=dict(method="PCA", dimensions=len(vectors[0]), explained_variance_ratio=ratios),
                points=sorted(points, key=lambda point: point["index"]), merges=merges)


def cluster_plot_svg(payload):
    """PCA 좌표와 군집 배정을 독립적으로 열 수 있는 SVG 그림으로 만듭니다."""
    from html import escape
    from math import floor, log10

    points = payload["points"]
    ratios = payload["projection"]["explained_variance_ratio"]
    xs, ys = ([p[axis] for p in points] for axis in ("x", "y"))
    middle_x, middle_y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = 1.18 * max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
    left, top, side = 49, 45, 235
    groups = sorted({p["cluster"] for p in points})
    colors = ("#21618c", "#a54b10", "#504ca1", "#865176", "#446529")
    height = max(342, 125 + 64 * len(groups))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="530" height="{height}" viewBox="0 0 530 {height}" role="img" '
           'aria-label="고유 후기 문장의 PCA 군집도" font-family="Noto Sans KR, Malgun Gothic, sans-serif" fill="#222">',
           '<title>후기 문장 군집도</title>', '<rect width="100%" height="100%" fill="white"/>']

    def label(x, y, value, size=12, anchor="start", color="#36404a"):
        svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
                   f'fill="{color}">{escape(str(value))}</text>')

    def marker(x, y, group_index, medoid):
        color = colors[group_index % len(colors)]
        if group_index == 1:
            svg.append(f'<path d="M{x:.2f},{y-6:.2f} l6,6 -6,6 -6,-6 Z" fill="{color}"/>')
        elif group_index == 2:
            svg.append(f'<rect x="{x-5:.2f}" y="{y-5:.2f}" width="10" height="10" fill="{color}"/>')
        elif group_index == 3:
            svg.append(f'<path d="M{x:.2f},{y-6:.2f} l6,10 h-12 Z" fill="{color}"/>')
        elif group_index == 4:
            svg.append(f'<path d="M{x-3:.2f},{y-5:.2f} h6 l3,5 -3,5 h-6 l-3,-5 Z" fill="{color}"/>')
        else:
            svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5.7" fill="{color}"/>')
        if medoid:
            svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.6" fill="none" stroke="white" stroke-width="1.4"/>')

    label(left, 27, f'주성분 2 ({ratios[1]:.1%})', 14)
    ideal_step = span / 4
    magnitude = 10 ** floor(log10(ideal_step))
    step = min((magnitude * n for n in (1, 2, 2.5, 5, 10)), key=lambda v: abs(v - ideal_step))
    for axis, middle in (("x", middle_x), ("y", middle_y)):
        low = middle - span / 2
        for tick_index in range(floor(low / step), floor((low + span) / step) + 1):
            value = tick_index * step
            if value < low:
                continue
            position = (value - low) * side / span
            x, y = left + position, top + side - position
            endpoints = (x, top, x, top + side) if axis == "x" else (left, y, left + side, y)
            x1, y1, x2, y2 = endpoints
            stroke = "#a9b7bf" if tick_index == 0 else "#e4e9ed"
            svg.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}"/>')
            if axis == "x":
                label(x, top + side + 16, f"{value:.2g}", 11, "middle")
            else:
                label(left - 5, y + 4, f"{value:.2g}", 11, "end")
    label(left + side / 2, top + side + 36, f'주성분 1 ({ratios[0]:.1%})', 14, "middle")
    for p in points:
        x = left + side * (0.5 + (p["x"] - middle_x) / span)
        y = top + side * (0.5 - (p["y"] - middle_y) / span)
        group = escape(p["cluster"])
        response_id = p["response_ids"][0]
        svg.append(f'<g data-leaf="{p["index"]}" data-cluster="{group}" '
                   f'data-response-id="{escape(response_id)}" data-n-responses="{p["n_responses"]}">'
                   f'<title>{group} · {escape(response_label(response_id))} · '
                   f'{p["n_responses"]}건 · {escape(p["text"])}</title>')
        marker(x, y, groups.index(p["cluster"]), p["is_medoid"])
        svg.append('</g>')
    label(310, 54, "군집별 문장과 응답", 17)
    for i, group in enumerate(groups):
        members = [p for p in points if p["cluster"] == group]
        representative = next(p for p in members if p["is_medoid"])
        y = 88 + i * 64
        marker(317, y - 5, i, False)
        label(330, y, f'{group} · {len(members)}문장 / {sum(p["n_responses"] for p in members)}건', 15)
        label(330, y + 21, f'대표 문장 · {response_label(representative["response_ids"][0])}', 13)
    label(310, 103 + 64 * len(groups), "흰 고리 = 대표 문장", 12)
    label(20, height - 8, f'점 하나 = 고유 문장 하나 · 두 축의 설명 분산 {sum(ratios):.1%}', 13)
    return "".join(svg) + "</svg>"


def save_cluster_plot(payload, output):
    path = output / "군집도.svg"
    path.write_text(cluster_plot_svg(payload), encoding="utf-8")
    print(f"그림 {path}")
    try:
        shell = get_ipython()
    except NameError:
        return
    if getattr(shell, "kernel", None) is not None:
        from IPython.display import SVG, display
        display(SVG(filename=str(path)))


def main():
    # 저장소에서 실행하거나 CSV와 JSON을 현재 작업 폴더에 둡니다.
    here = Path.cwd()
    evaluation = Path("12_시연/06_교육결과분석")
    survey_name = "02_교육후_설문.csv"
    prepared = evaluation / "02_준비자료" / survey_name
    root = next((p for p in (here, *here.parents) if (p / prepared).is_file()), None)
    survey = root / prepared if root else here / survey_name
    vectors_folder = root / evaluation / "15_후기프로파일" if root else here
    output = (root / "08_실습산출물/05_AX시연" if root else here) / "후기군집실습"
    vectors_file = output / "내_문장임베딩.json"
    if not vectors_file.exists():
        vectors_file = vectors_folder / "05_문장별모델값.json"
    model = json.loads(vectors_file.read_text(encoding="utf-8"))

    # 고유 문장마다 한 번만 군집을 계산하고, 응답 ID로 반복 건수를 복원합니다.
    responses = defaultdict(list)
    with survey.open(encoding="utf-8-sig", newline="") as file:
        for row in _hrd_dict_reader(file):
            text = row["comment"].strip()
            if text:
                responses[text].append(row["response_id"])
    texts = list(responses)
    vectors = model["embeddings"]
    if texts != model["texts"] or len(vectors) != len(texts):
        raise ValueError("입력 CSV의 고유 문장과 JSON의 벡터 순서를 확인하세요.")
    if len(texts) < 5 or any(len(vector) != 384 for vector in vectors):
        raise ValueError("이 실습에는 고유 문장 5개 이상과 384차원 E5 벡터가 필요합니다.")

    distances = cosine_distances(vectors)
    merges = []
    partitions = average_linkage(range(len(texts)), distances, min_k=1, merges=merges)
    candidates, best = rank_partitions(partitions, distances)
    print(f"입력 {vectors_file.name} · 유효 후기 {sum(map(len, responses.values()))}건 · 고유 {len(texts)}문장")
    for row in candidates:
        print(f"  k={row['k']}  실루엣 {row['silhouette']:.3f}  최소 {row['min_unique']}문장")
    print(f"선정 k={best['k']} · 실루엣 {best['silhouette']:.3f}")

    output.mkdir(parents=True, exist_ok=True)
    destination = output / "문장별_군집.csv"
    groups = partitions[best['k']]
    with destination.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["군집", "원문", "응답수", "응답ID", "대표문장"])
        for number, group in enumerate(groups, start=1):
            center = medoid_index(group, distances)
            count = sum(len(responses[texts[i]]) for i in group)
            representative = response_label(responses[texts[center]][0])
            print(f"G{number} · {len(group)}문장 · {count}건 · {representative} {texts[center]}")
            for i in group:
                ids = responses[texts[i]]
                writer.writerow([f"G{number}", texts[i], len(ids), "|".join(ids), int(i == center)])
    print(f"저장 {destination}")
    payload = build_visualization(vectors, responses, groups, distances, best["silhouette"], merges)
    (output / "군집시각화.json").write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False),
                                       encoding="utf-8")
    save_cluster_plot(payload, output)


if __name__ == "__main__":
    main()

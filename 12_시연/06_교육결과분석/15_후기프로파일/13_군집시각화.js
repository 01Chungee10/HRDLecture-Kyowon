// Display the PCA coordinates and cluster assignments calculated by the Python snippet.
(() => {
  const svgNamespace = "http://www.w3.org/2000/svg";
  const colors = ["#21618c", "#a54b10", "#504ca1", "#865176", "#446529"];
  const shapes = [
    "M12 2a10 10 0 1 1 0 20 10 10 0 1 1 0-20",
    "M12 1 23 12 12 23 1 12Z",
    "M3 3h18v18H3Z",
    "M12 1 23 21H1Z",
    "M7 2h10l6 10-6 10H7L1 12Z"
  ];
  const percent = value => (100 * value).toFixed(1) + "%";

  function responseLabel(id) {
    const match = /^AX_S([0-9]{3})$/.exec(id);
    return match ? "응답 " + Number(match[1]) + "번" : id;
  }

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function marker(groupIndex, medoid = false) {
    const svg = document.createElementNS(svgNamespace, "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    const shape = document.createElementNS(svgNamespace, "path");
    shape.setAttribute("d", shapes[groupIndex % shapes.length]);
    shape.setAttribute("fill", colors[groupIndex % colors.length]);
    svg.append(shape);
    if (medoid) {
      const ring = document.createElementNS(svgNamespace, "circle");
      ring.setAttribute("cx", "12");
      ring.setAttribute("cy", "12");
      ring.setAttribute("r", "4");
      ring.setAttribute("fill", "none");
      ring.setAttribute("stroke", "#fff");
      ring.setAttribute("stroke-width", "2.2");
      svg.append(ring);
    }
    return svg;
  }

  function mapScale(points) {
    const xs = points.map(p => p.x);
    const ys = points.map(p => p.y);
    const xMin = Math.min(...xs), xMax = Math.max(...xs);
    const yMin = Math.min(...ys), yMax = Math.max(...ys);
    const span = Math.max(xMax - xMin, yMax - yMin) * 1.18 || 1;
    const unit = 10 ** Math.floor(Math.log10(span / 4));
    const step = [1, 2, 2.5, 5, 10].map(x => x * unit).reduce((a, b) =>
      Math.abs(a - span / 4) <= Math.abs(b - span / 4) ? a : b);
    return {x: (xMin + xMax - span) / 2, y: (yMin + yMax - span) / 2, span, step};
  }

  function drawTicks(plot, scale, axis) {
    const min = scale[axis];
    const lo = Math.ceil(min / scale.step);
    const hi = Math.floor((min + scale.span) / scale.step);
    for (let i = lo; i <= hi; i++) {
      const tick = i * scale.step;
      const line = element("span", "cv-grid cv-grid-" + axis + (i === 0 ? " cv-zero" : ""));
      line.setAttribute("aria-hidden", "true");
      line.style[axis === "x" ? "left" : "bottom"] = (100 * (tick - min) / scale.span) + "%";
      line.append(element("span", "cv-tick", String(Number(tick.toPrecision(3)))));
      plot.append(line);
    }
  }

  window.renderClusterVisual = function renderClusterVisual(host, data) {
    const {points, projection} = data;
    const variance = projection.explained_variance_ratio;
    if (!points.length || points.some(p => !Number.isFinite(p.x) || !Number.isFinite(p.y))) {
      throw new Error("후기 문장의 PCA 좌표를 확인하세요.");
    }
    const groups = [...new Set(points.map(p => p.cluster))].sort();
    const body = element("div", "cv-body");
    const heading = element("h3", "cv-title", "후기 문장 분포");
    const note = element("p", "cv-instruction", "점 하나는 서로 다른 후기 한 문장입니다. 점을 선택하면 원문과 같은 문장을 남긴 응답 번호가 나옵니다. 응답 번호는 설문 CSV의 식별자 끝에 붙은 숫자입니다.");
    const legend = element("ul", "cv-legend");
    legend.setAttribute("aria-label", "군집별 문장과 응답 수");
    for (const [index, group] of groups.entries()) {
      const members = points.filter(p => p.cluster === group);
      const n = members.reduce((total, p) => total + p.n_responses, 0);
      const item = element("li", "cv-key");
      item.append(marker(index), element("b", "", group), element("span", "", members.length + "문장 · " + n + "건"));
      legend.append(item);
    }
    const symbolKey = element("li", "cv-symbol-key", "가운데 흰 고리 = 대표 문장");
    legend.append(symbolKey);

    const layout = element("div", "cv-layout");
    const figure = element("figure", "cv-figure");
    const yName = element("div", "cv-axis-name", "세로축 · 주성분 2 (" + percent(variance[1]) + ")");
    const plot = element("div", "cv-map");
    plot.setAttribute("role", "group");
    plot.setAttribute("aria-label", "후기 분포도. 점을 선택하거나 Tab 키로 이동하세요.");
    const scale = mapScale(points);
    drawTicks(plot, scale, "x");
    drawTicks(plot, scale, "y");
    const xName = element("div", "cv-axis-name cv-axis-x", "가로축 · 주성분 1 (" + percent(variance[0]) + ")");
    const caption = element("figcaption", "cv-caption",
      projection.dimensions + "차원 E5 벡터로 군집을 계산했습니다. 두 축이 설명하는 전체 변동은 " +
      percent(variance[0] + variance[1]) + "로, 평면에서 서로 다른 군집의 점이 가까이 보일 수 있습니다.");
    figure.append(yName, plot, xName, caption);

    const detail = element("div", "cv-detail");
    const label = element("label", "cv-label", "확인할 후기");
    const select = element("select", "cv-review-select");
    for (const point of points) {
      const option = element("option", "", responseLabel(point.response_ids[0]) + " · " + point.cluster + (point.is_medoid ? " · 대표" : ""));
      option.value = String(point.index);
      select.append(option);
    }
    label.append(select);
    const live = element("div", "cv-live");
    live.setAttribute("aria-live", "polite");
    live.setAttribute("aria-atomic", "true");
    const meta = element("div", "cv-review-meta");
    const text = element("blockquote", "cv-review-text");
    const count = element("p", "cv-review-count");
    const ids = element("div", "cv-response-ids");
    live.append(meta, text, count, ids);
    detail.append(label, live);

    const pointButtons = new Map();
    function selectPoint(point) {
      const groupIndex = groups.indexOf(point.cluster);
      select.value = String(point.index);
      detail.dataset.selectedId = point.response_ids[0];
      detail.style.setProperty("--cv-accent", colors[groupIndex % colors.length]);
      for (const [index, button] of pointButtons) {
        button.setAttribute("aria-pressed", String(index === point.index));
      }
      meta.replaceChildren(marker(groupIndex, point.is_medoid), element("b", "", point.cluster + (point.is_medoid ? " · 대표 문장" : " · 후기 문장")));
      text.textContent = point.text;
      count.textContent = "같은 문장을 남긴 응답 " + point.n_responses + "건";
      ids.replaceChildren(...point.response_ids.map(id => element("span", "", responseLabel(id))));
    }

    for (const point of points) {
      const button = element("button", "cv-point");
      button.type = "button";
      button.dataset.index = String(point.index);
      button.dataset.cluster = point.cluster;
      button.dataset.medoid = String(point.is_medoid);
      const description = responseLabel(point.response_ids[0]) + " · " + point.cluster + (point.is_medoid ? " 대표 문장" : "") + " · " + point.n_responses + "건 · " + point.text;
      button.title = description;
      button.setAttribute("aria-label", description);
      // Keep the centers of nearby points independently clickable at narrow widths.
      const nearest = Math.min(...points.filter(p => p !== point).map(p =>
        Math.max(Math.abs(p.x - point.x), Math.abs(p.y - point.y))));
      button.style.setProperty("--cv-point-space", (150 * nearest / scale.span) + "%");
      button.style.left = (100 * (point.x - scale.x) / scale.span) + "%";
      button.style.bottom = (100 * (point.y - scale.y) / scale.span) + "%";
      button.append(marker(groups.indexOf(point.cluster), point.is_medoid));
      button.addEventListener("click", () => selectPoint(point));
      pointButtons.set(point.index, button);
      plot.append(button);
    }
    select.addEventListener("change", () => selectPoint(points.find(p => String(p.index) === select.value)));
    selectPoint(points.find(p => p.is_medoid) || points[0]);
    layout.append(figure, detail);
    body.append(heading, note, legend, layout, window.makeClusterTree(data, responseLabel));
    host.replaceChildren(body);
  };
})();

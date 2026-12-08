// Draw the merge distances returned by the Python average-linkage calculation.
(() => {
  const rowHeight = 22;
  const rowStart = 40;
  const colors = ["#21618c", "#a54b10", "#614d8b", "#527237", "#805963"];
  const css = `
.cv-tree {margin:20px 0 0; min-width:0; color:#222}
.cv-tree summary {cursor:pointer; font-weight:650}
.cv-tree .tree-hint, .cv-tree .tree-cut {margin:12px 0; font-size:14px; line-height:1.6; color:#454a48}
.cv-tree .tree-stage {display:flex; flex-wrap:wrap; align-items:center; gap:6px 16px; margin:14px 0 6px; font-size:15px; font-weight:650}
.cv-tree input[type=range] {width:clamp(120px,36%,270px); accent-color:#343c44}
.cv-tree output {display:block; font-size:14px; line-height:1.6; overflow-wrap:anywhere; min-height:2.2em}
.cv-tree .tree-labels {display:grid; align-content:start; margin:0; padding:0; list-style:none; white-space:nowrap; line-height:22px}
.cv-tree .tree-labels li {margin:0; padding:0; display:flex; align-items:center; gap:5px; font:12px/22px system-ui,sans-serif}
.cv-tree .tree-labels strong {font-size:10px}
.cv-tree .tree-canvas {display:grid; grid-template-columns:max-content minmax(0,1fr); align-items:start; gap:2px; margin-top:8px}
.cv-tree .tree-canvas svg {display:block; width:100%; min-width:0}
.cv-tree .tree-canvas text {fill:#515858; font:11px system-ui,sans-serif}
.cv-tree [data-merge-id] line {stroke-width:1.4}
.cv-tree [data-merge-id][data-active] line {stroke-width:3}
.cv-tree [data-merge-id][data-active] circle {stroke:#18252a; stroke-width:1.6}
.cv-tree [data-merge-id] {cursor:pointer}
.cv-tree .tree-axis {margin:0 0 0 6.5em; color:#545858; font-size:12px}
@media (max-width:490px){.cv-tree{padding-inline:9px}.cv-tree .tree-hint{font-size:13px}.cv-tree .tree-labels li{gap:2px;font-size:11px}}
`;

  function html(tag, text, className) {
    const element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    if (className) element.className = className;
    return element;
  }

  function svg(tag, attributes) {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
    return element;
  }

  function line(parent, x1, y1, x2, y2, extra = {}) {
    const element = svg("line", {x1, y1, x2, y2, ...extra});
    parent.append(element);
    return element;
  }

  window.makeClusterTree = function (data, responseLabel) {
    const {points, merges, selected_k: k} = data;
    const details = html("details", undefined, "cv-tree");
    details.append(html("style", css), html("summary", "어떤 문장부터 합쳐졌나요?"));
    if (!merges.length) return details;
    details.append(html("p", "왼쪽의 각 행은 고유 문장 한 개입니다. 두 묶음의 선이 만나는 가로 위치가 평균 코사인 거리입니다. 왼쪽에서 만날수록 두 묶음의 문장이 서로 가깝습니다.", "tree-hint"));

    const nodes = new Map(points.map(p => [p.index, {
      id:p.index, height:0, cluster:p.cluster, leaves:[p], point:p
    }]));
    for (const merge of merges) {
      const left = nodes.get(merge.left);
      const right = nodes.get(merge.right);
      nodes.set(merge.id, {
        ...merge, left, right, leaves:[...left.leaves, ...right.leaves],
        cluster:left.cluster === right.cluster ? left.cluster : null
      });
    }
    const root = nodes.get(merges[merges.length - 1].id);
    const paint = group => colors[(Number(group.slice(1)) - 1) % colors.length] || "#505960";
    const labels = html("ol", undefined, "tree-labels");
    labels.style.paddingTop = (rowStart - rowHeight / 2) + "px";
    root.leaves.forEach((p, order) => {
      nodes.get(p.index).y = rowStart + order * rowHeight;
      const label = html("li");
      const group = html("strong", p.cluster);
      group.style.color = paint(p.cluster);
      label.title = p.text;
      label.append(group, document.createTextNode(responseLabel(p.response_ids[0])));
      labels.append(label);
    });

    const plotHeight = rowStart + rowHeight * (points.length - 1) + 15;
    const plot = svg("svg", {
      height:plotHeight, "data-tree-plot":"", role:"img",
      "aria-label":"고유 문장 " + points.length + "개의 평균연결 군집도. 단계 선택으로 병합 대상을 읽을 수 있습니다."
    });
    const maxHeight = root.height || 1;
    const pos = height => (4 + 90 * height / maxHeight) + "%";
    const fixed = value => value.toFixed(3);
    for (let i = 0; i <= 3; i++) {
      const value = maxHeight * i / 3;
      line(plot, pos(value), 28, pos(value), plotHeight - 4, {stroke:"#d9dddc"});
      const tick = svg("text", {x:pos(value), y:20, "text-anchor":i === 0 ? "start" : i === 3 ? "end" : "middle"});
      tick.textContent = i ? fixed(value) : "0";
      plot.append(tick);
    }
    const groups = [];
    for (const [i, merge] of merges.entries()) {
      const node = nodes.get(merge.id);
      const {left,right,height} = node;
      node.y = (left.y + right.y) / 2;
      const ink = node.cluster ? paint(node.cluster) : "#5b6167";
      const branch = svg("g", {
        "data-merge-id":node.id, "data-height":height, "data-size":merge.size, stroke:ink
      });
      const title = svg("title", {});
      title.textContent = (i + 1) + "단계 · " + merge.size + "문장 · 거리 " + fixed(height);
      branch.append(title);
      line(branch, pos(left.height), left.y, pos(height), left.y);
      line(branch, pos(right.height), right.y, pos(height), right.y);
      line(branch, pos(height), left.y, pos(height), right.y);
      branch.append(svg("circle", {cx:pos(height),cy:node.y,r:2.8,fill:ink}));
      plot.append(branch);
      groups.push(branch);
    }
    const stage = html("label", "병합 단계", "tree-stage");
    const slider = html("input");
    slider.type = "range";
    slider.min = 1;
    slider.max = merges.length;
    slider.value = 1;
    slider.setAttribute("data-tree-step", "");
    stage.append(slider);
    const reading = html("output");
    reading.setAttribute("data-tree-reading", "");
    reading.setAttribute("aria-live", "polite");
    const labelsFor = node => node.leaves.map(p => responseLabel(p.response_ids[0])).join(", ");
    function select(step) {
      slider.value = step;
      const node = nodes.get(merges[step - 1].id);
      groups.forEach((g, i) => g.toggleAttribute("data-active", i === step - 1));
      slider.setAttribute("aria-valuetext", step + "단계, 평균 거리 " + fixed(node.height));
      reading.textContent = step + " / " + merges.length + "단계 · 거리 " + fixed(node.height) +
        " · " + node.size + "문장으로 병합 · [" + labelsFor(node.left) + "] + [" + labelsFor(node.right) + "]";
    }
    slider.addEventListener("input", () => select(Number(slider.value)));
    groups.forEach((g, i) => g.addEventListener("click", () => select(i + 1)));
    select(1);
    const canvas = html("div", undefined, "tree-canvas");
    canvas.append(labels, plot);
    details.append(stage, reading, html("p", "가로축 · 평균 코사인 거리", "tree-axis"), canvas);

    const kept = points.length - k;
    if (kept > 0 && kept < merges.length) {
      const lower = merges[kept - 1].height;
      const upper = merges[kept].height;
      const note = html("p", undefined, "tree-cut");
      if (upper > lower) {
        const cut = (lower + upper) / 2;
        line(plot, pos(cut), 28, pos(cut), plotHeight - 4, {
          "data-tree-cut":cut, stroke:"#404b50", "stroke-dasharray":"4 4", "pointer-events":"none"
        });
        note.textContent = "점선(거리 " + fixed(cut) + ")에서 자르면 " + kept + "회의 병합을 마친 " + k + "개 군집이 남습니다.";
      } else {
        note.textContent = "같은 거리에서 연속된 병합 중 " + kept + "단계에서 멈추면 " + k + "개 군집이 남습니다.";
      }
      details.append(note);
    }
    return details;
  };
})();

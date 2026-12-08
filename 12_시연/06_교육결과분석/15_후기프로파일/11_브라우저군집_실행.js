// Execute the displayed clustering snippet against the two downloadable inputs.
(() => {
  const button = document.getElementById("run-python-cluster");
  const status = document.getElementById("cluster-run-status");
  const output = document.getElementById("cluster-run-output");
  const log = document.getElementById("cluster-run-log");
  const csvDownload = document.getElementById("cluster-run-download");
  const svgDownload = document.getElementById("cluster-svg-download");
  const visual = document.getElementById("cluster-visual");
  const visualStatus = document.getElementById("cluster-visual-status");
  const runtimeBase = new URL(button.dataset.runtimeUrl || "12_Pyodide/", document.baseURI).href;
  let runtime;

  function displayVisual(data, mode) {
    window.renderClusterVisual(visual, data);
    visual.dataset.source = mode;
    visual.hidden = false;
    visualStatus.textContent = mode === "live" ? "방금 실행한 결과" : "사전 계산 결과";
    visualStatus.hidden = false;
  }

  function clearVisual() {
    visual.replaceChildren();
    visual.hidden = true;
    delete visual.dataset.source;
    visualStatus.hidden = true;
    visualStatus.textContent = "";
    for (const link of [csvDownload, svgDownload]) {
      if (link.hasAttribute("href")) URL.revokeObjectURL(link.href);
      link.removeAttribute("href");
      link.hidden = true;
    }
  }

  function makeDownload(link, bytes, type) {
    link.href = URL.createObjectURL(new Blob([bytes], { type }));
    link.hidden = false;
  }

  displayVisual(JSON.parse(document.getElementById("cluster-preview-data").textContent), "preview");

  async function initializePython() {
    if (typeof window.loadPyodide !== "function") {
      await new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = runtimeBase + "pyodide.js";
        script.onload = resolve;
        script.onerror = () => {
          script.remove();
          reject(new Error("Python 실행 환경을 내려받을 수 없습니다."));
        };
        document.head.append(script);
      });
    }
    return window.loadPyodide({ indexURL: runtimeBase });
  }

  async function readInput(selector) {
    const url = document.querySelector(selector).href;
    const filename = decodeURIComponent(new URL(url).pathname.split("/").pop());
    const response = await fetch(url, { mode: "same-origin" });
    if (!response.ok) throw new Error(filename + " 읽기 실패 (HTTP " + response.status + ")");
    return { filename, bytes: new Uint8Array(await response.arrayBuffer()) };
  }

  button.addEventListener("click", async () => {
    if (location.protocol === "file:") {
      status.textContent = "로컬 HTML에서는 아래의 Python 코드와 입력 파일 두 개를 같은 폴더에 저장해 실행하세요. 공개 강의 페이지에서는 바로 실행할 수 있습니다.";
      return;
    }
    button.disabled = true;
    clearVisual();
    log.hidden = true;
    log.open = false;
    output.textContent = "";
    try {
      if (!runtime) {
        status.textContent = "브라우저용 Python 환경을 내려받는 중…";
        runtime = await initializePython();
      }
      status.textContent = "반응설문과 문장 임베딩을 읽는 중…";
      const inputs = await Promise.all([readInput("[data-survey-input]"), readInput("[data-embedding-input]")]);
      for (const { filename, bytes } of inputs) runtime.FS.writeFile(filename, bytes);
      status.textContent = "Python으로 군집을 계산하는 중…";
      const lines = [];
      runtime.setStdout({ batched: line => lines.push(line) });
      runtime.setStderr({ batched: line => lines.push(line) });
      const resultDirectory = "후기군집실습/";
      const results = {csv: resultDirectory + "문장별_군집.csv", svg: resultDirectory + "군집도.svg",
                       data: resultDirectory + "군집시각화.json"};
      for (const path of Object.values(results)) {
        if (runtime.FS.analyzePath(path).exists) runtime.FS.unlink(path);
      }
      const scope = runtime.runPython("dict(__name__='__main__')");
      try {
        await runtime.runPythonAsync(document.getElementById("cluster-python").textContent, { globals: scope });
      } finally {
        scope.destroy();
        output.textContent = lines.join("\n");
      }
      const csv = runtime.FS.readFile(results.csv);
      const svg = runtime.FS.readFile(results.svg);
      const data = JSON.parse(runtime.FS.readFile(results.data, { encoding: "utf8" }));
      displayVisual(data, "live");
      makeDownload(csvDownload, csv, "text/csv;charset=utf-8");
      makeDownload(svgDownload, svg, "image/svg+xml;charset=utf-8");
      log.hidden = false;
      status.textContent = "계산 완료. 점을 선택해 원문과 군집을 확인하세요.";
    } catch (error) {
      output.textContent += (output.textContent ? "\n" : "") + String(error);
      clearVisual();
      log.hidden = false;
      log.open = true;
      status.textContent = "실행을 마치지 못했습니다. 다시 누르거나 아래의 코드와 입력 파일로 로컬 Python에서 실행하세요.";
    } finally {
      button.disabled = false;
    }
  });
})();

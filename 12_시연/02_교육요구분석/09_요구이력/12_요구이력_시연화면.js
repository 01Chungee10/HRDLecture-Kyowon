(() => {
  'use strict';

  const demo = window.REQUIREMENT_DEMO;
  const element = (id) => document.getElementById(id);
  if (!demo) {
    element('status').textContent = '시연 자료 파일을 같은 폴더에 두고 다시 여세요.';
    return;
  }

  const statusLabels = { observed: '확인', proposed: '제안', unverified: '확인 필요' };
  const priorityLabels = { high: '높음', medium: '보통', low: '낮음', unknown: '미정' };
  const methodLabels = { direct: '원문 확인', ocr: '문자 인식', manual: '화면을 직접 읽음', derived: '원값으로 계산' };

  function make(tag, content, className) {
    const node = document.createElement(tag);
    if (content) node.textContent = content;
    if (className) node.className = className;
    return node;
  }

  const evidence = demo.first.requirements.flatMap((entry) => entry.evidence);
  const fileButtons = demo.sources.map((source) => {
    const button = make('button', '', 'choice');
    button.type = 'button';
    button.append(make('strong', source.name), make('small', source.type));
    button.addEventListener('click', () => openFile(source));
    return button;
  });

  function openFile(source) {
    const fileName = source.path.split('/').pop();
    const showImage = fileName.endsWith('.png');
    element('file-title').textContent = source.name;
    element('file-type').textContent = source.type;
    element('file-download').href = source.path;
    element('file-open').href = source.path;
    element('file-open').hidden = !showImage && !fileName.endsWith('.pdf');
    const image = element('file-image');
    image.hidden = !showImage;
    if (showImage) image.src = source.path;
    fileButtons.forEach((button, index) => {
      button.setAttribute('aria-pressed', String(demo.sources[index] === source));
    });
    const records = evidence.filter((item) => item.file === fileName).map((item) => {
      const card = make('div', '', 'evidence');
      card.append(make('p', `${item.locator} · ${methodLabels[item.method]}`, 'meta'), make('p', item.quote));
      return card;
    });
    element('file-evidence').replaceChildren(...records);
  }

  element('file-list').append(...fileButtons);
  openFile(demo.sources[0]);
  element('prompt-code').value = demo.prompt;
  element('json-code').value = JSON.stringify(demo.first, null, 2);

  for (const entry of demo.first.requirements) {
    const row = make('tr');
    const title = make('td');
    title.append(make('strong', entry.title), make('div', `${entry.id} · 근거 ${entry.evidence.length}건`, 'meta'));
    row.append(title, make('td', `${statusLabels[entry.status]} · ${priorityLabels[entry.priority]}`), make('td', entry.uncertainty));
    element('requirements-table').append(row);
  }

  const result = demo.result;
  element('run-summary').textContent = `명령을 실행해 첫 검토에서 ${result.first_import.added}건을 저장하고, 후속 검토에서 ${result.followup_import.added}건의 변경을 추가했습니다. 최신 목록에는 ${result.current.length}건이 남았습니다.`;
  result.history.forEach((entry, index) => {
    const card = make('article', '', 'revision');
    card.append(
      make('p', `${index === 0 ? '첫 검토' : '후속 검토'} · ${statusLabels[entry.status]}`, 'meta'),
      make('p', entry.statement),
      make('p', entry.uncertainty, 'meta'),
    );
    element('revision-history').append(card);
  });

  document.querySelectorAll('[data-copy]').forEach((button) => {
    button.addEventListener('click', async () => {
      const source = element(button.dataset.copy);
      try {
        await navigator.clipboard.writeText(source.value);
        element('status').textContent = '복사했습니다.';
      } catch {
        if (button.dataset.reveal) element(button.dataset.reveal).open = true;
        source.focus();
        source.select();
        element('status').textContent = '선택한 텍스트를 Ctrl+C 또는 Command+C로 복사하세요.';
      }
    });
  });
})();

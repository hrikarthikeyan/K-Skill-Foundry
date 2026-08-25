const state = { data: null, view: 'today', selectedTaskId: null, notifyStates: {}, progressRisks: [], syncing: false };
const $ = (id) => document.getElementById(id);
const api = async (path, options = {}) => {
  const response = await fetch(path, { headers: { 'Content-Type': 'application/json', ...(options.headers || {}) }, ...options });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed: ${response.status}`);
  return data;
};

window.addEventListener('DOMContentLoaded', () => {
  bind();
  refresh();
  setInterval(() => state.data?.settings?.outlook_mode === 'graph' ? syncCalendar(false) : refresh(false), 60000);
});

function bind() {
  $('todayTab').addEventListener('click', () => switchView('today'));
  $('inboxTab').addEventListener('click', () => switchView('inbox'));
  $('boardTab').addEventListener('click', () => switchView('board'));
  $('newTaskBtn').addEventListener('click', () => openTaskDialog());
  $('syncBtn').addEventListener('click', () => syncCalendar(true));
  $('notificationsBtn').addEventListener('click', enableAlerts);
  $('ingestSignalsBtn').addEventListener('click', ingestSignals);
  $('importFlaggedBtn').addEventListener('click', importFlaggedMail);
  $('cancelTaskBtn').addEventListener('click', () => $('taskDialog').close());
  $('cancelTaskBtn2').addEventListener('click', () => $('taskDialog').close());
  $('cancelScheduleBtn').addEventListener('click', () => $('scheduleDialog').close());
  $('cancelScheduleBtn2').addEventListener('click', () => $('scheduleDialog').close());
  $('cancelOutcomeBtn').addEventListener('click', () => $('outcomeDialog').close());
  $('closeInspector').addEventListener('click', closeInspector);
  $('taskFilter').addEventListener('change', renderTasks);
  $('reflowBtn').addEventListener('click', suggestReflow);
  $('eodBtn').addEventListener('click', endDay);
  $('taskForm').addEventListener('submit', createTask);
  $('scheduleForm').addEventListener('submit', createBlock);
  document.querySelectorAll('[data-outcome]').forEach(btn => btn.addEventListener('click', completeBlock));
}

async function refresh(full = true) {
  try {
    state.data = await api('/api/state');
    await checkOwnerProgress();
    render(full);
  } catch (error) { showError(error); }
}

function render(full = true) {
  if (!state.data) return;
  const data = state.data;
  const tasks = data.tasks || [];
  const active = tasks.filter(t => !['done','cancelled'].includes(t.status));
  const done = tasks.filter(t => t.status === 'done');
  $('focusCount').textContent = `${active.length} task${active.length === 1 ? '' : 's'}`;
  $('remainingTime').textContent = fmtMinutes(active.reduce((sum,t) => sum + Number(t.remaining_minutes || 0), 0));
  $('doneCount').textContent = `${done.length} / ${tasks.length}`;
  const todayBlocks = blocksForToday().filter(b => b.status === 'planned');
  $('blockedTime').textContent = fmtMinutes(todayBlocks.reduce((sum,b) => sum + minutesBetween(b.start,b.end),0));
  $('todayLabel').textContent = new Intl.DateTimeFormat(undefined,{weekday:'long',year:'numeric',month:'long',day:'numeric'}).format(new Date());
  $('syncBadge').textContent = data.settings.outlook_mode === 'graph' ? 'Outlook Graph mode' : 'Local calendar mode';
  $('syncBtn').textContent = data.settings.outlook_mode === 'graph' ? 'Sync Outlook' : 'Refresh';
  $('notificationsBtn').hidden = !('Notification' in window) || Notification.permission === 'granted';
  $('candidateCount').textContent = String(data.derived.pending_candidate_count || 0);
  $('importFlaggedBtn').disabled = data.settings.outlook_mode !== 'graph';
  $('importFlaggedBtn').title = data.settings.outlook_mode === 'graph' ? 'Import owner-flagged messages for review' : 'Requires an existing approved Outlook Graph connection';
  renderAlerts();
  if (full || state.view === 'today') { renderTimeline(); renderTasks(); }
  if (full || state.view === 'inbox') renderInbox();
  if (full || state.view === 'board') renderBoard();
  if (state.selectedTaskId) openInspector(state.selectedTaskId, false);
}

function switchView(view) {
  state.view = view;
  $('todayView').classList.toggle('active-view', view === 'today');
  $('inboxView').classList.toggle('active-view', view === 'inbox');
  $('boardView').classList.toggle('active-view', view === 'board');
  $('todayTab').classList.toggle('active', view === 'today');
  $('inboxTab').classList.toggle('active', view === 'inbox');
  $('boardTab').classList.toggle('active', view === 'board');
  $('todayTab').setAttribute('aria-selected', String(view === 'today'));
  $('inboxTab').setAttribute('aria-selected', String(view === 'inbox'));
  $('boardTab').setAttribute('aria-selected', String(view === 'board'));
  if (view === 'board') renderBoard();
  else if (view === 'inbox') renderInbox();
  else { renderTimeline(); renderTasks(); }
}

function renderTimeline() {
  const timeline = $('timeline'); timeline.innerHTML = '';
  const startHour = 8, endHour = 18, pxPerMinute = 780 / ((endHour-startHour)*60);
  for (let hour = startHour; hour <= endHour; hour++) {
    const label = document.createElement('div'); label.className='timeline-hour'; label.style.top = `${(hour-startHour)*60*pxPerMinute}px`; label.textContent=`${String(hour).padStart(2,'0')}:00`; timeline.appendChild(label);
  }
  const conflicts = new Set((state.data.derived.conflicts || []).map(c => c.block_id));
  const events = [
    ...blocksForToday().filter(b => b.status === 'planned').map(b => ({...b, kind:'task'})),
    ...(state.data.external_events || []).filter(isTodayEvent).map(e => ({...e, kind:'meeting'})),
  ].sort((a,b) => new Date(a.start)-new Date(b.start));
  for (const ev of events) {
    const start = new Date(ev.start), end = new Date(ev.end);
    const startMinutes = (start.getHours()-startHour)*60 + start.getMinutes();
    const duration = Math.max(20, minutesBetween(ev.start,ev.end));
    const top = Math.max(0,startMinutes*pxPerMinute), height = Math.max(28,duration*pxPerMinute-4);
    const node = document.createElement('div');
    node.className = `event ${ev.kind==='task'?'task-event':'meeting-event'} ${conflicts.has(ev.id)?'conflict':''}`;
    node.style.top=`${top}px`; node.style.height=`${height}px`;
    const task = ev.kind==='task' ? taskById(ev.task_id) : null;
    node.innerHTML = `<span class="event-time">${fmtTime(ev.start)}–${fmtTime(ev.end)}</span><strong class="event-title">${escapeHtml(task ? displayTitle(task) : ev.subject)}</strong>`;
    node.title = task ? `${displayTitle(task)}\n${task.finish_line || ''}` : ev.subject;
    if (task) node.addEventListener('click', () => openInspector(task.id));
    timeline.appendChild(node);
  }
  const now = new Date();
  if (now.getHours() >= startHour && now.getHours() <= endHour) {
    const marker = document.createElement('div'); marker.className='timeline-now'; marker.style.top=`${((now.getHours()-startHour)*60+now.getMinutes())*pxPerMinute}px`; timeline.appendChild(marker);
  }
}

function renderTasks() {
  const list = $('taskList'); list.innerHTML='';
  const filter = $('taskFilter').value;
  let tasks = [...state.data.tasks];
  if (filter === 'active') tasks = tasks.filter(t => !['done','cancelled'].includes(t.status));
  else if (filter !== 'all') tasks = tasks.filter(t => t.status === filter);
  tasks.sort(taskSort);
  if (!tasks.length) { list.innerHTML='<div class="empty">No tasks in this view.</div>'; return; }
  for (const task of tasks) {
    const card = document.createElement('article'); card.className='task-card'; card.dataset.id=task.id;
    const scheduled = Number(state.data.derived.scheduled_minutes?.[task.id] || 0);
    card.innerHTML = `<div class="task-title-row"><div><div class="task-title">${escapeHtml(displayTitle(task))}</div><div class="muted">${escapeHtml(task.project || 'Personal')}</div></div><span class="badge ${task.priority}">${task.priority}</span></div>
      <div class="task-meta"><span>${fmtMinutes(task.remaining_minutes)} remaining</span><span>${scheduled ? fmtMinutes(scheduled)+' scheduled' : 'unscheduled'}</span>${task.due_date?`<span>Due ${escapeHtml(task.due_date)}</span>`:''}<span>${escapeHtml(task.status)}</span></div>
      <div class="task-actions">${task.status!=='done'?`<button class="button schedule-action">Schedule</button>`:''}<button class="button inspect-action">Inspect</button></div>`;
    card.querySelector('.inspect-action').addEventListener('click', e => { e.stopPropagation(); openInspector(task.id); });
    const schedule = card.querySelector('.schedule-action'); if (schedule) schedule.addEventListener('click', e => { e.stopPropagation(); openSchedule(task); });
    card.addEventListener('click', () => openInspector(task.id));
    list.appendChild(card);
  }
}

function renderInbox() {
  const list = $('candidateList'); list.innerHTML='';
  const candidates = [...(state.data.candidates || [])].filter(candidate => candidate.review_status === 'pending').sort((a,b)=>String(b.captured_at||'').localeCompare(String(a.captured_at||'')));
  if (!candidates.length) { list.innerHTML='<div class="empty">No pending work signals. Nothing becomes a task until you accept it.</div>'; return; }
  for (const candidate of candidates) {
    const card=document.createElement('article'); card.className='task-card candidate-card';
    card.innerHTML=`<div class="task-title-row"><div><div class="task-title">${escapeHtml(displayTitle(candidate))}</div><div class="muted">${escapeHtml(candidate.project || 'Personal')} · ${escapeHtml(candidate.source_type || 'manual')}</div></div><span class="badge normal">${escapeHtml(candidate.candidate_type)}</span></div>
      <p class="candidate-summary">${escapeHtml(candidate.summary || candidate.source_ref || 'Review before committing.')}</p>
      <div class="task-meta">${candidate.captured_at?`<span>${escapeHtml(candidate.captured_at)}</span>`:''}${candidate.source_ref?'<span>source linked</span>':''}</div>
      <div class="task-actions"><label class="inline-field">Type <select data-kind>${['task','topic','waiting','decision','fyi'].map(kind=>`<option value="${kind}" ${kind===candidate.candidate_type?'selected':''}>${kind}</option>`).join('')}</select></label><button class="button primary" data-accept>Accept</button><button class="button" data-edit-accept>Edit + accept</button><button class="button danger" data-ignore>Ignore</button></div>`;
    const kind=card.querySelector('[data-kind]');
    kind.addEventListener('change',async()=>{try{await api(`/api/candidates/${encodeURIComponent(candidate.id)}/reclassify`,{method:'POST',body:JSON.stringify({candidate_type:kind.value})});await refresh();}catch(e){showError(e);}});
    card.querySelector('[data-accept]').addEventListener('click',()=>acceptCandidate(candidate.id,{}));
    card.querySelector('[data-edit-accept]').addEventListener('click',()=>openTaskDialog(null,candidate));
    card.querySelector('[data-ignore]').addEventListener('click',()=>ignoreCandidate(candidate.id));
    list.appendChild(card);
  }
}

async function acceptCandidate(id,overrides){try{const result=await api(`/api/candidates/${encodeURIComponent(id)}/accept`,{method:'POST',body:JSON.stringify(overrides||{})});await refresh();showInfo(result.task?'Candidate accepted as a task.':'Candidate reviewed; no task was created.');}catch(e){showError(e);}}
async function ignoreCandidate(id){try{await api(`/api/candidates/${encodeURIComponent(id)}/ignore`,{method:'POST',body:'{}'});await refresh();}catch(e){showError(e);}}
async function ingestSignals(){try{const result=await api('/api/signals/ingest',{method:'POST',body:'{}'});await refresh();showInfo(`Signals: ${result.created.length} new, ${result.duplicates.length} duplicates, ${result.rejected.length} rejected.`);}catch(e){showError(e);}}
async function importFlaggedMail(){try{const result=await api('/api/outlook/import-flagged',{method:'POST',body:JSON.stringify({limit:20})});await refresh();showInfo(`Flagged Outlook mail: ${result.created} new, ${result.duplicates} duplicates.`);}catch(e){showError(e);}}

function renderBoard() {
  const board = $('board'); board.innerHTML='';
  const columns = [
    ['inbox','Inbox'], ['todo','To Do'], ['scheduled','Scheduled'], ['waiting','Waiting'], ['done','Done']
  ];
  for (const [status,label] of columns) {
    const col = document.createElement('section'); col.className='board-column'; col.dataset.status=status;
    const tasks = state.data.tasks.filter(t => boardStatus(t) === status).sort(taskSort);
    col.innerHTML=`<div class="board-heading"><h3>${label}</h3><span class="board-count">${tasks.length}</span></div>`;
    col.addEventListener('dragover', e => { e.preventDefault(); col.classList.add('dragover'); });
    col.addEventListener('dragleave', () => col.classList.remove('dragover'));
    col.addEventListener('drop', e => boardDrop(e,col));
    for (const task of tasks) {
      const card=document.createElement('div'); card.className='board-card'; card.draggable=true; card.dataset.id=task.id;
      card.innerHTML=`<div class="task-title">${escapeHtml(displayTitle(task))}</div><div class="task-meta"><span>${escapeHtml(task.project||'Personal')}</span><span>${fmtMinutes(task.remaining_minutes)}</span></div>`;
      card.addEventListener('dragstart', e => e.dataTransfer.setData('text/plain',task.id));
      card.addEventListener('click',()=>openInspector(task.id));
      col.appendChild(card);
    }
    board.appendChild(col);
  }
}

async function boardDrop(event,col) {
  event.preventDefault(); col.classList.remove('dragover');
  const taskId=event.dataTransfer.getData('text/plain'), target=col.dataset.status;
  if (!taskId || target==='scheduled') { if(target==='scheduled') openSchedule(taskById(taskId)); return; }
  const status = target==='done'?'done':target;
  try { await api(`/api/tasks/${encodeURIComponent(taskId)}`,{method:'PATCH',body:JSON.stringify({status, ...(status==='done'?{remaining_minutes:0}:{})})}); await refresh(); } catch(e){showError(e);}
}

function renderAlerts() {
  const area=$('alertArea'); area.innerHTML='';
  const capacity=state.data.derived.today_capacity||{};
  if(Number(capacity.over_capacity_minutes||0)>0){
    const cap=document.createElement('div'); cap.className='alert warning';
    cap.innerHTML=`<div class="alert-copy"><strong>Plan health: over capacity by ${fmtMinutes(capacity.over_capacity_minutes)}</strong><span>Requested ${fmtMinutes(capacity.active_remaining_minutes)} · planned ${fmtMinutes(capacity.planned_task_minutes)} · unscheduled ${fmtMinutes(capacity.unscheduled_minutes)} · confirmed meetings ${fmtMinutes(capacity.confirmed_meeting_minutes)}</span></div><button class="button" data-plan>Suggest replan</button>`;
    cap.querySelector('[data-plan]').addEventListener('click',suggestReflow); area.appendChild(cap);
  }
  const conflicts=state.data.derived.conflicts||[];
  for (const conflict of conflicts.slice(0, 3)) {
    const task=taskById(conflict.task_id); if(!task) continue;
    const alert=document.createElement('div'); alert.className='alert danger';
    alert.innerHTML=`<div class="alert-copy"><strong>Calendar conflict</strong><span>${escapeHtml(conflict.event_subject)} displaces ${conflict.overlap_minutes}m of “${escapeHtml(displayTitle(task))}”.</span></div><div><button class="button" data-review>Review</button> <button class="button primary" data-release>Release + replan</button></div>`;
    alert.querySelector('[data-review]').addEventListener('click',()=>openInspector(task.id));
    alert.querySelector('[data-release]').addEventListener('click',()=>releaseAndReplan(conflict.block_id));
    area.appendChild(alert);
  }
  for (const risk of state.progressRisks.slice(0, 2)) {
    const task=taskById(risk.task_id); if(!task) continue;
    const alert=document.createElement('div'); alert.className=`alert ${risk.state==='at_risk'?'danger':'warning'}`;
    alert.innerHTML=`<div class="alert-copy"><strong>${escapeHtml(displayTitle(task))} needs attention</strong><span>${escapeHtml(risk.message)}</span></div><button class="button" data-progress-review>Review</button>`;
    alert.querySelector('[data-progress-review]').addEventListener('click',()=>openInspector(task.id)); area.appendChild(alert);
  }
  const active=state.data.tasks.filter(t=>!['done','cancelled','waiting'].includes(t.status));
  const unscheduled=active.filter(t=>Number(state.data.derived.scheduled_minutes?.[t.id]||0)<Number(t.remaining_minutes||0));
  if(!conflicts.length && unscheduled.length){
    const alert=document.createElement('div'); alert.className='alert info'; alert.innerHTML=`<div class="alert-copy"><strong>${unscheduled.length} task${unscheduled.length===1?'':'s'} need scheduling</strong><span>Use Suggest replan to place remaining work into visible free time.</span></div><button class="button" data-plan>Suggest replan</button>`;
    alert.querySelector('[data-plan]').addEventListener('click',suggestReflow); area.appendChild(alert);
  }
}

async function openInspector(taskId, animate=true) {
  const task=taskById(taskId); if(!task)return;
  state.selectedTaskId=taskId; $('inspectorTitle').textContent=displayTitle(task);
  const blocks=state.data.blocks.filter(b=>b.task_id===taskId && b.status==='planned').sort((a,b)=>new Date(a.start)-new Date(b.start));
  const scheduled=blocks.reduce((sum,b)=>sum+minutesBetween(b.start,b.end),0);
  let progressHtml='';
  if(state.data.derived.progress_watcher_available && blocks.length){
    const current=blocks.find(b=>new Date(b.start)<=new Date() && new Date(b.end)>=new Date()) || blocks[0];
    try {
      const notification=await api(`/api/progress-notification/${encodeURIComponent(current.id)}`,{method:'POST',body:'{}'});
      const p=notification.progress;
      progressHtml=`<section class="inspector-section"><h3>Owner Progress Watcher</h3><div class="progress-state ${p.state}"><span class="progress-dot"></span>${escapeHtml(p.state.replaceAll('_',' ').toUpperCase())}</div><p>${escapeHtml(p.message)}</p><div class="progress-meter"><span style="width:${Math.min(100,Math.max(0,(p.time_used_minutes||0)/(p.time_budget_minutes||1)*100))}%"></span></div><p class="muted">${escapeHtml(p.detail||'')}</p></section>`;
      if(notification.notify)maybeNotify(task,p);
    } catch(e) { progressHtml=`<section class="inspector-section"><h3>Owner Progress Watcher</h3><p class="muted">${escapeHtml(e.message)}</p></section>`; }
  }
  $('inspectorBody').innerHTML=`<section class="inspector-section"><h3>Execution</h3><dl class="kv"><dt>Project</dt><dd>${escapeHtml(task.project||'Unassigned')}</dd><dt>Status</dt><dd>${escapeHtml(task.status)}</dd><dt>Priority</dt><dd>${escapeHtml(task.priority)}</dd><dt>Remaining</dt><dd>${fmtMinutes(task.remaining_minutes)}</dd><dt>Scheduled</dt><dd>${fmtMinutes(scheduled)}</dd><dt>Due</dt><dd>${escapeHtml(task.due_date||'No date')}</dd></dl><div class="task-actions"><button class="button" data-edit-task>Edit task</button></div></section>
    <section class="inspector-section"><h3>Finish line</h3><p>${escapeHtml(task.finish_line||'Not defined')}</p><p class="muted">Evidence: ${escapeHtml(task.evidence?.kind||'none')} ${escapeHtml(task.evidence?.value||'')}</p></section>${progressHtml}
    <section class="inspector-section"><h3>Blocks</h3>${blocks.length?blocks.map(b=>`<div class="task-card"><strong>${fmtTime(b.start)}-${fmtTime(b.end)}</strong><div class="task-meta"><span>${fmtMinutes(minutesBetween(b.start,b.end))}</span><span>${b.outlook_event_id?'Outlook linked':'Local'}</span></div><div class="task-actions"><button class="button" data-move-block="${escapeHtml(b.id)}">Move</button><button class="button" data-outcome-block="${escapeHtml(b.id)}">Complete / partial</button><button class="button danger" data-release-block="${escapeHtml(b.id)}">Release</button></div></div>`).join(''):'<div class="empty">No planned blocks.</div>'}<div class="task-actions"><button class="button primary" data-schedule-task>Schedule task</button></div></section>`;
  $('inspectorBody').querySelector('[data-edit-task]').addEventListener('click',()=>openTaskDialog(task));
  $('inspectorBody').querySelectorAll('[data-move-block]').forEach(btn=>btn.addEventListener('click',()=>openSchedule(task,state.data.blocks.find(b=>b.id===btn.dataset.moveBlock))));
  $('inspectorBody').querySelectorAll('[data-outcome-block]').forEach(btn=>btn.addEventListener('click',()=>openOutcome(btn.dataset.outcomeBlock)));
  $('inspectorBody').querySelectorAll('[data-release-block]').forEach(btn=>btn.addEventListener('click',()=>releaseBlock(btn.dataset.releaseBlock)));
  $('inspectorBody').querySelector('[data-schedule-task]').addEventListener('click',()=>openSchedule(task));
  $('inspector').classList.add('open'); $('inspector').setAttribute('aria-hidden','false');
}
function closeInspector(){state.selectedTaskId=null;$('inspector').classList.remove('open');$('inspector').setAttribute('aria-hidden','true');}

function openTaskDialog(task=null,candidate=null){
  const form=$('taskForm'); form.reset();
  form.elements.task_id.value=task?.id||''; form.elements.candidate_id.value=candidate?.id||'';
  const editing=Boolean(task), accepting=Boolean(candidate), source=task||candidate, projectLinked=Boolean(source?.project_id);
  $('taskDialogEyebrow').textContent=accepting?'Review candidate':editing?'Edit task':'New task';
  $('taskDialogTitle').textContent=accepting?'Confirm execution fields before creating work':editing?'Update local execution state':'Add personal work to the local master';
  $('saveTaskBtn').textContent=accepting?'Accept candidate':editing?'Save changes':'Create task';
  form.elements.title.disabled=projectLinked; form.elements.project.disabled=true;
  form.elements.finish_line.disabled=projectLinked; form.elements.evidence_kind.disabled=projectLinked; form.elements.evidence_value.disabled=projectLinked;
  if(source){
    form.elements.title.value=projectLinked?displayTitle(source):(source.title??''); form.elements.project.value=source.project??'';
    form.elements.priority.value=task?.priority||candidate?.suggested_priority||'normal';
    form.elements.estimate_minutes.value=task?.estimate_minutes||candidate?.suggested_effort_minutes||50;
    form.elements.due_date.value=task?.due_date||candidate?.suggested_due_date||'';
    form.elements.finish_line.value=task?.finish_line||''; form.elements.evidence_kind.value=task?.evidence?.kind||'none'; form.elements.evidence_value.value=task?.evidence?.value||'';
  }
  $('taskDialog').showModal();
}
function openSchedule(task,block=null){ if(!task)return; const form=$('scheduleForm'); form.task_id.value=task.id; form.block_id.value=block?.id||''; const title=displayTitle(task); $('scheduleTitle').textContent=block?`Move ${title}`:title; $('saveScheduleBtn').textContent=block?'Move block':'Create Outlook block'; const start=block?new Date(block.start):new Date(); if(!block)start.setMinutes(Math.ceil(start.getMinutes()/5)*5,0,0); form.start_date.value=localDate(start);form.start_time.value=`${String(start.getHours()).padStart(2,'0')}:${String(start.getMinutes()).padStart(2,'0')}`; form.minutes.value=block?minutesBetween(block.start,block.end):Math.min(90,Math.max(10,Number(task.remaining_minutes||task.estimate_minutes||50))); $('scheduleDialog').showModal(); }
function openOutcome(blockId){$('outcomeForm').block_id.value=blockId;$('outcomeDialog').showModal();}

async function createTask(event){event.preventDefault();const form=new FormData(event.target),taskId=String(form.get('task_id')||''),candidateId=String(form.get('candidate_id')||'');const existing=taskId?taskById(taskId):null,candidate=candidateId?candidateById(candidateId):null,projectLinked=Boolean(existing?.project_id||candidate?.project_id);const estimate=Number(form.get('estimate_minutes'));const payload={priority:form.get('priority'),estimate_minutes:estimate,remaining_minutes:existing?Math.min(Number(existing.remaining_minutes),estimate):estimate,due_date:form.get('due_date')};if(!projectLinked)Object.assign(payload,{title:form.get('title'),finish_line:form.get('finish_line'),evidence:{kind:form.get('evidence_kind'),value:form.get('evidence_value')}});try{if(candidateId)await api(`/api/candidates/${encodeURIComponent(candidateId)}/accept`,{method:'POST',body:JSON.stringify(payload)});else await api(taskId?`/api/tasks/${encodeURIComponent(taskId)}`:'/api/tasks',{method:taskId?'PATCH':'POST',body:JSON.stringify(payload)});event.target.reset();$('taskDialog').close();await refresh();}catch(e){showError(e);}}
async function createBlock(event){event.preventDefault();const form=new FormData(event.target), task=taskById(form.get('task_id')), blockId=String(form.get('block_id')||''); const day=new Date(`${form.get('start_date')}T${form.get('start_time')}:00`);const end=new Date(day.getTime()+Number(form.get('minutes'))*60000);try{await api(blockId?`/api/blocks/${encodeURIComponent(blockId)}`:'/api/blocks',{method:blockId?'PATCH':'POST',body:JSON.stringify({task_id:task.id,start:day.toISOString(),end:end.toISOString()})});$('scheduleDialog').close();await refresh();openInspector(task.id);}catch(e){showError(e);}}
async function completeBlock(event){const outcome=event.currentTarget.dataset.outcome,blockId=$('outcomeForm').block_id.value,raw=$('outcomeForm').elements.actual_minutes.value;const payload={outcome,...(raw!==''?{actual_minutes:Number(raw)}:{})};try{await api(`/api/blocks/${encodeURIComponent(blockId)}/complete`,{method:'POST',body:JSON.stringify(payload)});$('outcomeDialog').close();await refresh();if(state.selectedTaskId)openInspector(state.selectedTaskId);}catch(e){showError(e);}}
async function releaseBlock(blockId){try{await api(`/api/blocks/${encodeURIComponent(blockId)}/release`,{method:'POST',body:JSON.stringify({reflow:false})});await refresh();if(state.selectedTaskId)openInspector(state.selectedTaskId);}catch(e){showError(e);}}
async function releaseAndReplan(blockId){try{const result=await api(`/api/blocks/${encodeURIComponent(blockId)}/release`,{method:'POST',body:JSON.stringify({reflow:true})});await refresh();showReflowResult(result.reflow);}catch(e){showError(e);}}

async function suggestReflow(){try{const result=await api('/api/reflow',{method:'POST',body:'{}'});showReflowResult(result);}catch(e){showError(e);}}
async function endDay(){try{const result=await api('/api/eod',{method:'POST',body:'{}'});showInfo(`End-of-day proposal: ${result.unfinished_tasks.length} unfinished tasks, ${fmtMinutes(result.remaining_minutes)} carried into the next planning window.`);showReflowResult(result.next_plan);}catch(e){showError(e);}}
function showReflowResult(result){const area=$('alertArea');const card=document.createElement('div');card.className=`alert ${result.fit?'info':'warning'}`;const first=(result.proposals||[]).slice(0,4).map(p=>`${fmtTime(p.start)} ${escapeHtml(p.task_title)} (${p.minutes}m)`).join(' · ');card.innerHTML=`<div class="alert-copy"><strong>${result.fit?'Replan suggestion':'Capacity does not fully fit'}</strong><span>${first||'No new blocks required.'}${result.unscheduled?.length?` · Unscheduled: ${result.unscheduled.map(x=>`${escapeHtml(x.task_title)} ${x.minutes}m`).join(', ')}`:''}</span></div>${result.proposals?.length?'<button class="button primary" data-apply>Apply</button>':''}`;const btn=card.querySelector('[data-apply]');if(btn)btn.addEventListener('click',async()=>{try{await api('/api/reflow',{method:'POST',body:JSON.stringify({apply:true})});await refresh();}catch(e){showError(e);}});area.prepend(card);}

async function syncCalendar(announce=true){if(state.syncing)return;state.syncing=true;$('syncBtn').disabled=true;try{if(state.data?.settings?.outlook_mode==='graph'){const now=new Date(),end=new Date(now.getTime()+7*86400000);const result=await api('/api/graph/refresh',{method:'POST',body:JSON.stringify({start:now.toISOString(),end:end.toISOString()})});if(announce){const message=`Outlook refreshed: ${result.count} calendar items, ${result.moved_blocks} moved blocks, ${result.released_blocks} released blocks.`;showInfo(message);}}await refresh(false);}catch(e){showError(e);}finally{state.syncing=false;$('syncBtn').disabled=false;}}
async function checkOwnerProgress(){state.progressRisks=[];if(!state.data?.derived?.progress_watcher_available)return;const now=new Date();const current=(state.data.blocks||[]).filter(b=>b.status==='planned'&&new Date(b.start)<=now&&new Date(b.end)>=now);for(const block of current.slice(0,3)){try{const result=await api(`/api/progress-notification/${encodeURIComponent(block.id)}`,{method:'POST',body:'{}'}),p=result.progress;if(['needs_attention','at_risk'].includes(p.state)){state.progressRisks.push({...p,task_id:block.task_id});if(result.notify)maybeNotify(taskById(block.task_id),p);}}catch(e){showError(e);}}}
async function enableAlerts(){if(!('Notification'in window))return;const permission=await Notification.requestPermission();$('notificationsBtn').hidden=permission==='granted';}
function maybeNotify(task,p){if(!task||!['needs_attention','at_risk'].includes(p.state))return;const key=`${task.id}:${p.state}`;if(state.notifyStates[key])return;state.notifyStates[key]=true;if('Notification'in window&&Notification.permission==='granted')new Notification(`SkillFoundry: ${displayTitle(task)}`,{body:p.message});}
function showInfo(message){const area=$('alertArea');const card=document.createElement('div');card.className='alert info';card.innerHTML=`<div class="alert-copy"><strong>Task Cockpit</strong><span>${escapeHtml(message)}</span></div>`;area.prepend(card);}
function showError(error){const area=$('alertArea');const card=document.createElement('div');card.className='alert danger';card.innerHTML=`<div class="alert-copy"><strong>Task Cockpit error</strong><span>${escapeHtml(error.message||String(error))}</span></div>`;area.prepend(card);}
function taskById(id){return state.data?.tasks?.find(t=>t.id===id);}
function candidateById(id){return state.data?.candidates?.find(candidate=>candidate.id===id);}
function displayTitle(item){return item?.display_title||item?.title||item?.work_item_id||item?.id||'Project work item';}
function blocksForToday(){return (state.data?.blocks||[]).filter(isTodayEvent);}
function isTodayEvent(ev){const d=new Date(ev.start),n=new Date();return d.getFullYear()===n.getFullYear()&&d.getMonth()===n.getMonth()&&d.getDate()===n.getDate();}
function boardStatus(task){if(task.status==='done')return'done';if(task.status==='waiting')return'waiting';if(task.status==='inbox')return'inbox';const scheduled=Number(state.data.derived.scheduled_minutes?.[task.id]||0);return scheduled>0?'scheduled':'todo';}
function taskSort(a,b){const dueA=a.due_date||'9999-12-31',dueB=b.due_date||'9999-12-31';if(dueA!==dueB)return dueA.localeCompare(dueB);const rank={critical:0,high:1,normal:2,low:3};return(rank[a.priority]??2)-(rank[b.priority]??2)||displayTitle(a).localeCompare(displayTitle(b));}
function minutesBetween(a,b){return Math.max(0,Math.round((new Date(b)-new Date(a))/60000));}
function fmtMinutes(value){value=Math.max(0,Number(value||0));const h=Math.floor(value/60),m=value%60;return h?`${h}h ${String(m).padStart(2,'0')}m`:`${m}m`;}
function fmtTime(value){return new Intl.DateTimeFormat(undefined,{hour:'2-digit',minute:'2-digit',hour12:false}).format(new Date(value));}
function localDate(value){const y=value.getFullYear(),m=String(value.getMonth()+1).padStart(2,'0'),d=String(value.getDate()).padStart(2,'0');return`${y}-${m}-${d}`;}
function escapeHtml(value){return String(value??'').replace(/[&<>'"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));}

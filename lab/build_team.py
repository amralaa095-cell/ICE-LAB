"""Builds lab/team.json, the data behind the lab floor page (lab-floor.html).
Usage (from the repository folder): python3 lab/build_team.py
Run it after any change to lab/tasks/, lab/reports/, lab/status.md or lab/machines.json.
The lab manager runs it at the end of every task round.

It reads:
  lab/machines.json            the machines and their engineers
  lab/status.md                last simulation test and open notes per machine
  lab/tasks/YYYY-MM-DD.md      each day's tasks (one '## eng-<id> · ...' section per engineer)
  lab/reports/YYYY-MM-DD/*.md  which engineers wrote a report that day

Task line states (in the tasks files):
  - [ ] not started    - [~] in progress    - [x] done    - [!] blocked (needs Amr)
"""
import json, os, re, glob, datetime

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lab = os.path.join(root, 'lab')

machines = json.load(open(os.path.join(lab, 'machines.json'), encoding='utf-8'))

# --- status.md: last sim test + open notes per engineer ---
status_rows = {}
status_path = os.path.join(lab, 'status.md')
if os.path.exists(status_path):
    for line in open(status_path, encoding='utf-8'):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) >= 8:
            m = re.search(r'`(eng-[\w-]+)`', cells[2])
            if m:
                status_rows[m.group(1)] = {'last_sim_test': cells[6], 'open_notes': cells[7]}

STATE = {' ': 'todo', '': 'todo', '~': 'doing', 'x': 'done', 'X': 'done', '!': 'blocked'}
TASK_RE = re.compile(r'^\s*[-*]\s*\[([ xX~!]?)\]\s*(.+?)\s*$')
HEAD_RE = re.compile(r'^##\s+(eng-[\w-]+)')


def parse_task(text):
    parts = [p.strip() for p in re.split(r'\s+·\s+', text)]
    task = {'text': parts[0], 'output': '', 'priority': ''}
    for p in parts[1:]:
        if p.startswith('الناتج المطلوب'):
            task['output'] = p.split(':', 1)[-1].strip()
        elif p.startswith('الأولوية'):
            task['priority'] = p.split(':', 1)[-1].strip()
        else:
            task['text'] += ' · ' + p
    return task


days = {}
for path in sorted(glob.glob(os.path.join(lab, 'tasks', '*.md'))):
    date = os.path.basename(path)[:-3]
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
        continue
    day = {'request': '', 'engineers': {}, 'notes': []}
    current = None
    in_notes = False
    req = []
    for line in open(path, encoding='utf-8'):
        if line.startswith('>') and current is None:
            q = line[1:].strip()
            if q and q != '...':
                req.append(q)
            continue
        h = HEAD_RE.match(line)
        if h:
            current, in_notes = h.group(1), False
            day['engineers'].setdefault(current, [])
            continue
        if line.startswith('## '):
            current, in_notes = None, 'ملاحظات' in line
            continue
        t = TASK_RE.match(line)
        if t and current:
            task = parse_task(t.group(2))
            if task['text'] in ('المهمة', '...'):
                continue
            task['state'] = STATE.get(t.group(1), 'todo')
            day['engineers'][current].append(task)
        elif in_notes and line.strip().startswith('-'):
            n = line.strip()[1:].strip()
            if n and n != '...':
                day['notes'].append(n)
    day['request'] = ' '.join(req)
    day['engineers'] = {k: v for k, v in day['engineers'].items() if v}
    days[date] = day

reports = {}
for d in sorted(glob.glob(os.path.join(lab, 'reports', '*'))):
    date = os.path.basename(d)
    if os.path.isdir(d) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
        reports[date] = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(d, '*.md')))

out = {
    'generated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    'repo': 'amralaa095-cell/ICE-LAB',
    'machines': [
        {
            'id': m['id'], 'agent': m['agent'], 'catalog_no': m.get('catalog_no'),
            'name': m['name'], 'model': m['model'], 'maker': m.get('maker', ''),
            'category': m['category'], 'status': m['status'],
            'quickstart': m.get('quickstart'), 'sim_bench': (m.get('sim') or {}).get('bench_id'),
            'sim_lab': (m.get('sim') or {}).get('lab_def_id'), 'notes': m.get('notes') or '',
            **status_rows.get(m['agent'], {}),
        }
        for m in machines
    ],
    'days': days,
    'reports': reports,
}
with open(os.path.join(lab, 'team.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"lab/team.json: {len(out['machines'])} engineers, {len(days)} task days, {sum(map(len, reports.values()))} reports")

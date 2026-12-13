"""Build the offline parity index from three QA dumps and the checked-out sources."""
import csv
import json
from pathlib import Path
import re
import sys
from collections import defaultdict

import json5

out = Path(__file__).resolve().parent
repo = out.parent / 'zed'
docs = repo / 'docs/src'
source = Path(sys.argv[1])


def desktop(name):
    rows = json.loads((source / name).read_text())['actions']
    actions = {a['name']: a for a in rows}
    assert len(rows) == len(actions) and actions
    return actions


mac = desktop('mac.json')
pinned = desktop('pinned.json')
mobile = set(json.loads((source / 'ios.json').read_text()))
menu = (repo / 'crates/zed_ios/src/view.rs').read_text().split('const COMMANDS:')[1].split('];')[0]
extra = (repo / 'crates/zed_ios/src/palette.rs').read_text().split('const GROUPS:')[1]
focused = set(json.loads((source / 'qa-focused.json').read_text()))
touch = {}
for caption, name in re.findall(r'\(\s*"([^"]+)",\s*"(\w+)"\s*,?\s*\)', menu + extra):
    key = 'editor::' + name
    assert key not in touch, key
    touch[key] = caption
assert touch and touch.keys() <= focused <= mobile, (touch.keys() - focused, focused - mobile)
matrix = [[v.strip() for v in line.strip('|').split('|')]
          for line in (out.parent / 'SPEC.md').read_text().splitlines()
          if re.match(r'^\| [A-Z]+ \| [0-9] \|', line)]
assert matrix and all(len(row) == 6 for row in matrix)
progress = [[v.strip() for v in line.strip('|').split('|')]
            for line in (out.parent / 'SPEC.md').read_text().splitlines()
            if re.match(r'^\| [A-Z]+ \| (?:Partiel|À porter|À vérifier) \|', line)]
assert all(len(row) == 4 for row in progress)
assert [row[0] for row in progress] == [row[0] for row in matrix]
for family, current in zip(matrix, progress):
    family.extend(current[1:])
groups = {
    'CMD': 'action app_menu command_palette menu picker toast zed_mobile',
    'AGENT': 'agent agents_sidebar skill_creator',
    'MODEL': 'bedrock',
    'TOOL': 'context_server',
    'PRED': 'copilot_edit_predictions edit_prediction zeta zed_predict_onboarding',
    'GIT': 'git git_graph git_panel git_picker branch_picker stash_picker worktree_picker',
    'COLLAB': 'collab collab_panel channel_modal',
    'TASK': 'task',
    'DEBUG': 'debug_panel debugger new_process_modal variable_list',
    'TERM': 'terminal terminal_panel',
    'REPL': 'repl notebook',
    'VIEW': 'image_viewer markdown svg tabular_data',
    'FIND': 'buffer_search project_search search text_finder',
    'NAV': 'file_finder go_to_line outline outline_panel project_bookmarks project_symbols',
    'DOC': 'encoding_selector line_ending_selector',
    'LANG': 'language_selector highlights_tree_view syntax_tree_view',
    'LSP': 'call_hierarchy diagnostics lsp_command_selector lsp_tool',
    'EDIT': 'editor journal',
    'SNIP': 'snippets',
    'PANE': 'multi_workspace pane tab_switcher window workspace',
    'PREF': 'settings_editor settings_profile_selector theme theme_selector icon_theme_selector',
    'KEYS': 'keymap_editor keystroke_input vim which_key',
    'FILE': 'project_panel projects recent_projects',
    'OS': 'cli',
    'ENV': 'toolchain',
    'REM': 'remote_debug',
    'OPS': 'activity_indicator auto_update console dev feedback onboarding welcome',
    'ACCOUNT': 'client',
}
by_namespace = {ns: group for group, names in groups.items() for ns in names.split()}
assert set(groups) <= {row[0] for row in matrix}


def classify(name):
    ns, _, verb = name.partition('::')
    if name in ('workspace::CopyPath', 'workspace::CopyRelativePath'):
        return 'FILE'
    if name in ('git::Clone', 'git::CreateRemote'):
        return 'SYNC'
    if ns in ('git', 'git_panel', 'workspace') and re.search('Push|Fetch|Pull|GitRemote|PullRequest', verb):
        return 'SYNC'
    if name in ('pane::GoBack', 'pane::GoForward'):
        return 'NAV'
    if name == 'pane::DeploySearch':
        return 'FIND'
    if ns == 'editor':
        if 'Blame' in verb:
            return 'GIT'
        if 'Snippet' in verb:
            return 'SNIP'
        if re.search('Completion|Definition|Diagnostic|CodeAction|Rename|References|Hover|Format|Implementation|SignatureHelp', verb):
            return 'LSP'
        if re.search('Prediction|InlineAssist', verb):
            return 'PRED'
    if ns in ('zed', 'workspace', 'zed_mobile'):
        for pattern, group in [('Extension', 'EXT'), ('Remote|Ssh', 'REM'), ('Settings|Theme', 'PREF'),
                               ('SignIn|SignOut|Account', 'ACCOUNT'), ('Save', 'DOC'), ('Keymap|VimMode|HelixMode', 'KEYS'),
                               ('FindText|FindProject', 'FIND'), ('File|Project', 'FILE')]:
            if re.search(pattern, verb):
                return group
    return by_namespace.get(ns, 'CMD')


shortcuts = defaultdict(list)
contexts = defaultdict(list)
for keymap in ('default-macos', 'specific-overrides-macos', 'vim'):
    for section in json5.loads((repo / f'assets/keymaps/{keymap}.json').read_text()):
        for key, command in section.get('bindings', {}).items():
            args = ''
            if isinstance(command, list):
                args = json.dumps(command[1:], ensure_ascii=False)
                command = command[0]
            if isinstance(command, str):
                context = section.get('context', 'global')
                contexts[command].append(f'{keymap} · {key} · {context} {args}'.strip())
                prefix = ''
                if keymap == 'vim':
                    # Zed ships both sets of bindings in vim.json. Preserve
                    # the complete condition in details for shared contexts.
                    if 'helix_mode' in context:
                        prefix = 'Helix · '
                    elif 'helix_' in context:
                        modes = re.findall(r'vim_(?:mode|operator) == (\w+)', context)
                        prefix = ('Helix · ' if modes and all(m.startswith('helix_') for m in modes)
                                  else 'Vim / Helix · ')
                    else:
                        prefix = 'Vim · '
                binding = prefix + key
                if binding not in shortcuts[command]:
                    shortcuts[command].append(binding)

# Only indexed, replayable scenarios. A GPUI registration alone is insufficient.
evidence = {}
for line in (out.parent / 'SPEC.md').read_text().splitlines():
    if not re.match(r'^\| `[a-z_]+::\w+` \| .* \| ZED_[A-Z_]+_OK \|$', line):
        continue
    name, gesture, result, marker = (v.strip() for v in line.strip('|').split('|'))
    name = name.strip('`')
    assert name in mobile and name not in evidence, name
    evidence[name] = [gesture, result, marker]
assert evidence
actions = []
details = {}
for name in sorted(pinned.keys() | mac.keys() | mobile):
    ref = pinned.get(name, mac.get(name, {}))
    details[name] = [contexts[name], ref.get('schema'), ref.get('documentation') or '']
    actions.append([name, classify(name), int(name in pinned), int(name in mac),
                    int(name in mobile), touch.get(name, ''), ' · '.join(shortcuts[name]),
                    ', '.join(ref.get('deprecated_aliases', [])), ref.get('human_name', ''), int(name in focused),
                    *evidence.get(name, ['', '', ''])])
with (out / 'actions.csv').open('w', newline='') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['action', 'famille_indicative', 'zed_1.34', 'mac_1.32', 'gpui_sim', 'menu_editeur',
                     'touches_indicatives', 'alias', 'libelle', 'focus_texte', 'geste_duo', 'observation_duo', 'preuve_duo'])
    for row in actions:
        writer.writerow(["'" + cell if isinstance(cell, str) and cell.startswith(('=', '+', '-', '@'))
                         else cell for cell in row])

settings = []
heading = ''
for number, line in enumerate((docs / 'reference/all-settings.md').read_text().splitlines(), 1):
    if line.startswith('#'):
        heading = line.lstrip('# ').split(' {#')[0]
    if line.startswith('- Setting: '):
        settings.append([line.split(': ', 1)[1].strip('"\x60 '), heading, str(number)])

manual = []
for line in (docs / 'SUMMARY.md').read_text().splitlines():
    if line.startswith('# '):
        heading = line[2:]
    elif match := re.search(r'\[([^]]+)\]\(([^)]+\.md)(?:#[^)]*)?\)', line):
        title, path = match.groups()
        path = path.removeprefix('./')
        assert (docs / path).is_file(), path
        manual.append([title, heading, path])

data = dict(matrix=matrix, actions=actions, settings=settings, manual=manual, details=details)
payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
template = (out / 'index.template').read_text()
assert template.count('/*INDEX*/') == 1
(out / 'Parite.html').write_text(template.replace('/*INDEX*/', payload))
print({k: len(v) for k, v in data.items()})
print('Mac', len(mac), 'Zed', len(pinned), 'iOS', len(mobile), 'Menu', len(touch), 'Focus texte', len(focused),
      'Bureau', len(mac.keys() | pinned.keys()), 'Commun', len(pinned.keys() & mobile))

"""Terminal rendering over one selection model. No filesystem mutations."""
from pathlib import Path
import os
import sys
import textwrap
from .catalog import make_plan

class Cancel(Exception):
    pass

class Numbered:
    def choose(self, title, options, selected=None, multiple=False):
        selected = set() if selected is None else set(selected)
        query = ''
        while True:
            print(f'\n{title} — selected: {len(selected)}', flush=True)
            visible = [(n, label) for n, label in enumerate(options) if query.lower() in label.lower()]
            for n, label in visible:
                print(f'{n + 1}. [{"x" if n in selected else " "}] {label}')
            answer = input('Numbers to toggle, /search, Enter next, b back, q cancel: ').strip()
            if answer == 'q': raise Cancel
            if answer == 'b': return None
            if answer.startswith('/'):
                query = answer[1:]; continue
            if not answer:
                if selected: return selected
                continue
            try:
                choices = {int(v) - 1 for v in answer.replace(',', ' ').split()}
                if not choices or any(n < 0 or n >= len(options) for n in choices): raise ValueError
                if not multiple:
                    if len(choices) != 1: raise ValueError
                    return choices
                selected ^= choices
            except ValueError:
                print('Enter listed numbers.')

    def text(self, title):
        answer = input(title + ' (blank to go back): ')
        return answer or None

    def preview(self, lines, ready, preview_only=False):
        print('\n' + '\n'.join(lines), flush=True)
        question = 'Finish preview without changes?' if preview_only else 'Install exactly this selection?'
        answer = input(question + ' y confirm, b back, q cancel: ').lower().strip()
        if answer == 'q': raise Cancel
        return ready and answer == 'y'

class Screen:
    def __init__(self, window, curses):
        self.window, self.curses = window, curses
        window.keypad(True)
        curses.noecho()
        try: curses.curs_set(0)
        except curses.error: pass

    def draw(self, title, lines, footer, cursor=0, offset=0):
        win = self.window
        win.erase()
        height, width = win.getmaxyx()
        def put(y, text, reverse=False):
            if y < height:
                try: win.addnstr(y, 0, text, max(1, width - 1), self.curses.A_REVERSE if reverse else 0)
                except self.curses.error: pass
        put(0, title)
        for row, text in enumerate(lines[offset:offset + max(1, height - 4)], 2):
            put(row, text, row - 2 + offset == cursor)
        put(max(0, height - 1), footer)
        win.refresh()

    def key(self):
        value = self.window.get_wch()
        if value in ('\x03', '\x04'): raise Cancel
        return value

    def choose(self, title, options, selected=None, multiple=False):
        selected = set() if selected is None else set(selected)
        query, searching, cursor = '', False, 0
        while True:
            visible = [n for n, label in enumerate(options) if query.lower() in label.lower()]
            cursor = max(0, min(cursor, len(visible) - 1))
            lines = [f'[{"x" if n in selected else " "}] {options[n]}' for n in visible]
            page = max(1, self.window.getmaxyx()[0] - 4)
            self.draw(f'{title} | Selected: {len(selected)} | Search: {query}', lines,
                      'Arrows move | Space toggle | Enter next | / search | Esc back | Ctrl-C cancel',
                      cursor, max(0, cursor - page + 1))
            key = self.key()
            if key == self.curses.KEY_RESIZE: continue
            if searching:
                if key in ('\n', '\r', '\x1b'):
                    searching = False
                elif key in ('\b', '\x7f', self.curses.KEY_BACKSPACE):
                    query = query[:-1]
                elif isinstance(key, str) and key.isprintable(): query += key
                cursor = 0
                continue
            if key == '\x1b': return None
            if key == '/': searching = True; continue
            if key in (self.curses.KEY_UP, 'k'): cursor = max(0, cursor - 1)
            elif key in (self.curses.KEY_DOWN, 'j'): cursor = min(len(visible) - 1, cursor + 1)
            elif key == ' ' and visible:
                n = visible[cursor]
                if multiple: selected ^= {n}
                else: selected = {n}
            elif key in ('\n', '\r', self.curses.KEY_ENTER):
                if not multiple and visible: return {visible[cursor]}
                if selected: return selected

    def text(self, title):
        value = ''
        while True:
            self.draw(title, [value], 'Enter accept | Esc back', -1)
            key = self.key()
            if key == '\x1b': return None
            if key in ('\n', '\r'): return value or None
            if key in ('\b', '\x7f', self.curses.KEY_BACKSPACE): value = value[:-1]
            elif isinstance(key, str) and key.isprintable(): value += key

    def preview(self, lines, ready, preview_only=False):
        offset = 0
        while True:
            width = max(10, self.window.getmaxyx()[1] - 2)
            wrapped = [part for line in lines for part in (textwrap.wrap(line, width) or [''])]
            title = 'Review preview only — no files will change' if preview_only else 'Review exact installation'
            self.draw(title if ready else 'Preflight failed — go back to revise', wrapped,
                      'y confirm | Esc/b back | arrows scroll | Ctrl-C cancel', -1, offset)
            key = self.key()
            if key in ('\x1b', 'b'): return False
            if key in ('y', 'Y') and ready: return True
            if key == self.curses.KEY_DOWN: offset = min(max(0, len(wrapped) - 1), offset + 1)
            if key == self.curses.KEY_UP: offset = max(0, offset - 1)


def flow(front, registry, items, args, preview):
    mode = args.requested_mode if args.tui else None
    selections = {'skill': set(), 'bundle': set()}
    supplied_scope = args.user or args.project is not None
    while True:
        choice = front.choose('Installation mode', ['Bundle mode — complete collections', 'Skill mode — individual skills and subagents']) if mode is None else {0 if mode == 'bundle' else 1}
        if choice is None: return None
        mode = 'bundle' if choice == {0} else 'skill'
        options = list(registry) if mode == 'bundle' else [f'{i.collection} / {i.kind}: {i.name}' for i in items]
        selected = front.choose('Select bundles' if mode == 'bundle' else 'Select skills and subagents', options, selections[mode], True)
        if selected is None:
            mode = None; continue
        selections[mode] = selected
        if not supplied_scope:
            scope = front.choose('Installation scope', ['User', 'Project'])
            if scope is None: continue
            args.user = scope == {0}
            args.project = None
            if args.user is False:
                path = front.text('Existing project directory')
                if path is None: continue
                args.project = Path(path).expanduser().resolve()
                if not args.project.is_dir():
                    front.preview(['Project directory must exist: ' + str(args.project)], False)
                    continue
        chosen = [items[n] for n in sorted(selected)] if mode == 'skill' else []
        plan = make_plan(registry, items, mode=mode,
                         collections=[list(registry)[n] for n in sorted(selected)] if mode == 'bundle' else (),
                         skills=[i.name for i in chosen if i.kind == 'skill'], agents=[i.name for i in chosen if i.kind == 'agent'])
        lines, ready = preview(plan)
        if front.preview(lines, ready, preview_only=args.dry_run): return plan


def run(registry, items, args, preview):
    try:
        # TERM=dumb is the explicit portable numbered frontend.
        if os.environ.get('TERM', 'dumb') == 'dumb':
            return flow(Numbered(), registry, items, args, preview)
        try:
            import curses
            import termios
            original_terminal = termios.tcgetattr(sys.stdin.fileno())
            window = curses.initscr()
        except Exception as exc:
            print(f'Full-screen terminal unavailable ({exc}); using numbered selection.')
            return flow(Numbered(), registry, items, args, preview)
        try:
            curses.cbreak()
            return flow(Screen(window, curses), registry, items, args, preview)
        finally:
            window.keypad(False)
            curses.nocbreak()
            curses.echo()
            curses.endwin()
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, original_terminal)
    except (Cancel, EOFError, KeyboardInterrupt):
        return None

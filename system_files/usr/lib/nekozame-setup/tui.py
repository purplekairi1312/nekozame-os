"""nekozame Setup in a terminal (over ssh, or with no desktop): the same steps as the
window, with gum. The work itself is in core.py.

Copyright (C) 2026 purplekairi1312. GPL-3.0-or-later.
"""
import shutil
import subprocess
import sys

import core

PINK, SOFT, DIM, MINT, ROSE = "#ffc0e5", "#e8def5", "#b3a7cb", "#c8f7dc", "#ffb3c8"
HAVE_GUM = bool(shutil.which("gum"))


def style(text, color=SOFT, bold=False):
    if not HAVE_GUM:
        return text
    argv = ["gum", "style", "--foreground", color] + (["--bold"] if bold else []) + [text]
    return subprocess.run(argv, capture_output=True, text=True).stdout.rstrip("\n")


def title(text):
    print()
    print(style("▸ " + text, PINK, bold=True), flush=True)


def confirm(question, default=True):
    if HAVE_GUM:
        return subprocess.run(["gum", "confirm", f"--default={'true' if default else 'false'}",
                               question]).returncode == 0
    a = input(f"{question} [{'Y/n' if default else 'y/N'}] ").strip().lower()
    return a.startswith("y") if a else default


def choose_many(header, rows, selected):
    """rows: [label]; selected: [label] ticked from the start. returns the chosen labels."""
    if not rows:
        return []
    if HAVE_GUM:
        argv = ["gum", "choose", "--no-limit", "--header", header, "--height", "20"]
        if selected:
            argv += ["--selected", ",".join(selected)]
        r = subprocess.run(argv + rows, stdout=subprocess.PIPE, text=True)
        if r.returncode != 0:
            return selected
        return [x for x in r.stdout.split("\n") if x]
    print(header)
    for i, row in enumerate(rows, 1):
        print(f"  {i:2}. [{'x' if row in selected else ' '}] {row}")
    a = input("Numbers to pick, with spaces (Enter keeps the ticked ones): ").split()
    if not a:
        return selected
    return [rows[int(n) - 1] for n in a if n.isdigit() and 0 < int(n) <= len(rows)]


def choose_one(header, rows, selected):
    """rows: [label]; returns the chosen label (Esc keeps the selected one)."""
    if HAVE_GUM:
        argv = ["gum", "choose", "--header", header, "--height", "12"]
        if selected and "," in selected:
            # gum splits --selected at commas: the marked row goes first, where the cursor starts
            rows = [selected] + [r for r in rows if r != selected]
        elif selected:
            argv += ["--selected", selected]
        r = subprocess.run(argv + rows, stdout=subprocess.PIPE, text=True)
        return r.stdout.strip() or selected
    print(header)
    for i, row in enumerate(rows, 1):
        print(f"  {i:2}. ({'*' if row == selected else ' '}) {row}")
    a = input("Number (Enter keeps the marked one): ").strip()
    return rows[int(a) - 1] if a.isdigit() and 0 < int(a) <= len(rows) else selected


def ask_text(header, value="", password=False):
    if HAVE_GUM:
        argv = ["gum", "input", "--header", header, "--value", value] + (["--password"] if password else [])
        r = subprocess.run(argv, stdout=subprocess.PIPE, text=True)
        return r.stdout.strip() if r.returncode == 0 else value
    if password:
        import getpass
        return getpass.getpass(f"{header}: ") or value
    return input(f"{header} [{value}]: ").strip() or value


def ask_options(item):
    """the questions under a ticked item, in order (some only after an earlier answer)."""
    for o in item.options:
        if not o.shown(item):
            continue
        head = f"{item.name}: {o.name}" + (f" ({o.summary})" if o.summary else "")
        if o.kind == "menu":
            names = dict(o.values)
            pick = choose_one(head, list(names.values()), names.get(o.value))
            o.value = next((k for k, v in names.items() if v == pick), o.value)
        elif o.kind == "ticks":
            names = dict(o.values)
            picked = choose_many(head, list(names.values()), [names[v] for v in o.value if v in names])
            o.value = [k for k, v in names.items() if v in picked]
        elif o.kind == "yesno":
            o.value = "yes" if confirm(head, o.value == "yes") else "no"
        else:
            o.value = ask_text(head, str(o.value), password=o.kind == "password")


def choose_plugins(cat):
    """the music checklist: gum filter to search it; without gum, the sets are enough."""
    rows = {f"{p.name}  [{p.group} · {p.formats.replace(',', '/')}]  {p.summary}": p for p in cat.plugins}
    if not HAVE_GUM:
        print(f"  {sum(p.chosen for p in cat.plugins)} ticked by the sets (gum lists them all)")
        return
    sel = [r for r, p in rows.items() if p.chosen]
    argv = ["gum", "filter", "--no-limit", "--height", "25", "--header",
            "Plugins (type to search, Tab picks, Enter confirms)", "--placeholder", "synth, reverb, guitar, drum…"]
    if sel:
        argv += ["--selected", ",".join(sel)]
    r = subprocess.run(argv, input="\n".join(rows), stdout=subprocess.PIPE, text=True)
    if r.returncode != 0:
        return
    picked = set(x for x in r.stdout.split("\n") if x)
    for row, p in rows.items():
        p.chosen = p.installed or row in picked


def main(first_run=False):
    print(style("nekozame Setup", PINK, bold=True))
    print(style("Pick your apps, music, games, containers and tweaks. Whatever you pick gets nekozame's "
                "setup.", SOFT))
    if not confirm("Set up now?"):
        core.mark_done()
        print("Open it again any time: nekozame-setup")
        return 0

    tabs = core.load()
    for tab in tabs:
        title(tab.name)
        if tab.about:
            print(style("  " + tab.about, DIM))
        for cat in tab.categories:
            if cat.about:
                print(style(f"  {cat.name}: {cat.about}", DIM))
            if cat.kind == "plugins":
                choose_plugins(cat)
                continue
            rows = {f"{i.name}, {i.summary}" if i.summary else i.name: i for i in cat.items}
            if cat.choice:
                now = next((r for r, i in rows.items() if i.chosen), None)
                pick = choose_one(cat.name, list(rows), now)
                for r, i in rows.items():
                    i.chosen = r == pick
                continue
            for r, i in list(rows.items()):
                if i.always or i.installed:
                    print("  ✓ " + i.name + style(", always on" if i.always else ", already here", DIM))
                    del rows[r]
            if rows:
                picked = choose_many(f"{cat.name}: space ticks, Enter goes on", list(rows),
                                     [r for r, i in rows.items() if i.chosen])
                for r, i in rows.items():
                    i.chosen = r in picked
                    if i.set and i.chosen:
                        core.apply_set(i, core.all_plugins(tabs), True)
                    if i.chosen and i.options:
                        ask_options(i)
            if cat.default_of:
                ticked = [i for i in cat.items if i.chosen]
                if len(ticked) > 1:
                    now = cat.default if cat.default in ticked else ticked[0]
                    name = choose_one(f"Default {cat.default_of}", [i.name for i in ticked], now.name)
                    cat.default = next(i for i in ticked if i.name == name)
                elif ticked:
                    cat.default = ticked[0]

    tasks = core.plan(tabs)
    title("Setting up")
    print(style(f"  Details: {core.LOG.replace(core.HOME, '~')}", DIM))

    def changed(t):
        if t.state == core.RUNNING:
            print(f"  · {t.name}…", flush=True)
        elif t.state == core.OK:
            print("  " + style("✓", MINT) + f" {t.name}", flush=True)
        elif t.state == core.FAILED:
            print("  " + style("!", ROSE) + f" {t.name}: {t.note}", flush=True)

    core.Runner(tasks, on_change=changed).run()
    core.mark_done()

    for t in core.later(tasks):
        title(t.name)
        sys.stdout.flush()
        if not core.DRY:
            import os
            subprocess.run(["bash", "-c", t.later], env=dict(os.environ, **t.env))

    if not core.tailscale_logged_in() and shutil.which("tailscale"):
        title("Tailscale")
        if confirm("Log in to Tailscale now? It reaches your other devices from anywhere"):
            subprocess.run(["tailscale", "login"])

    failed = core.failed(tasks)
    print()
    if failed:
        print(style("Almost done. These didn't work: " + ", ".join(t.name for t in failed), ROSE))
        print("Run nekozame-setup again to try once more.")
    else:
        print(style("All set <3", PINK, bold=True))
        print("Log out and back in once, so the shortcuts work everywhere. More: ujust")
    if first_run and sys.stdin.isatty():
        input("Press Enter to close ")
    return 0

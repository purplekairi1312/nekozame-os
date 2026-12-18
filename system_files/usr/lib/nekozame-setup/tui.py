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


def main(first_run=False):
    print(style("nekozame Setup", PINK, bold=True))
    print(style("Pick your apps and extras. The look, the shortcuts and your screens are set "
                "for you.", SOFT))
    if not confirm("Set up now?"):
        core.mark_done()
        print("Open it again any time: nekozame-setup")
        return 0

    cats, extras = core.load()

    title("Apps")
    rows, picked, by_label = [], [], {}
    for name, apps in cats:
        for a in apps:
            if a.installed:
                continue
            lbl = f"{name}: {a.name}, {a.summary}"
            rows.append(lbl)
            by_label[lbl] = a
            if a.chosen:
                picked.append(lbl)
    ticked = set(choose_many("Space ticks, Enter goes on. Bazaar has many more.", rows, picked))
    for lbl, a in by_label.items():
        a.chosen = lbl in ticked

    title("Extras")
    rows, by_label = [], {}
    for e in extras:
        if e.done:
            print("  ✓ " + e.name + style(", already set up", DIM))
            continue
        lbl = f"{e.name}: {e.summary}"
        rows.append(lbl)
        by_label[lbl] = e
    for lbl in choose_many("Each is off unless you tick it", rows, []):
        by_label[lbl].chosen = True

    tasks = core.plan(cats, extras)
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
            subprocess.run(["bash", "-c", t.later])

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

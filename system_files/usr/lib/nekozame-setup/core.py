"""nekozame Setup's core: what the window (gui.py) and the terminal version (tui.py)
share. It reads the catalog, finds what is already there, and runs the chosen things
one after another, each with its own state, writing everything to one log.

The catalog is /usr/share/nekozame-os/setup/catalog.yaml (NEKOZAME_ROOT=dir puts a
folder in front of every path, to try it out of the image).

Copyright (C) 2026 purplekairi1312. GPL-3.0-or-later.
"""
import glob
import json
import os
import shlex
import shutil
import subprocess
import threading
import time

import yaml

ROOT = os.environ.get("NEKOZAME_ROOT", "")
CATALOG = ROOT + "/usr/share/nekozame-os/setup/catalog.yaml"
ROOT_HELPER = ROOT + "/usr/libexec/nekozame-setup-root"
HOME = os.path.expanduser("~")
STATE = os.path.join(os.environ.get("XDG_STATE_HOME", HOME + "/.local/state"), "nekozame")
DONE = os.path.join(STATE, "setup-done")
LOG = os.path.join(STATE, "setup.log")
DRY = bool(os.environ.get("NEKOZAME_SETUP_DRY"))  # show everything, change nothing

WAITING, RUNNING, OK, FAILED, SKIPPED = "waiting", "running", "ok", "failed", "skipped"


def variant():
    """deck, nvidia or amd (amd also means intel: the image without nvidia's driver)."""
    try:
        if open(ROOT + "/usr/share/nekozame-os/variant").read().strip() == "deck":
            return "deck"
    except OSError:
        pass
    try:
        info = json.load(open(ROOT + "/usr/share/ublue-os/image-info.json"))
        if "nvidia" in info.get("image-name", ""):
            return "nvidia"
    except (OSError, ValueError):
        pass
    return "amd"


def under_niri():
    run = os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    return bool(os.environ.get("NIRI_SOCKET") or glob.glob(run + "/niri.wayland-*.sock"))


def sh_ok(cmd):
    """a shell test from the catalog: True when it exits 0."""
    if not cmd:
        return False
    try:
        return subprocess.run(["bash", "-c", cmd], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def installed_flatpaks():
    try:
        out = subprocess.run(["flatpak", "list", "--app", "--columns=application"],
                             capture_output=True, text=True, timeout=30).stdout
        return set(out.split())
    except (OSError, subprocess.TimeoutExpired):
        return set()


def appstream_icon(app_id):
    """the app's icon from Flathub's AppStream data on this machine, if it's there."""
    for base in ("/var/lib/flatpak", HOME + "/.local/share/flatpak"):
        for size in ("128x128", "64x64"):
            for p in glob.glob(f"{base}/appstream/flathub/*/active/icons/{size}/{app_id}.png"):
                return p
    for p in glob.glob(f"/var/lib/flatpak/exports/share/icons/hicolor/*/apps/{app_id}.*"):
        return p
    return None


class App:
    def __init__(self, d, category):
        self.id = d["id"]
        self.name = d["name"]
        self.summary = d.get("summary", "")
        self.category = category
        self.pick = bool(d.get("pick"))
        self.script = d.get("script")
        self.check = d.get("check")
        self.after = d.get("after")
        self.icon = d.get("icon") or appstream_icon(self.id)
        self.installed = False
        self.chosen = False

    def find(self, flatpaks):
        self.installed = sh_ok(self.check) if self.script else self.id in flatpaks
        self.chosen = self.pick and not self.installed


class Extra:
    def __init__(self, d):
        self.id = d["id"]
        self.name = d["name"]
        self.summary = d.get("summary", "")
        self.runs = d.get("runs", "user")
        self.command = d.get("command", "")
        self.check = d.get("check")
        self.done = False
        self.chosen = False

    def find(self):
        self.done = sh_ok(self.check)


def load():
    """(categories, extras): categories is [(name, [App])], only what fits this image."""
    data = yaml.safe_load(open(CATALOG))
    v = variant()
    flatpaks = installed_flatpaks()
    cats = []
    for c in data.get("apps", []):
        apps = [App(d, c["category"]) for d in c["items"] if v in d.get("variants", [v])]
        for a in apps:
            a.find(flatpaks)
        if apps:
            cats.append((c["category"], apps))
    extras = [Extra(d) for d in data.get("extras", []) if v in d.get("variants", [v])]
    for e in extras:
        e.find()
    return cats, extras


# --- the work: a queue of tasks, each with a state ---------------------------------

class Task:
    def __init__(self, name, cmd=None, fn=None, root=None, later=None, quiet=False):
        self.name = name
        self.cmd = cmd        # shell command, run as you
        self.fn = fn          # or a python function (log) -> bool
        self.root = root      # or one of the root helper's jobs: run in one go, one password
        self.later = later    # or a command that asks more: opens in a terminal at the end
        self.quiet = quiet    # nekozame's own steps: a failure is noted, not shown as an error
        self.state = WAITING
        self.note = ""


def base_tasks():
    """what everyone gets, no questions: the look, the shortcuts, the screen, the editor."""
    t = []
    niri = under_niri() and os.path.exists("/etc/greetd/config.toml")
    if niri:
        t.append(Task("Shortcuts", cmd="nekozame-keys", quiet=True))
        if not os.path.exists(os.path.join(STATE, "display-done")):
            t.append(Task("Screens", cmd=f"nekozame-display --auto && touch {shlex.quote(STATE)}/display-done",
                          quiet=True))
    fonts = os.path.join(os.environ.get("XDG_CONFIG_HOME", HOME + "/.config"), "nekozame/fonts")
    if not (os.path.exists(fonts) and os.path.getsize(fonts)):
        t.append(Task("Fonts", cmd="nekozame-fonts system jetbrains", quiet=True))
    return t


def end_tasks():
    """after the apps: the theme in them, then the editor (the slowest, so last)."""
    t = [Task("nekozame's look in your apps", cmd="nekozame-apps-theme; nekozame-look", quiet=True)]
    if not os.path.exists(HOME + "/.config/emacs/bin/doom") and not os.path.exists(
            os.path.join(os.environ.get("XDG_CONFIG_HOME", HOME + "/.config"), "nekozame/editor")):
        t.append(Task("Doom Emacs", cmd="nekozame-doom", quiet=True))
    return t


def plan(cats, extras):
    """the chosen apps and extras, plus nekozame's own steps, in the order they run."""
    root_jobs = ["tailscale", "input-group"]
    names = ["Tailscale"]
    for e in extras:
        if e.chosen and not e.done and e.runs == "root":
            root_jobs.append(e.id)
            names.append(e.name)
    tasks = [Task(", ".join(names), root=root_jobs, quiet=len(names) == 1)]
    tasks += base_tasks()
    for _, apps in cats:
        for a in apps:
            if a.chosen and not a.installed:
                if a.script:
                    cmd = a.script
                else:
                    cmd = f"flatpak install --system --noninteractive -y flathub {shlex.quote(a.id)}"
                if a.after:
                    cmd += f" && {{ {a.after} ; true; }}"
                tasks.append(Task(a.name, cmd=cmd))
    for e in extras:
        if e.chosen and not e.done and e.runs != "root":
            if e.runs == "later":
                tasks.append(Task(e.name, later=e.command))
            else:
                tasks.append(Task(e.name, cmd=e.command))
    tasks += end_tasks()
    return tasks


class Runner:
    """runs the tasks in a thread. on_change(task) after each state change; on_line(text)
    for every line of output (the details); on_done() at the end."""

    def __init__(self, tasks, on_change=None, on_line=None, on_done=None):
        self.tasks = tasks
        self.on_change = on_change or (lambda t: None)
        self.on_line = on_line or (lambda s: None)
        self.on_done = on_done or (lambda: None)
        self.stop = False

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()

    def log(self, text):
        with open(LOG, "a") as f:
            f.write(text + "\n")
        self.on_line(text)

    def set(self, task, state, note=""):
        task.state, task.note = state, note
        self.on_change(task)

    def run_cmd(self, argv, task):
        self.log(f"$ {' '.join(argv) if len(argv) > 1 else argv[0]}")
        if DRY:
            time.sleep(1.2)
            return True
        env = dict(os.environ, NEKOZAME_SETUP="1", TERM="dumb", NO_COLOR="1")
        try:
            p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, text=True, env=env, bufsize=1)
        except OSError as e:
            self.log(str(e))
            return False
        last = ""
        for line in p.stdout:
            line = line.rstrip("\n").split("\r")[-1]
            if line.strip():
                last = line.strip()
                self.log(line)
        p.wait()
        if p.returncode != 0:
            task.note = last[:120]
        return p.returncode == 0

    def run(self):
        os.makedirs(STATE, exist_ok=True)
        self.log(f"--- nekozame Setup, {time.strftime('%Y-%m-%d %H:%M')}")
        for t in self.tasks:
            if self.stop:
                break
            if t.later:
                self.set(t, WAITING, "Opens when the rest is done")
                continue
            self.set(t, RUNNING)
            self.log(f"== {t.name}")
            if t.root is not None:
                ok = self.run_cmd(["pkexec", ROOT_HELPER] + t.root, t)
            elif t.fn:
                ok = t.fn(self.log)
            else:
                ok = self.run_cmd(["bash", "-c", t.cmd], t)
            if ok:
                self.set(t, OK)
            else:
                self.set(t, FAILED, t.note or "Didn't work, see the details")
        self.on_done()


def failed(tasks):
    return [t for t in tasks if t.state == FAILED and not t.quiet]


def later(tasks):
    return [t for t in tasks if t.later]


def open_in_terminal(cmd):
    """for the extras that ask more (emulation, music production): a terminal of their own."""
    if DRY:
        return
    for term in ("ghostty", "konsole", "kgx", "xterm"):
        if shutil.which(term):
            argv = [term, "-e", "bash", "-c", f"{cmd}; echo; read -r -p 'Press Enter to close ' _"]
            subprocess.Popen(argv, start_new_session=True)
            return


def mark_done():
    os.makedirs(STATE, exist_ok=True)
    open(DONE, "a").close()


def tailscale_logged_in():
    try:
        out = subprocess.run(["tailscale", "status", "--json"], capture_output=True,
                             text=True, timeout=10).stdout
        return json.loads(out).get("BackendState") == "Running"
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return False


def tailscale_login_url():
    """starts tailscale's login and returns the page to open, or None."""
    try:
        p = subprocess.Popen(["tailscale", "login", "--timeout=10m"], stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True)
    except OSError:
        return None
    end = time.time() + 20
    for line in p.stdout:
        for word in line.split():
            if word.startswith("https://login.tailscale.com/"):
                return word
        if time.time() > end:
            break
    return None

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
from concurrent.futures import ThreadPoolExecutor
import time

import yaml

ROOT = os.environ.get("NEKOZAME_ROOT", "")
CATALOG = ROOT + "/usr/share/nekozame-os/setup/catalog.yaml"
ROOT_HELPER = ROOT + "/usr/libexec/nekozame-setup-root"
PLUGINS = ROOT + "/usr/share/nekozame-os/audinux/catalog.tsv"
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


def layered_packages():
    """what's layered onto the system (rpm-ostree), now or at the next boot."""
    try:
        out = subprocess.run(["rpm-ostree", "status", "--json"], capture_output=True,
                             text=True, timeout=30).stdout
        return set(json.loads(out)["deployments"][0].get("requested-packages", []))
    except (OSError, ValueError, KeyError, IndexError, subprocess.TimeoutExpired):
        return set()


def installed_flatpaks():
    try:
        out = subprocess.run(["flatpak", "list", "--app", "--columns=application"],
                             capture_output=True, text=True, timeout=30).stdout
        return set(out.split())
    except (OSError, subprocess.TimeoutExpired):
        return set()


class Item:
    """one thing the setup offers (see catalog.yaml for the fields)."""

    def __init__(self, d, category):
        self.id = d["id"]
        self.name = d["name"]
        self.summary = d.get("summary", "")
        self.category = category
        self.pick = bool(d.get("pick"))
        self.always = bool(d.get("always"))
        self.flatpak = d.get("flatpak")
        self.command = d.get("command")
        self.root = d.get("root")
        self.later = d.get("later")
        self.after = d.get("after")
        self.check = d.get("check")
        self.make_default = d.get("make_default")
        self.is_default = d.get("is_default")
        self.options = [Option(o) for o in d.get("options", [])]  # asked under it when ticked
        self.set = d.get("set")              # a plugin set: a group's name, starter or all
        self.set_plugins = d.get("plugins", [])  # the starter set's plugins
        self.daw = d.get("daw")              # a DAW in the Music tab (nekozame-music-production)
        self.show_if = d.get("show_if")      # only offered when this passes
        self.root_answers = d.get("root_answers")  # a root job its answers need first
        self.hidden = False
        self.installed = False  # already there: nothing to do
        self.chosen = False

    def find(self, flatpaks):
        if self.show_if and not sh_ok(self.show_if):
            self.hidden = True
            return
        if self.flatpak:
            self.installed = self.flatpak in flatpaks
        else:
            self.installed = sh_ok(self.check)
        self.chosen = self.always or self.installed or self.pick


class Option:
    """a question under an item, asked when it's ticked: its answer goes to the item's
    command as an environment variable (env, or NEKOZAME_ANSWER_<ID>).
    kind: menu (values), ticks (values, any of them), text, password, file, folder, yesno.
    when: "other=value": only asked when that option of the same item has that value."""

    def __init__(self, d):
        self.id = d["id"]
        self.name = d["name"]
        self.kind = d.get("kind", "text")
        self.values = [(v["id"], v["name"]) if isinstance(v, dict) else (str(v), str(v))
                       for v in d.get("values", [])]
        self.summary = d.get("summary", "")
        self.env = d.get("env") or "NEKOZAME_ANSWER_" + self.id.upper().replace("-", "_")
        self.when = d.get("when")
        self.root_only = bool(d.get("root_only"))  # only for its root job (a share's password)
        default = d.get("default")
        if default is None:
            default = (self.values[0][0] if self.values and self.kind == "menu" else
                       [] if self.kind == "ticks" else "no" if self.kind == "yesno" else "")
        if isinstance(default, str):
            import getpass
            default = default.replace("$USER", getpass.getuser())
        self.value = default

    def shown(self, item):
        if not self.when:
            return True
        key, want = self.when.split("=", 1)
        other = next((o for o in item.options if o.id == key), None)
        return other is not None and other.shown(item) and str(other.value) in want.split("|")

    def answer(self):
        return " ".join(self.value) if isinstance(self.value, list) else str(self.value)


def answers(item):
    """the item's answers, for its command's environment."""
    return {o.env: o.answer() for o in item.options if o.shown(item) and not o.root_only}


def root_answers(item):
    """(job, [values]) when the item's answers need a root job first (a network share),
    else None. catalog: root_answers: {job: share, when: "games=share", keys: [...]}"""
    ra = item.root_answers
    if not ra:
        return None
    if ra.get("when"):
        key, want = ra["when"].split("=", 1)
        o = next((o for o in item.options if o.id == key), None)
        if o is None or str(o.value) not in want.split("|"):
            return None
    by_id = {o.id: o.answer() for o in item.options}
    return ra["job"], [by_id.get(k, "") for k in ra.get("keys", [])]


def write_root_answers(job, values, log):
    """for the root job: a file only you can read, in /run/user; the job deletes it."""
    path = os.path.join(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"), f"nekozame-setup-{job}")
    log(f"$ write {path}")
    if DRY:
        return True
    if any("\n" in v for v in values):
        return False
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write("".join(v + "\n" for v in values))
    return True


class Plugin:
    """one line of the music checklist (audinux's catalog.tsv)."""

    def __init__(self, line):
        f = line.rstrip("\n").split("\t")
        self.name, self.formats, self.packages, self.summary = f[0], f[1], f[2].split(), f[3]
        self.group = f[4] if len(f) > 4 else "Other"
        self.installed = False
        self.chosen = False


def load_plugins():
    try:
        lines = open(PLUGINS).read().splitlines()
    except OSError:
        return []
    plugins = [Plugin(x) for x in lines if x.count("\t") >= 3]
    have = layered_packages()
    for p in plugins:
        p.installed = p.chosen = any(x in have for x in p.packages)
    return plugins


def apply_set(item, plugins, on):
    """ticks (or unticks) a set's plugins; what's on this computer stays ticked."""
    for p in plugins:
        if item.set == "all" or p.group == item.set or p.name in item.set_plugins:
            p.chosen = on or p.installed


class Category:
    def __init__(self, d, tab):
        self.name = d["name"]
        self.about = d.get("about", "")
        self.choice = bool(d.get("choice"))  # a setting: one of its items, as a menu
        self.default_of = d.get("default")    # "browser", "editor": the ticked ones can be default
        self.default = None                   # the Item that is (or becomes) the default
        self.kind = d.get("kind")             # plugins: the music checklist, searchable
        self.plugins = []
        self.tab = tab
        self.items = []

    def chosen(self):
        return [i for i in self.items if i.chosen]


class Tab:
    def __init__(self, d):
        self.name = d["name"]
        self.about = d.get("about", "")
        self.categories = []


def fonts_now():
    """(interface, code) from nekozame-fonts' state file, or None."""
    try:
        kv = dict(line.strip().split("=", 1) for line in open(os.path.join(
            os.environ.get("XDG_CONFIG_HOME", HOME + "/.config"), "nekozame/fonts")) if "=" in line)
    except OSError:
        return None
    return (kv["interface"], kv["code"]) if "interface" in kv and "code" in kv else None


def load():
    """[Tab], with only the categories and items that fit this image and desktop."""
    data = yaml.safe_load(open(CATALOG))
    v, niri = variant(), under_niri()
    flatpaks = installed_flatpaks()
    fonts = fonts_now()
    tabs = []
    for t in data.get("tabs", []):
        tab = Tab(t)
        for c in t.get("categories", []):
            if v not in c.get("variants", [v]) or (c.get("niri") and not niri):
                continue
            cat = Category(c, tab)
            cat.items = [Item(d, cat) for d in c.get("items", []) if v in d.get("variants", [v])]
            if cat.kind == "plugins":
                cat.plugins = load_plugins()
            if cat.items or cat.plugins:
                tab.categories.append(cat)
        if tab.categories:
            tabs.append(tab)
    # what's there already: small shell checks, all at once instead of one after another
    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(lambda i: i.find(flatpaks), items(tabs)))
    for t in tabs:
        for c in t.categories:
            c.items = [i for i in c.items if not i.hidden]
        t.categories = [c for c in t.categories if c.items or c.plugins]
    tabs[:] = [t for t in tabs if t.categories]
    for cat in (c for t in tabs for c in t.categories):
        for i in cat.items:
            if fonts and i.id.startswith(("ui-", "code-")):
                i.installed = i.id in ("ui-" + fonts[0], "code-" + fonts[1])
                i.chosen = i.installed
        if cat.choice:
            # a setting: what's set now wins, else nekozame's default
            have = [i for i in cat.items if i.installed]
            first = have[0] if have else next((i for i in cat.items if i.pick), cat.items[0])
            for i in cat.items:
                i.chosen = i is first
        elif cat.default_of:
            # the default now, if it's one of these; else the first ticked one
            now = next((i for i in cat.items if i.installed and sh_ok(i.is_default)), None)
            cat.default = now or next((i for i in cat.items if i.chosen), None)
    # the plugin sets ticked from the start (the starter set) tick their plugins, the
    # first time only: once any are on this computer, those are what's ticked
    plugins = all_plugins(tabs)
    if plugins and not any(p.installed for p in plugins):
        for i in items(tabs):
            if i.set and i.chosen:
                apply_set(i, plugins, True)
    return tabs


def all_plugins(tabs):
    return [p for t in tabs for c in t.categories for p in c.plugins]


def items(tabs):
    return [i for t in tabs for c in t.categories for i in c.items]


# --- the work: a queue of tasks, each with a state ---------------------------------

class Task:
    def __init__(self, name, cmd=None, fn=None, root=None, later=None, quiet=False, env=None):
        self.name = name
        self.env = env or {}  # the item's answers
        self.cmd = cmd        # shell command, run as you
        self.fn = fn          # or a python function (log) -> bool
        self.root = root      # or one of the root helper's jobs: run in one go, one password
        self.later = later    # or a command that asks more: opens in a terminal at the end
        self.quiet = quiet    # nekozame's own steps: a failure is noted, not shown as an error
        self.state = WAITING
        self.note = ""


def plan(tabs):
    """what was picked, in the order it runs: one password for the root jobs, then the
    apps, nekozame's look in them, the tweaks, and last what asks more (in its own window)."""
    all_items = items(tabs)
    todo = [i for i in all_items if i.chosen and not i.installed and not i.always]
    tasks = []
    root_jobs, names = ["tailscale", "input-group"], ["Tailscale"]
    for i in todo:
        if i.root:
            root_jobs.append(i.root)
            names.append(i.name)
    for i in todo:
        ra = root_answers(i)
        if ra:
            job, values = ra
            tasks.append(Task(f"{i.name}: answers", fn=lambda log, j=job, v=values: write_root_answers(j, v, log),
                              quiet=True))
            root_jobs.append(job)
            names.append(f"{i.name} ({job})")
    music = music_conf(tabs)
    if music is not None:
        # the Music tab: its file first, then the layering with the other root jobs
        tasks.append(Task("Music production settings", fn=lambda log: write_music_conf(music, log), quiet=True))
        root_jobs.append("music")
        names.append("Music production")
    tasks.append(Task(", ".join(names), root=root_jobs, quiet=len(names) == 1))
    if under_niri() and os.path.exists("/etc/greetd/config.toml"):
        tasks.append(Task("Shortcuts", cmd="nekozame-keys", quiet=True))
    for i in todo:
        if i.id.startswith(("ui-", "code-", "display-keep")) or i.later or i.set or i.daw:
            continue
        if i.flatpak:
            cmd = f"flatpak install --system --noninteractive -y flathub {shlex.quote(i.flatpak)}"
        elif i.command:
            cmd = i.command
        elif i.root:
            cmd = None  # done above; only its after-step is left
        else:
            continue
        if i.after:
            cmd = f"{cmd} && {{ {i.after} ; true; }}" if cmd else i.after
        if cmd:
            tasks.append(Task(i.name, cmd=cmd, env=answers(i)))
    if music is not None:
        tasks.append(Task("Music production", cmd="nekozame-music-production apply"))
    # the defaults (browser, $EDITOR), once what they need is in
    for c in (c for t in tabs for c in t.categories if c.default_of):
        d = c.default
        if d and d.chosen and d.make_default and not sh_ok(d.is_default):
            tasks.append(Task(f"Default {c.default_of}: {d.name}", cmd=d.make_default))
    # the two font picks are one step
    ui = next((i for i in all_items if i.id.startswith("ui-") and i.chosen), None)
    code = next((i for i in all_items if i.id.startswith("code-") and i.chosen), None)
    if ui and code and not (ui.installed and code.installed):
        tasks.append(Task("Fonts", cmd=f"nekozame-fonts {ui.id[3:]} {code.id[5:]}"))
    tasks.append(Task("nekozame's look", cmd="nekozame-look", quiet=True))
    for i in todo:
        if i.later:
            tasks.append(Task(i.name, later=i.later, env=answers(i)))
    return tasks


MUSIC_CONF = os.path.join(os.environ.get("XDG_CONFIG_HOME", HOME + "/.config"), "nekozame",
                          "music-production.conf")


def music_conf(tabs):
    """the Music tab's picks as nekozame-music-production's settings, or None when
    nothing new was picked. What's on this computer already stays in."""
    all_items = items(tabs)
    daws = [i for i in all_items if i.daw]
    plugins = all_plugins(tabs)
    flat = next((i for i in all_items if i.id == "music-remove-flatpaks"), None)
    new = ([i for i in daws if i.chosen and not i.installed] + [p for p in plugins if p.chosen and not p.installed]
           + ([flat] if flat and flat.chosen and not flat.installed else []))
    if not new:
        return None
    conf = {"daws": " ".join(i.daw for i in daws if i.chosen),
            "plugins": " ".join(p.name for p in plugins if p.chosen),
            "remove_flatpaks": "yes" if flat and flat.chosen else "no"}
    renoise = next((i for i in daws if i.daw == "renoise" and i.chosen), None)
    if renoise:
        conf["renoise"] = answers(renoise).get("NEKOZAME_ANSWER_RENOISE", "")
    return conf


def write_music_conf(conf, log):
    log(f"$ write {MUSIC_CONF}")
    if DRY:
        log("\n".join(f"  {k}={v}" for k, v in conf.items()))
        return True
    os.makedirs(os.path.dirname(MUSIC_CONF), exist_ok=True)
    with open(MUSIC_CONF, "w") as f:
        f.writelines(f"{k}={v}\n" for k, v in conf.items() if "\n" not in v)
    return True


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
        env = dict(os.environ, NEKOZAME_SETUP="1", TERM="dumb", NO_COLOR="1", **task.env)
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


def open_in_terminal(cmd, env=None):
    """for what takes long or needs your password as it goes (the boxes): a terminal of its own."""
    if DRY:
        return
    for term in ("ghostty", "konsole", "kgx", "xterm"):
        if shutil.which(term):
            argv = [term, "-e", "bash", "-c", f"{cmd}; echo; read -r -p 'Press Enter to close ' _"]
            subprocess.Popen(argv, start_new_session=True, env=dict(os.environ, **(env or {})))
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

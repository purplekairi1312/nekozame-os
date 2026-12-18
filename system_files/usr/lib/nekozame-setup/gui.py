"""nekozame Setup, the window: Welcome, Apps, Extras, Setting up, All set.
GTK 4 and libadwaita, in nekozame's colours. The work itself is in core.py.

Copyright (C) 2026 purplekairi1312. GPL-3.0-or-later.
"""
import os
import subprocess
import sys
import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango  # noqa: E402

import core  # noqa: E402

APP_ID = "org.nekozame.Setup"
LOGO = core.ROOT + "/usr/share/icons/hicolor/256x256/apps/nekozame.png"
README = "https://git.softnoise.space/nekozame-os/"
BAZZITE_DOCS = "https://docs.bazzite.gg/"

CSS = """
@define-color accent_color #ffc0e5;
@define-color accent_bg_color #ffc0e5;
@define-color accent_fg_color #433a55;
@define-color window_bg_color #5a4f6e;
@define-color window_fg_color #ffffff;
@define-color view_bg_color #4f4562;
@define-color view_fg_color #ffffff;
@define-color headerbar_bg_color #4f4562;
@define-color headerbar_fg_color #e8def5;
@define-color card_bg_color #685c7f;
@define-color card_fg_color #ffffff;
@define-color popover_bg_color #4f4562;
@define-color dialog_bg_color #5a4f6e;
@define-color success_color #c8f7dc;
@define-color error_color #ffb3c8;
@define-color warning_color #fff1b0;

window.nekozame { background: #5a4f6e; }
.nekozame headerbar { min-height: 36px; box-shadow: none; }
.nekozame .page-title { font-size: 26px; font-weight: 700; color: #ffc0e5; }
.nekozame .welcome-title { font-size: 28px; font-weight: 700; }
.nekozame .soft { color: #e8def5; }
.nekozame .dim { color: #b3a7cb; }
.nekozame .panel { background: #4f4562; border-radius: 12px; }
.nekozame .bottom { border-top: 1px solid #ffc0e5; padding-top: 14px; }

/* category tabs */
.nekozame .tab { background: none; border-radius: 0; min-height: 44px; padding: 0 14px;
    border-bottom: 2px solid transparent; color: #e8def5; font-size: 15px; }
.nekozame .tab:checked { border-bottom-color: #ffc0e5; color: #ffffff; font-weight: 700; }
.nekozame .tabs { border-bottom: 1px solid #685c7f; }

/* app cards */
.nekozame .app { background: #685c7f; border-radius: 8px; padding: 12px 14px;
    border: 2px solid transparent; min-height: 60px; }
.nekozame .app:hover { background: #73668b; }
.nekozame .app:checked { border-color: #ffc0e5; }
.nekozame .app:disabled { opacity: 0.75; }
.nekozame .app .name { font-size: 16px; font-weight: 700; color: #ffffff; }
.nekozame .app .summary { font-size: 13px; font-weight: 400; color: #e8def5; }
.nekozame .tick { min-width: 20px; min-height: 20px; border-radius: 6px; border: 2px solid #b3a7cb;
    color: transparent; }
.nekozame .app:checked .tick { background: #ffc0e5; border-color: #ffc0e5; color: #433a55; }
.nekozame .badge { font-size: 11px; font-weight: 700; color: #433a55; background: #ffd4ee;
    border-radius: 99px; padding: 1px 8px; }
.nekozame .badge.done { background: #c8f7dc; }

.nekozame button.apply { background: #c8f7dc; color: #433a55; font-weight: 700; }
.nekozame button.apply:hover { background: #d8fbe7; }
.nekozame button.next { background: #ffc0e5; color: #433a55; font-weight: 700; }
.nekozame button.next:hover { background: #ffd4ee; }
.nekozame button.plain { border: 1px solid #8a76a8; background: #5a4f6e; color: #ffffff; }

.nekozame .log { font-family: monospace; font-size: 12px; background: #433a55; color: #e8def5;
    padding: 8px; }
.nekozame .ok-icon { color: #c8f7dc; }
.nekozame .fail-icon { color: #ffb3c8; }
.nekozame .wait-icon { color: #b3a7cb; }
"""


def label(text, *classes, wrap=True, xalign=0.0, markup=False):
    w = Gtk.Label(xalign=xalign)
    if markup:
        w.set_markup(text)
    else:
        w.set_text(text)
    w.set_wrap(wrap)
    if wrap:
        w.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
    for c in classes:
        w.add_css_class(c)
    return w


def button(text, *classes, icon=None):
    b = Gtk.Button()
    if icon:
        box = Gtk.Box(spacing=8)
        box.append(Gtk.Image.new_from_icon_name(icon))
        box.append(Gtk.Label(label=text))
        b.set_child(box)
    else:
        b.set_label(text)
    for c in classes:
        b.add_css_class(c)
    b.set_size_request(-1, 38)
    return b


def logo(size):
    if os.path.exists(LOGO):
        img = Gtk.Image.new_from_file(LOGO)
    else:
        img = Gtk.Image.new_from_icon_name("nekozame")
    img.set_pixel_size(size)
    return img


class AppCard(Gtk.ToggleButton):
    def __init__(self, app, changed):
        super().__init__()
        self.app = app
        self.add_css_class("app")
        self.set_hexpand(True)
        box = Gtk.Box(spacing=14)
        tick = Gtk.Image.new_from_icon_name("object-select-symbolic")
        tick.add_css_class("tick")
        tick.set_valign(Gtk.Align.CENTER)
        box.append(tick)
        if app.icon and os.path.exists(app.icon):
            icon = Gtk.Image.new_from_file(app.icon)
        else:
            icon = Gtk.Image.new_from_icon_name(app.id if Gtk.IconTheme.get_for_display(
                Gdk.Display.get_default()).has_icon(app.id) else "application-x-executable")
        icon.set_pixel_size(44)
        box.append(icon)
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
        top = Gtk.Box(spacing=8)
        top.append(label(app.name, "name", wrap=False))
        if app.installed:
            b = label("Installed", "badge", "done", wrap=False)
            b.set_valign(Gtk.Align.CENTER)
            top.append(b)
        elif app.pick:
            b = label("nekozame's pick", "badge", wrap=False)
            b.set_valign(Gtk.Align.CENTER)
            top.append(b)
        text.append(top)
        s = label(app.summary, "summary")
        s.set_lines(2)
        s.set_ellipsize(Pango.EllipsizeMode.END)
        text.append(s)
        box.append(text)
        self.set_child(box)
        self.set_active(app.chosen or app.installed)
        self.set_sensitive(not app.installed)
        self.update_property([Gtk.AccessibleProperty.LABEL], [f"{app.name}: {app.summary}"])
        self.connect("toggled", self.on_toggle, changed)

    def on_toggle(self, _b, changed):
        self.app.chosen = self.get_active()
        changed()


class Setup(Adw.ApplicationWindow):
    def __init__(self, app, first_run):
        super().__init__(application=app, title="nekozame Setup")
        self.first_run = first_run
        self.add_css_class("nekozame")
        self.set_default_size(1100, 760)
        self.cats, self.extras = core.load()
        self.tasks = []
        self.running = False

        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.add_named(self.welcome_page(), "welcome")
        self.stack.add_named(self.apps_page(), "apps")
        self.stack.add_named(self.extras_page(), "extras")
        tv = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.set_title_widget(label("nekozame Setup", "soft", wrap=False, xalign=0.5))
        tv.add_top_bar(header)
        tv.set_content(self.stack)
        self.set_content(tv)
        self.connect("close-request", self.on_close)
        # for trying it out: open on a page (apps, extras, or progress, which starts at once)
        page = os.environ.get("NEKOZAME_SETUP_PAGE")
        if page == "progress":
            GLib.idle_add(self.start)
        elif page:
            self.stack.set_visible_child_name(page)

    # --- pages ---------------------------------------------------------------------

    def bottom_bar(self, left, right, info=None):
        bar = Gtk.Box(spacing=10, margin_top=6)
        bar.add_css_class("bottom")
        for w in left:
            bar.append(w)
        spacer = Gtk.Box(hexpand=True)
        if info:
            bar.append(info)
            info.set_hexpand(True)
        else:
            bar.append(spacer)
        for w in right:
            bar.append(w)
        return bar

    def page(self, title, subtitle, body, bar):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                      margin_top=18, margin_bottom=22, margin_start=32, margin_end=32)
        box.append(label(title, "page-title", xalign=0.5))
        if subtitle:
            box.append(label(subtitle, "soft", xalign=0.5))
        body.set_vexpand(True)
        box.append(body)
        if bar:
            box.append(bar)
        return box

    def welcome_page(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16, valign=Gtk.Align.CENTER,
                      halign=Gtk.Align.CENTER, vexpand=True, margin_start=60, margin_end=60)
        box.append(logo(128))
        box.append(label("Welcome to nekozame os", "welcome-title", xalign=0.5))
        box.append(label("A few clicks to pick your apps and extras. Everything else, like the look, "
                         "the shortcuts and your screens, is set for you.", "soft", xalign=0.5))
        box.append(label("You need an internet connection for the apps.", "dim", xalign=0.5))
        box.set_size_request(560, -1)
        later = button("Not now", "plain")
        later.connect("clicked", lambda *_: self.skip_all())
        nxt = button("Next", "next")
        nxt.connect("clicked", lambda *_: self.go("apps"))
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_bottom=22, margin_start=32,
                        margin_end=32)
        outer.append(box)
        outer.append(self.bottom_bar([], [later, nxt]))
        return outer

    def apps_page(self):
        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        panel.add_css_class("panel")
        tabs = Gtk.Box(spacing=4, margin_start=20, margin_end=20, margin_top=6)
        tabs.add_css_class("tabs")
        views = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE)
        first = None
        for name, apps in self.cats:
            grid = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=3,
                               min_children_per_line=1, column_spacing=14, row_spacing=14,
                               homogeneous=True, valign=Gtk.Align.START)
            for a in apps:
                grid.append(AppCard(a, self.update_summary))
            scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_start=20, margin_end=20,
                            margin_top=18, margin_bottom=18)
            inner.append(grid)
            scroll.set_child(inner)
            views.add_named(scroll, name)
            t = Gtk.ToggleButton(label=name)
            t.add_css_class("tab")
            if first:
                t.set_group(first)
            else:
                first = t
                t.set_active(True)
            t.connect("toggled", lambda b, n=name: b.get_active() and views.set_visible_child_name(n))
            tabs.append(t)
        panel.append(tabs)
        panel.append(views)

        back = button("Back", "plain", icon="go-previous-symbolic")
        back.connect("clicked", lambda *_: self.go("welcome", back=True))
        bazaar = Gtk.LinkButton(label="More apps in Bazaar")
        bazaar.connect("activate-link", self.open_bazaar)
        nxt = button("Next", "next")
        nxt.connect("clicked", lambda *_: self.go("extras"))
        self.apps_info = label("", "soft", wrap=False)
        bar = self.bottom_bar([back, bazaar], [nxt], self.apps_info)
        self.update_summary()
        return self.page("Apps", "Pick the ones you want. Bazaar has many more, any time.", panel, bar)

    def extras_page(self):
        group = Adw.PreferencesGroup()
        for e in self.extras:
            row = Adw.SwitchRow(title=e.name, subtitle=e.summary)
            if e.done:
                row.set_active(True)
                row.set_sensitive(False)
                row.set_subtitle(e.summary + ". Already set up")
            elif e.runs == "later":
                row.set_subtitle(e.summary + ". Asks a few things in its own window")
            row.connect("notify::active", self.on_extra, e)
            group.add(row)
        clamp = Adw.Clamp(maximum_size=720)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.append(group)
        box.append(label("Tailscale, the look, the shortcuts, your screens and Doom Emacs are set up "
                         "for everyone.", "dim", xalign=0.5))
        clamp.set_child(box)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.set_child(clamp)

        back = button("Back", "plain", icon="go-previous-symbolic")
        back.connect("clicked", lambda *_: self.go("apps", back=True))
        go = button("Set up", "apply", icon="object-select-symbolic")
        go.connect("clicked", lambda *_: self.start())
        self.extras_info = label("", "soft", wrap=False)
        self.update_summary()
        return self.page("Extras", "Each one is off unless you turn it on.", scroll,
                         self.bottom_bar([back], [go], self.extras_info))

    def progress_page(self):
        self.rows = {}
        lst = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, valign=Gtk.Align.START)
        lst.add_css_class("boxed-list")
        for t in self.tasks:
            row = Adw.ActionRow(title=t.name)
            status = Gtk.Stack()
            sp = Gtk.Spinner(spinning=True)
            status.add_named(sp, core.RUNNING)
            for state, icon, css in ((core.WAITING, "content-loading-symbolic", "wait-icon"),
                                     (core.OK, "object-select-symbolic", "ok-icon"),
                                     (core.FAILED, "dialog-warning-symbolic", "fail-icon")):
                img = Gtk.Image.new_from_icon_name(icon)
                img.add_css_class(css)
                status.add_named(img, state)
            status.set_visible_child_name(core.WAITING)
            row.add_prefix(status)
            lst.append(row)
            self.rows[t] = (row, status)

        self.buffer = Gtk.TextBuffer()
        view = Gtk.TextView(buffer=self.buffer, editable=False, monospace=True,
                            wrap_mode=Gtk.WrapMode.WORD_CHAR, cursor_visible=False)
        view.add_css_class("log")
        self.log_scroll = Gtk.ScrolledWindow(min_content_height=180, vexpand=True)
        self.log_scroll.set_child(view)
        details = Gtk.Expander(label="Show details")
        details.set_child(self.log_scroll)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
        clamp = Adw.Clamp(maximum_size=720)
        clamp.set_child(lst)
        scroll.set_child(clamp)
        box.append(scroll)
        box.append(details)
        self.progress_info = label("You can use your computer meanwhile.", "soft", wrap=False)
        return self.page("Setting up", None, box, self.bottom_bar([], [], self.progress_info))

    def done_page(self):
        failed = core.failed(self.tasks)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, valign=Gtk.Align.CENTER,
                      halign=Gtk.Align.CENTER, vexpand=True)
        box.set_size_request(560, -1)
        box.append(logo(112))
        if failed:
            box.append(label("Almost done", "welcome-title", xalign=0.5))
            names = ", ".join(t.name for t in failed)
            box.append(label(f"These didn't work: {names}. The details are in "
                             f"~/.local/state/nekozame/setup.log. Open nekozame Setup again to "
                             f"try once more.", "soft", xalign=0.5))
        else:
            box.append(label("All set", "welcome-title", xalign=0.5))
            box.append(label("Your computer is ready. Log out and back in once, so the shortcuts "
                             "work everywhere.", "soft", xalign=0.5))

        todo = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        todo.add_css_class("boxed-list")
        n = 0
        for t in core.later(self.tasks):
            row = Adw.ActionRow(title=t.name, subtitle="Asks a few things in a window of its own")
            b = button("Open", "next")
            b.set_valign(Gtk.Align.CENTER)
            b.connect("clicked", lambda _b, c=t.later: core.open_in_terminal(c))
            row.add_suffix(b)
            todo.append(row)
            n += 1
        if core.DRY or not core.tailscale_logged_in():
            row = Adw.ActionRow(title="Tailscale",
                                subtitle="Log in to reach your other devices from anywhere")
            b = button("Log in", "next")
            b.set_valign(Gtk.Align.CENTER)
            b.connect("clicked", self.tailscale_login)
            row.add_suffix(b)
            todo.append(row)
            n += 1
        if n:
            box.append(todo)

        links = Gtk.Box(spacing=18, halign=Gtk.Align.CENTER)
        links.append(Gtk.LinkButton(uri=README, label="About nekozame os"))
        links.append(Gtk.LinkButton(uri=BAZZITE_DOCS, label="Bazzite's guides"))
        box.append(links)

        finish = button("Close", "next")
        finish.connect("clicked", lambda *_: self.close())
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_bottom=22, margin_start=32,
                        margin_end=32)
        outer.append(box)
        outer.append(self.bottom_bar([], [finish]))
        return outer

    # --- what happens ----------------------------------------------------------------

    def go(self, name, back=False):
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_RIGHT if back
                                       else Gtk.StackTransitionType.SLIDE_LEFT)
        self.stack.set_visible_child_name(name)

    def counts(self):
        apps = sum(1 for _, a in self.cats for x in a if x.chosen and not x.installed)
        extras = sum(1 for e in self.extras if e.chosen and not e.done)
        return apps, extras

    def update_summary(self):
        apps, extras = self.counts()
        a = f"{apps} app" + ("" if apps == 1 else "s")
        e = f"{extras} extra" + ("" if extras == 1 else "s")
        if getattr(self, "apps_info", None):
            self.apps_info.set_text(f"{a} picked")
        if getattr(self, "extras_info", None):
            self.extras_info.set_text(f"Ready: {a}, {e}")

    def on_extra(self, row, _p, e):
        if not e.done:
            e.chosen = row.get_active()
        self.update_summary()

    def open_bazaar(self, *_):
        for cmd in (["bazaar"], ["flatpak", "run", "io.github.kolunmi.Bazaar"]):
            try:
                subprocess.Popen(cmd, start_new_session=True)
                break
            except OSError:
                continue
        return True

    def skip_all(self):
        core.mark_done()
        self.close()

    def start(self):
        self.tasks = core.plan(self.cats, self.extras)
        self.stack.add_named(self.progress_page(), "progress")
        self.go("progress")
        self.running = True
        runner = core.Runner(
            self.tasks,
            on_change=lambda t: GLib.idle_add(self.task_changed, t),
            on_line=lambda s: GLib.idle_add(self.add_line, s),
            on_done=lambda: GLib.idle_add(self.finished))
        runner.start()

    def task_changed(self, t):
        row, status = self.rows[t]
        status.set_visible_child_name(t.state)
        row.set_subtitle(t.note or "")
        if t.state == core.FAILED and t.quiet:
            row.set_subtitle("Skipped for now: " + (t.note or "see the details"))
        return False

    def add_line(self, text):
        self.buffer.insert(self.buffer.get_end_iter(), text + "\n")
        adj = self.log_scroll.get_vadjustment()
        adj.set_value(adj.get_upper())
        return False

    def finished(self):
        self.running = False
        core.mark_done()
        self.stack.add_named(self.done_page(), "done")
        self.go("done")
        return False

    def tailscale_login(self, b):
        b.set_sensitive(False)

        def opened(url):
            if url:
                Gtk.UriLauncher.new(url).launch(self, None, None, None)
                b.set_label("Opened in your browser")
            else:
                b.set_label("Didn't start: try again later")
                b.set_sensitive(True)
            return False

        def work():
            url = core.tailscale_login_url()
            GLib.idle_add(opened, url)
        threading.Thread(target=work, daemon=True).start()

    def on_close(self, *_):
        if self.running:
            d = Adw.AlertDialog(heading="Still setting up",
                                body="Closing now leaves the rest undone. Open nekozame Setup "
                                     "again later to finish.")
            d.add_response("stay", "Keep going")
            d.add_response("close", "Close")
            d.set_response_appearance("close", Adw.ResponseAppearance.DESTRUCTIVE)
            d.connect("response", lambda _d, r: r == "close" and self.force_close())
            d.present(self)
            return True
        # closed before the end: it opens again on the next login (Not now stops that)
        return False

    def force_close(self):
        self.running = False
        self.close()


def main(first_run=False):
    app = Adw.Application(application_id=APP_ID)

    def activate(a):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        css = Gtk.CssProvider()
        css.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        w = a.get_active_window() or Setup(a, first_run)
        w.present()

    app.connect("activate", activate)
    return app.run([sys.argv[0]])

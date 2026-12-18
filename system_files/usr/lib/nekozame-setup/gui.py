"""nekozame Setup Assistant, the window version. Laid out the way Garuda Linux does its
first boot: a small dialog (logo, heading, a few lines, a button on each side) that
welcomes you, then the software page (checkbox lists in three columns under headings,
like Garuda Toolbox) with the install's output sliding up from the bottom, then the
dialog again to say it's done. In nekozame's colours. The work itself is in core.py.

Copyright (C) 2026 purplekairi1312. GPL-3.0-or-later.
"""
import os
import subprocess
import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango  # noqa: E402

import core  # noqa: E402

APP_ID = "org.nekozame.Setup"
TITLE = "nekozame Setup Assistant"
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
@define-color dialog_bg_color #5a4f6e;
@define-color popover_bg_color #4f4562;

window.nekozame { background: #5a4f6e; }
.nekozame undershoot.top, .nekozame undershoot.bottom { background: none; box-shadow: none; }
.nekozame headerbar { min-height: 34px; box-shadow: none; }
.nekozame .wtitle { font-size: 13px; font-weight: 600; color: #e8def5; }

/* the dialog */
.nekozame .dlg-title { font-size: 26px; font-weight: 700; }
.nekozame .dlg-text { font-size: 14px; color: #ffffff; }
.nekozame .dlg-link { font-size: 14px; }
.nekozame .dlg-link label { color: #b8e4ff; }
.nekozame button.left, .nekozame button.right { border-radius: 6px; min-height: 34px; padding: 0 14px;
    background: #685c7f; color: #ffffff; border: 1px solid #8a76a8; }
.nekozame button.left:hover, .nekozame button.right:hover { background: #73668b; }
.nekozame button.right image { color: #c8f7dc; }
.nekozame button.left image { color: #b8e4ff; }

/* the software page */
.nekozame .page-title { font-size: 22px; font-weight: 700; color: #ffc0e5; }
.nekozame .page-sub { font-size: 14px; color: #e8def5; }
.nekozame .group { font-size: 15px; font-weight: 700; color: #ffffff; }
.nekozame .about { font-size: 13px; color: #d9cdeb; }
.nekozame stackswitcher.tabs button { border-radius: 6px; padding: 4px 18px; font-weight: 600;
    background: #4f4562; color: #e8def5; border: 1px solid #685c7f; }
.nekozame stackswitcher.tabs button:checked { background: #ffc0e5; color: #433a55; border-color: #ffc0e5; }
.nekozame dropdown.menu > button { border-radius: 6px; min-height: 30px; padding: 0 10px;
    background: #4f4562; color: #ffffff; border: 1px solid #8a76a8; }
.nekozame checkbutton { font-size: 13px; color: #ffffff; }
.nekozame checkbutton check { border-radius: 4px; background: #4f4562; border: 1px solid #b3a7cb; }
.nekozame checkbutton check:checked { background: #e3ccff; border-color: #e3ccff; color: #433a55; }
.nekozame checkbutton:disabled { opacity: 0.75; }
.nekozame .bottombar { background: #4f4562; border-top: 1px solid #685c7f; padding: 10px 20px; }
.nekozame .bottom-text { font-size: 13px; color: #e8def5; }
.nekozame button.apply { border-radius: 6px; min-height: 34px; padding: 0 16px; font-weight: 600;
    background: #c8f7dc; color: #433a55; }
.nekozame button.apply:disabled { background: #8a76a8; color: #e8def5; }
.nekozame button.plain { border-radius: 6px; min-height: 34px; padding: 0 14px;
    background: #685c7f; color: #ffffff; border: 1px solid #8a76a8; }

/* the questions under a ticked item, and the plugin list */
.nekozame .opts { background: #4f4562; border: 1px solid #685c7f; border-radius: 8px; padding: 12px 16px; }
.nekozame .opts-title { font-size: 13px; font-weight: 700; color: #ffc0e5; }
.nekozame .opt-name { font-size: 13px; color: #e8def5; }
.nekozame entry { border-radius: 6px; background: #433a55; color: #ffffff; border: 1px solid #8a76a8; min-height: 30px; }
.nekozame list.plugins { background: #4f4562; border-radius: 8px; }
.nekozame list.plugins row { padding: 3px 10px; border-bottom: 1px solid #5a4f6e; }
.nekozame .pl-meta { font-size: 11px; color: #b3a7cb; }
.nekozame .pl-sum { font-size: 12px; color: #d9cdeb; }
.nekozame .pl-count { font-size: 13px; color: #c8f7dc; font-weight: 600; }

/* the output, sliding up from the bottom */
.nekozame .console { background: #433a55; border-top: 2px solid #ffc0e5; }
.nekozame .console-head { padding: 8px 16px; border-bottom: 1px solid #5a4f6e; }
.nekozame .console-title { font-size: 13px; font-weight: 600; }
.nekozame .console-count { font-size: 12px; color: #e8def5; }
.nekozame textview.log, .nekozame textview.log text { background: #433a55; color: #ffd9ef;
    font-family: "JetBrains Mono", monospace; font-size: 12px; }
"""


def label(text, *classes, wrap=True, xalign=0.0):
    w = Gtk.Label(label=text, xalign=xalign, wrap=wrap)
    if wrap:
        w.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        if xalign == 0.5:
            w.set_justify(Gtk.Justification.CENTER)
    for c in classes:
        w.add_css_class(c)
    return w


def button(text, css, icon=None):
    b = Gtk.Button(valign=Gtk.Align.CENTER)
    box = Gtk.Box(spacing=6, halign=Gtk.Align.CENTER)
    if icon:
        box.append(Gtk.Image.new_from_icon_name(icon))
    box.append(Gtk.Label(label=text))
    b.set_child(box)
    b.add_css_class(css)
    return b


def logo(size):
    img = Gtk.Image.new_from_file(LOGO) if os.path.exists(LOGO) else Gtk.Image.new_from_icon_name("nekozame")
    img.set_pixel_size(size)
    return img


def open_uri(uri):
    try:
        subprocess.Popen(["xdg-open", uri], start_new_session=True)
    except OSError:
        pass


def frame(win, content, bottom=None):
    tv = Adw.ToolbarView()
    header = Adw.HeaderBar()
    header.set_title_widget(label(TITLE, "wtitle", wrap=False, xalign=0.5))
    tv.add_top_bar(header)
    tv.set_content(content)
    if bottom:
        tv.add_bottom_bar(bottom)
        tv.set_bottom_bar_style(Adw.ToolbarStyle.FLAT)
    win.set_content(tv)


# --- the dialog ------------------------------------------------------------------------

class Dialog(Adw.ApplicationWindow):
    """one small window that changes what it says, like Garuda's setup assistant."""

    def __init__(self, app):
        super().__init__(application=app, title=TITLE)
        self.add_css_class("nekozame")
        self.set_default_size(720, 440)
        self.set_resizable(False)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        frame(self, self.body)
        self.software = None
        self.connect("close-request", self.on_close)

    def show_state(self, title, lines, links, left, right):
        """left, right: (text, icon, action) or None."""
        child = self.body.get_first_child()
        while child:
            nxt = child.get_next_sibling()
            self.body.remove(child)
            child = nxt
        mid = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, valign=Gtk.Align.CENTER,
                      vexpand=True, margin_start=40, margin_end=40)
        lg = logo(96)
        lg.set_margin_bottom(6)
        mid.append(lg)
        mid.append(label(title, "dlg-title", xalign=0.5))
        for text in lines:
            t = label(text, "dlg-text", xalign=0.5)
            t.set_use_markup(True)
            mid.append(t)
        if links:
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_top=6)
            for text, uri in links:
                lb = Gtk.LinkButton(uri=uri, label=text, halign=Gtk.Align.CENTER)
                lb.add_css_class("dlg-link")
                box.append(lb)
            mid.append(box)
        self.body.append(mid)
        bar = Gtk.Box(spacing=8, margin_start=14, margin_end=14, margin_bottom=14)
        if left:
            b = button(left[0], "left", left[1])
            b.connect("clicked", lambda *_: left[2]())
            bar.append(b)
        bar.append(Gtk.Box(hexpand=True))
        if right:
            b = button(right[0], "right", right[1])
            b.connect("clicked", lambda *_: right[2]())
            bar.append(b)
            self.set_default_widget(b)
        self.body.append(bar)

    def welcome(self):
        self.state = "welcome"
        self.show_state(
            "Welcome to nekozame os!",
            ["This interactive assistant will help you set up your system to your wishes.",
             "Next, pick your apps, music, games, containers and tweaks.\n"
             "Make sure you have a working internet connection before you continue."],
            None,
            ("Cancel", "window-close-symbolic", self.before_you_go),
            ("OK", "object-select-symbolic", self.open_software))

    def before_you_go(self):
        self.state = "quit"
        self.show_state(
            "Before you go",
            ["Nothing was changed yet: no apps, no containers, and nekozame's look, shortcuts, fonts and screen settings are still to do.",
             "You can open the setup assistant again any time from the app menu: nekozame Setup."],
            [("nekozame os README", README), ("Bazzite documentation", BAZZITE_DOCS)],
            ("Back", "edit-undo-symbolic", self.welcome),
            ("OK", "object-select-symbolic", self.quit_for_now))

    def all_set(self, tasks):
        self.state = "done"
        failed = core.failed(tasks)
        if failed:
            title = "Not everything worked"
            lines = ["These didn't work: <b>" + GLib.markup_escape_text(", ".join(t.name for t in failed))
                     + "</b>.",
                     "The details are in ~/.local/state/nekozame/setup.log.\n"
                     "Open nekozame Setup from the app menu to try again."]
        else:
            title = "All set"
            lines = ["Your system is set up and ready to go!",
                     "A restart is recommended, so the shortcuts work everywhere."]
        later = core.later(tasks)
        if later:
            lines.append("<b>" + GLib.markup_escape_text(", ".join(t.name for t in later)) +
                         "</b> opens next in its own window, because it asks a few things.")
        self.show_state(title, lines,
                        [("nekozame os README", README), ("Bazzite documentation", BAZZITE_DOCS)],
                        None,
                        ("OK", "object-select-symbolic", lambda: self.finish(later)))
        self.present()

    def open_software(self):
        self.set_visible(False)
        if not self.software:
            self.software = Software(self.get_application(), self)
        self.software.present()

    def quit_for_now(self):
        core.mark_done()
        self.destroy()

    def finish(self, later):
        for t in later:
            core.open_in_terminal(t.later, t.env)
        self.destroy()

    def on_close(self, *_):
        if self.state == "welcome":
            self.before_you_go()
            return True
        return False


# --- the software page -------------------------------------------------------------------

class Software(Adw.ApplicationWindow):
    def __init__(self, app, dialog):
        super().__init__(application=app, title=TITLE)
        self.dialog = dialog
        self.add_css_class("nekozame")
        self.set_default_size(1200, 800)
        self.tabs = core.load()
        for i in core.items(self.tabs):  # trying it out: NEKOZAME_SETUP_TICK=id,id ticks those
            if i.id in os.environ.get("NEKOZAME_SETUP_TICK", "").split(","):
                i.chosen = True
                if i.set:
                    core.apply_set(i, core.all_plugins(self.tabs), True)
        for pair in os.environ.get("NEKOZAME_SETUP_ANSWERS", "").split(","):  # and answers: id=value
            for o in (o for i in core.items(self.tabs) for o in i.options):
                if pair.startswith(o.id + "="):
                    o.value = pair.split("=", 1)[1]
        self.tasks = []
        self.running = False
        self.defaults = []  # (category, the box its default menu sits in)
        self.option_boxes = {}  # item id: its questions' revealer
        self.plugin_checks = []  # (plugin, its check button)
        self.plugin_count = None

        # the tabs, as buttons along the top (Garuda Toolbox's way)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, vexpand=True)
        for tab in self.tabs:
            self.stack.add_titled(self.tab_page(tab), tab.name, tab.name)
        switcher = Gtk.StackSwitcher(stack=self.stack, halign=Gtk.Align.CENTER, margin_top=10)
        switcher.add_css_class("tabs")

        # the bottom bar: how many, Apply
        bottom = Gtk.Box(spacing=10)
        bottom.add_css_class("bottombar")
        self.summary = label("", "bottom-text", wrap=False)
        self.summary.set_hexpand(True)
        bottom.append(self.summary)
        self.apply_btn = button("Apply", "apply", "object-select-symbolic")
        self.apply_btn.connect("clicked", lambda *_: self.apply())
        bottom.append(self.apply_btn)

        # the output, hidden until Apply
        console = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        console.add_css_class("console")
        chead = Gtk.Box(spacing=10)
        chead.add_css_class("console-head")
        self.spinner = Gtk.Spinner()
        chead.append(self.spinner)
        self.console_title = label("Installing and setting up", "console-title", wrap=False)
        self.console_title.set_hexpand(True)
        chead.append(self.console_title)
        self.count = label("", "console-count", wrap=False)
        chead.append(self.count)
        console.append(chead)
        self.buffer = Gtk.TextBuffer()
        view = Gtk.TextView(buffer=self.buffer, editable=False, monospace=True, cursor_visible=False,
                            wrap_mode=Gtk.WrapMode.NONE, top_margin=10, left_margin=16, right_margin=16)
        view.add_css_class("log")
        self.log_scroll = Gtk.ScrolledWindow(min_content_height=300)
        self.log_scroll.set_child(view)
        console.append(self.log_scroll)
        self.revealer = Gtk.Revealer(transition_type=Gtk.RevealerTransitionType.SLIDE_UP,
                                     transition_duration=250)
        self.revealer.set_child(console)
        self.revealer.set_visible(False)  # until Apply: hidden, not even its border shows

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.append(switcher)
        box.append(self.stack)
        box.append(self.revealer)
        frame(self, box, bottom)
        self.update_summary()
        self.connect("close-request", self.on_close)

    def tab_page(self, tab):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, margin_top=16,
                       margin_bottom=22, margin_start=28, margin_end=28)
        if tab.about:
            page.append(label(tab.about, "page-sub", xalign=0.5))
        for cat in tab.categories:
            head = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, margin_top=6)
            head.append(label(cat.name, "group", wrap=False))
            if cat.about:
                head.append(label(cat.about, "about"))
            page.append(head)
            if cat.kind == "plugins":
                page.append(self.plugins_view(cat))
                continue
            if cat.choice:
                # a setting: a menu of its items
                page.append(self.menu(cat.items, next(i for i in cat.items if i.chosen),
                                      lambda it, cat=cat: [setattr(i, "chosen", i is it) for i in cat.items]))
                continue
            grid = Gtk.Grid(column_spacing=24, row_spacing=6, column_homogeneous=True)
            per = max(1, (len(cat.items) + 2) // 3)
            for i, it in enumerate(cat.items):
                grid.attach(self.check(it, cat), i // per, i % per, 1, 1)
            for col in range((len(cat.items) + per - 1) // per, 3):  # always three columns
                grid.attach(Gtk.Box(), col, 0, 1, 1)
            page.append(grid)
            if cat.default_of:
                # the ticked ones can be the default: a menu of just those
                row = Gtk.Box(spacing=10, margin_top=2)
                row.append(label(f"Default {cat.default_of}:", "about", wrap=False))
                holder = Gtk.Box()
                row.append(holder)
                page.append(row)
                self.defaults.append((cat, holder))
                self.fill_default(cat, holder)
            # the questions of the ticked ones, under the ticks
            for it in cat.items:
                if it.options and not it.installed:
                    page.append(self.options_box(it, titled=len(cat.items) > 1))
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
        scroll.set_child(page)
        return scroll

    def check(self, item, cat):
        c = Gtk.CheckButton(label=item.name, active=item.chosen)
        tip = item.summary
        if item.always:
            c.set_sensitive(False)
            tip += " (always on in nekozame os)"
        elif item.installed:
            c.set_sensitive(False)
            tip += " (already on this computer)"
        c.set_tooltip_text(tip)
        c.connect("toggled", lambda b: self.toggled(item, cat, b.get_active()))
        return c

    def toggled(self, item, cat, on):
        item.chosen = on
        if item.id in self.option_boxes:
            rev = self.option_boxes[item.id]
            if on:
                rev.set_visible(True)
            rev.set_reveal_child(on)
            if not on:
                GLib.timeout_add(260, lambda: rev.set_visible(rev.get_reveal_child()) or False)
        if item.set:
            core.apply_set(item, core.all_plugins(self.tabs), on)
            for p, c in self.plugin_checks:
                if c.get_active() != p.chosen:
                    c.set_active(p.chosen)
            self.count_plugins()
        if cat.default_of:
            for c, holder in self.defaults:
                if c is cat:
                    self.fill_default(cat, holder)
        self.update_summary()

    def menu(self, items, current, on_pick):
        names = [i.name for i in items]
        dd = Gtk.DropDown.new_from_strings(names)
        dd.add_css_class("menu")
        dd.set_halign(Gtk.Align.START)
        if current in items:
            dd.set_selected(items.index(current))
        dd.connect("notify::selected", lambda d, _p: on_pick(items[d.get_selected()])
                   if d.get_selected() < len(items) else None)
        return dd

    def fill_default(self, cat, holder):
        """the default menu lists only what's ticked (or already there)."""
        child = holder.get_first_child()
        if child:
            holder.remove(child)
        ticked = [i for i in cat.items if i.chosen]
        if not ticked:
            cat.default = None
            holder.append(label("tick one above", "about", wrap=False))
            return
        if cat.default not in ticked:
            cat.default = ticked[0]
        holder.append(self.menu(ticked, cat.default, lambda it, cat=cat: setattr(cat, "default", it)))

    # --- the questions under an item ---

    def options_box(self, item, titled=True):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.add_css_class("opts")
        if titled:
            box.append(label(item.name, "opts-title", wrap=False))
        rows = []
        for o in item.options:
            row = Gtk.Box(spacing=12)
            name = label(o.name, "opt-name", wrap=False)
            name.set_size_request(220, -1)
            name.set_valign(Gtk.Align.START)
            name.set_margin_top(6)
            row.append(name)
            row.append(self.option_widget(item, o, lambda: refresh()))
            if o.summary:
                row.set_tooltip_text(o.summary)
            box.append(row)
            rows.append((o, row))

        def refresh():
            for o, row in rows:
                row.set_visible(o.shown(item))
        refresh()
        rev = Gtk.Revealer(transition_type=Gtk.RevealerTransitionType.SLIDE_DOWN, reveal_child=item.chosen,
                           visible=item.chosen)  # hidden, it takes no room
        rev.set_child(box)
        self.option_boxes[item.id] = rev
        return rev

    def option_widget(self, item, o, changed):
        def set_(v):
            o.value = v
            changed()
        if o.kind == "menu":
            ids = [v for v, _ in o.values]
            dd = Gtk.DropDown.new_from_strings([n for _, n in o.values])
            dd.add_css_class("menu")
            if o.value in ids:
                dd.set_selected(ids.index(o.value))
            dd.connect("notify::selected", lambda d, _p: set_(ids[d.get_selected()]))
            return dd
        if o.kind == "ticks":
            flow = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=6,
                               column_spacing=12, row_spacing=4, hexpand=True)
            for vid, vname in o.values:
                c = Gtk.CheckButton(label=vname, active=vid in o.value)

                def tick(b, vid=vid):
                    v = [x for x in o.value if x != vid] + ([vid] if b.get_active() else [])
                    set_(v)
                c.connect("toggled", tick)
                flow.append(c)
            return flow
        if o.kind == "yesno":
            c = Gtk.CheckButton(active=o.value == "yes")
            c.connect("toggled", lambda b: set_("yes" if b.get_active() else "no"))
            return c
        entry = Gtk.Entry(text=str(o.value), hexpand=True, placeholder_text=o.summary)
        entry.set_size_request(380, -1)
        if o.kind == "password":
            entry.set_visibility(False)
            entry.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        entry.connect("changed", lambda e: set_(e.get_text()))
        if o.kind not in ("file", "folder"):
            return entry
        row = Gtk.Box(spacing=8, hexpand=True)
        row.append(entry)
        b = button("Choose…", "plain", "document-open-symbolic")

        def chosen(dlg, res):
            try:
                f = dlg.select_folder_finish(res) if o.kind == "folder" else dlg.open_finish(res)
            except GLib.Error:
                return
            if f and f.get_path():
                entry.set_text(f.get_path())

        def pick(*_):
            dlg = Gtk.FileDialog(title=o.name)
            if o.kind == "folder":
                dlg.select_folder(self, None, chosen)
            else:
                dlg.open(self, None, chosen)
        b.connect("clicked", pick)
        row.append(b)
        return row

    # --- the music checklist ---

    def plugins_view(self, cat):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        top = Gtk.Box(spacing=10)
        search = Gtk.SearchEntry(placeholder_text="Search: synth, reverb, guitar, drum, tape…", hexpand=True)
        top.append(search)
        groups = sorted({p.group for p in cat.plugins} - {"Other"}) + ["Other"]
        names = ["All groups"] + groups
        gdd = Gtk.DropDown.new_from_strings(names)
        gdd.add_css_class("menu")
        top.append(gdd)
        only = Gtk.CheckButton(label="Only ticked")
        top.append(only)
        self.plugin_count = label("", "pl-count", wrap=False)
        top.append(self.plugin_count)
        box.append(top)

        lst = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        lst.add_css_class("plugins")
        for p in cat.plugins:
            row = Gtk.Box(spacing=12)
            c = Gtk.CheckButton(label=p.name, active=p.chosen)
            c.set_size_request(260, -1)
            if p.installed:
                c.set_sensitive(False)
                c.set_tooltip_text("Already on this computer")
            c.connect("toggled", lambda b, p=p: (setattr(p, "chosen", b.get_active()), self.count_plugins()))
            row.append(c)
            meta = label(f"{p.group} · {p.formats.replace(',', ' ')}", "pl-meta", wrap=False)
            meta.set_size_request(260, -1)
            row.append(meta)
            sm = label(p.summary.replace(";", ","), "pl-sum", wrap=False)
            sm.set_ellipsize(Pango.EllipsizeMode.END)
            sm.set_hexpand(True)
            row.append(sm)
            lst.append(row)
            self.plugin_checks.append((p, c))

        def keep(r):
            p, _c = self.plugin_checks[r.get_index()]
            q = search.get_text().strip().lower()
            g = gdd.get_selected()
            return ((not q or q in f"{p.name} {p.summary} {p.group}".lower())
                    and (g == 0 or p.group == names[g]) and (not only.get_active() or p.chosen))
        lst.set_filter_func(keep)
        search.connect("search-changed", lambda *_: lst.invalidate_filter())
        gdd.connect("notify::selected", lambda *_: lst.invalidate_filter())
        only.connect("toggled", lambda *_: lst.invalidate_filter())
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, min_content_height=380,
                                    max_content_height=380, propagate_natural_height=True)
        scroll.set_child(lst)
        box.append(scroll)
        self.count_plugins()
        return box

    def count_plugins(self):
        if self.plugin_count:
            ps = [p for p, _ in self.plugin_checks]
            new = sum(1 for p in ps if p.chosen and not p.installed)
            have = sum(1 for p in ps if p.installed)
            self.plugin_count.set_text(f"{new} new" + (f", {have} on this computer" if have else ""))
        self.update_summary()

    def update_summary(self):
        if not hasattr(self, "summary"):
            return  # still building the tabs
        n = sum(1 for i in core.items(self.tabs) if i.chosen and not i.installed and not i.always
                and i.id != "display-keep" and not i.set)
        plugins = sum(1 for p in core.all_plugins(self.tabs) if p.chosen and not p.installed)
        what = f"{n} to set up" + (f", and {plugins} plugins" if plugins else "")
        self.summary.set_text(f"{what}. Click ‘Apply’ to start the installation and configuration process.")

    def apply(self):
        self.tasks = core.plan(self.tabs)
        self.work = [t for t in self.tasks if not t.later]
        self.apply_btn.set_sensitive(False)
        self.stack.set_sensitive(False)
        self.spinner.set_spinning(True)
        self.revealer.set_visible(True)
        self.revealer.set_reveal_child(True)
        self.running = True
        self.task_changed(None)
        core.Runner(self.tasks,
                    on_change=lambda t: GLib.idle_add(self.task_changed, t),
                    on_line=lambda s: GLib.idle_add(self.add_line, s),
                    on_done=lambda: GLib.idle_add(self.finished)).start()

    def task_changed(self, _t):
        n = sum(1 for t in self.work if t.state != core.WAITING)
        self.count.set_text(f"{max(n, 1)} of {len(self.work)}")
        return False

    def add_line(self, text):
        self.buffer.insert(self.buffer.get_end_iter(), text + "\n")
        adj = self.log_scroll.get_vadjustment()
        GLib.idle_add(lambda: adj.set_value(adj.get_upper()) or False)
        return False

    def finished(self):
        self.running = False
        core.mark_done()
        self.spinner.set_spinning(False)
        if os.environ.get("NEKOZAME_SETUP_PAGE") == "progress":
            return False  # trying it out: stay on the output
        self.set_visible(False)
        self.dialog.all_set(self.tasks)
        return False

    def on_close(self, *_):
        if self.running:
            d = Adw.AlertDialog(heading="Still setting up",
                                body="Closing now leaves the rest undone. Open nekozame Setup "
                                     "again later to finish.")
            d.add_response("stay", "Keep going")
            d.add_response("close", "Close")
            d.set_response_appearance("close", Adw.ResponseAppearance.DESTRUCTIVE)
            d.connect("response", lambda _d, r: r == "close" and self.get_application().quit())
            d.present(self)
            return True
        # closed without applying: back to the dialog
        self.set_visible(False)
        self.dialog.set_visible(True)
        self.dialog.before_you_go()
        return True


def main(first_run=False):
    app = Adw.Application(application_id=APP_ID)

    def activate(a):
        if a.get_windows():
            a.get_windows()[0].present()
            return
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        css = Gtk.CssProvider()
        css.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        d = Dialog(a)
        # for trying it out: open on a step (software, progress, quit, done)
        page = os.environ.get("NEKOZAME_SETUP_PAGE", "")
        d.welcome()
        if page in ("software", "progress"):
            d.open_software()
            tab = os.environ.get("NEKOZAME_SETUP_TAB")  # trying it out: open on a tab
            if tab and tab.isdigit() and int(tab) < len(d.software.tabs):
                d.software.stack.set_visible_child_name(d.software.tabs[int(tab)].name)
            if page == "progress":
                GLib.idle_add(d.software.apply)
        elif page == "quit":
            d.before_you_go()
            d.present()
        elif page == "done":
            d.all_set([])
            d.present()
        else:
            d.present()

    app.connect("activate", activate)
    return app.run([sys.argv[0]])

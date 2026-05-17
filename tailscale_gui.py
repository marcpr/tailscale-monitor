import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib, Pango
from datetime import datetime
import sys

from tailscale_client import get_token, get_tailscale_data


class TailscaleMonitor(Gtk.Window):
    def __init__(self):
        super().__init__(title="Tailscale Node Monitor")
        self.set_default_size(680, 480)
        
        self.token = None
        self.refresh_interval = 30000
        self.token_error = None
        
        try:
            self.token = get_token()
        except ValueError as e:
            self.token_error = str(e)
        
        self._build_ui()
        
        if self.token_error:
            self._show_token_error()
        else:
            self.stack.set_visible_child_name("tree")
            self._refresh_data()
            self._start_auto_refresh()
        
        self.connect("show", self._on_window_shown)
    
    def _build_ui(self):
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        vbox.set_margin_start(10)
        vbox.set_margin_end(10)
        vbox.set_margin_top(10)
        vbox.set_margin_bottom(10)
        self.add(vbox)
        
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        vbox.pack_start(toolbar, False, False, 0)
        
        refresh_btn = Gtk.Button(label="Refresh Now")
        refresh_btn.connect("clicked", lambda _: self._refresh_data())
        toolbar.pack_start(refresh_btn, False, False, 0)
        
        toolbar.pack_start(Gtk.Label(), True, True, 0)
        
        self.status_label = Gtk.Label(label="Ready")
        toolbar.pack_start(self.status_label, False, False, 0)
        
        stack = Gtk.Stack()
        stack.set_hexpand(True)
        stack.set_vexpand(True)
        vbox.pack_start(stack, True, True, 0)
        
        self.store = Gtk.ListStore(str, str, str, str, str, str, bool, int)
        
        tree = Gtk.TreeView(model=self.store)
        tree.set_headers_clickable(True)
        tree.connect("row_activated", self._on_row_activated)
        
        columns = [
            ("ID", 0),
            ("Machine Name", 1),
            ("Online", 2),
            ("IPv4", 3),
            ("IPv6", 4),
            ("Last Seen", 5)
        ]
        
        for title, idx in columns:
            renderer = Gtk.CellRendererText()
            col = Gtk.TreeViewColumn(title, renderer, text=idx)
            col.set_cell_data_func(renderer, self._cell_data_func, idx)
            col.set_resizable(True)
            col.set_sizing(Gtk.TreeViewColumnSizing.AUTOSIZE)
            col.set_clickable(True)
            col.connect("clicked", self._on_column_clicked, idx)
            tree.append_column(col)
        
        self.tree = tree
        
        scrolled = Gtk.ScrolledWindow()
        scrolled.add(tree)
        stack.add_named(scrolled, "tree")
        
        self.error_view = Gtk.Label()
        self.error_view.set_justify(Gtk.Justification.CENTER)
        stack.add_named(self.error_view, "error")
        
        self.stack = stack
    
    def _cell_data_func(self, column, cell, model, it, col_idx):
        path = model.get_path(it)
        row_idx = path.get_indices()[0]
        is_online = model.get_value(it, 6)
        
        if not is_online:
            cell.set_property("style", Pango.Style.ITALIC)
        else:
            cell.set_property("style", Pango.Style.NORMAL)
        
        if row_idx % 2 == 0:
            cell.set_property("cell-background", "#ffffff")
        else:
            cell.set_property("cell-background", "#f0f0f0")
    
    def _start_auto_refresh(self):
        GLib.timeout_add(self.refresh_interval, self._refresh_data)
    
    def _on_window_shown(self, widget):
        if self.token:
            self.tree.columns_autosize()
            GLib.timeout_add(100, self._resize_to_content)
    
    def _show_token_error(self):
        self.stack.set_visible_child_name("error")
        self.error_view.set_text(self.token_error)
        self.status_label.set_text("Token error - please fix config file")
    
    def _resize_to_content(self):
        self.tree.columns_autosize()
        return False
    
    def _on_row_activated(self, treeview, path, column):
        model = treeview.get_model()
        it = model.get_iter(path)
        columns = treeview.get_columns()
        col_idx = columns.index(column)
        value = model.get_value(it, col_idx)
        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        clipboard.set_text(str(value), -1)
        self.status_label.set_text(f"Copied: {value}")
    
    def _on_column_clicked(self, column, col_idx):
        self.status_label.set_text(f"Click on a row in '{column.get_title()}' column to copy")
    
    def _refresh_data(self):
        if not self.token:
            return True
        
        try:
            data = get_tailscale_data(self.token)
            
            if data and "Error" in data[0]:
                self._show_error(data[0]["Error"])
                return True
            
            self.store.clear()
            for idx, row in enumerate(data):
                ip_addresses = row["IP Addresses"]
                ips = ip_addresses.split(",") if ip_addresses else []
                ipv4 = ips[0].strip() if len(ips) > 0 else ""
                ipv6 = ips[1].strip() if len(ips) > 1 else ""
                self.store.append([
                    str(row["ID"]),
                    row["Machine Name"],
                    "True" if row["Online"] else "False",
                    ipv4,
                    ipv6,
                    row["Last Seen"],
                    bool(row["Online"]),
                    idx
                ])
            
            now = datetime.now().strftime("%H:%M:%S")
            self.status_label.set_text(f"Last updated: {now}")
            
        except Exception as e:
            self._show_error(str(e))
        
        return True
    
    def _show_error(self, message):
        dialog = Gtk.MessageDialog(
            self,
            Gtk.DialogFlags.DESTROY_WITH_PARENT,
            Gtk.MessageType.ERROR,
            Gtk.ButtonsType.OK,
            "Error fetching data"
        )
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()
        self.status_label.set_text("Error - see dialog")


if __name__ == "__main__":
    app = TailscaleMonitor()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()
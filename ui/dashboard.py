import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from datetime import datetime
from db.database import get_connection
from utils.paths import get_asset_path
from ui.invoice_form import InvoiceForm
from ui.date_picker import DatePicker
from ui.service_manager import ServiceManager
from ui.package_manager import PackageManager
from ui.voucher_manager import VoucherManager
from services.service_service import list_services
from services.package_service import list_packages
from services.voucher_service import list_vouchers
from ui.theme import (
    COLORS,
    FONTS,
    SPACING,
    DIMENSIONS,
    apply_theme,
    create_zebra_table,
    get_button_style,
    get_input_style,
)


class DashboardWindow:
    def __init__(self, root, role):
        self.root = root
        self.role = role
        self.root.title("Salon Invoice System")
        self.root.configure(bg=COLORS["bg"])
        self.root.minsize(1000, 600)

        apply_theme(self.root)

        # âœ… Make root expandable
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # âœ… App shell (prevents â€œfloating/centered containerâ€ bugs)
        self.shell = tk.Frame(self.root, bg=COLORS["bg"])
        self.shell.grid(row=0, column=0, sticky="nsew")
        self.shell.grid_rowconfigure(0, weight=1)
        self.shell.grid_columnconfigure(1, weight=1)

        # âœ… Fixed sidebar column, expandable main column
        self.shell.grid_columnconfigure(0, weight=0, minsize=DIMENSIONS["sidebar_width"])

        self.date_from_var = None
        self.date_to_var = None

        self._create_sidebar()
        self._create_main()

        # Default view
        if self.role == "admin":
            self.show_invoice_table()
        else:
            self.show_invoice_form()

    # ===================== SIDEBAR =====================
    def _create_sidebar(self):
        self.sidebar = tk.Frame(self.shell, bg=COLORS["sidebar_dark"], width=DIMENSIONS["sidebar_width"])
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.grid_propagate(False)

        # Top-aligned content
        self.sidebar.grid_rowconfigure(0, weight=0)
        self.sidebar.grid_rowconfigure(1, weight=1)

        sidebar_content = tk.Frame(self.sidebar, bg=COLORS["sidebar_dark"])
        sidebar_content.grid(row=0, column=0, sticky="n")
        sidebar_content.grid_columnconfigure(0, weight=1)

        # Brand with Logo
        try:
            logo_path = get_asset_path("logo.png")
            logo_image = Image.open(logo_path)
            logo_image.thumbnail((80, 80), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(logo_image)
            tk.Label(
                sidebar_content,
                image=self.logo_photo,
                bg=COLORS["sidebar_dark"]
            ).pack(pady=(SPACING["xl"], SPACING["sm"]))
        except Exception as e:
            # Fallback if logo not found
            print(f"Logo not found: {e}")
            tk.Label(
                sidebar_content,
                text="✂️",
                font=("Segoe UI", 32),
                bg=COLORS["sidebar_dark"],
                fg="white"
            ).pack(pady=(SPACING["xl"], SPACING["sm"]))

        tk.Label(
            sidebar_content,
            text="Salon Invoice\nSystem",
            font=FONTS["sidebar_brand"],
            bg=COLORS["sidebar_dark"],
            fg="white",
            justify="center"
        ).pack(pady=(0, SPACING["lg"]))

        divider = tk.Frame(sidebar_content, bg=COLORS["sidebar_border"], height=1)
        divider.pack(fill="x", padx=SPACING["md"], pady=(0, SPACING["lg"]))

        nav = tk.Frame(sidebar_content, bg=COLORS["sidebar_dark"])
        nav.pack(fill="x", padx=SPACING["sm"])

        if self.role == "admin":
            self.btn_invoices = tk.Button(
                nav,
                text="Invoices",
                font=FONTS["sidebar_menu"],
                bg=COLORS["primary"],
                fg="white",
                relief="flat",
                anchor="w",
                padx=SPACING["md"],
                pady=SPACING["md"],
                command=self.show_invoice_table
            )
            self.btn_invoices.pack(fill="x", pady=SPACING["xs"])

        self.btn_new = tk.Button(
            nav,
            text="New Invoice",
            font=FONTS["sidebar_menu"],
            bg=COLORS["sidebar_dark"],
            fg="white",
            relief="flat",
            anchor="w",
            padx=SPACING["md"],
            pady=SPACING["md"],
            command=self.show_invoice_form
        )
        self.btn_new.pack(fill="x", pady=SPACING["xs"])

        if self.role == "admin":
            self.btn_services = tk.Button(
                nav,
                text="Add Service",
                font=FONTS["sidebar_menu"],
                bg=COLORS["sidebar_dark"],
                fg="white",
                relief="flat",
                anchor="w",
                padx=SPACING["md"],
                pady=SPACING["md"],
                command=self.show_service_manager
            )
            self.btn_services.pack(fill="x", pady=SPACING["xs"])

            self.btn_packages = tk.Button(
                nav,
                text="Add Package",
                font=FONTS["sidebar_menu"],
                bg=COLORS["sidebar_dark"],
                fg="white",
                relief="flat",
                anchor="w",
                padx=SPACING["md"],
                pady=SPACING["md"],
                command=self.show_package_manager
            )
            self.btn_packages.pack(fill="x", pady=SPACING["xs"])

            self.btn_vouchers = tk.Button(
                nav,
                text="Add Voucher",
                font=FONTS["sidebar_menu"],
                bg=COLORS["sidebar_dark"],
                fg="white",
                relief="flat",
                anchor="w",
                padx=SPACING["md"],
                pady=SPACING["md"],
                command=self.show_voucher_manager
            )
            self.btn_vouchers.pack(fill="x", pady=SPACING["xs"])

            self.btn_catalog = tk.Button(
                nav,
                text="Catalog",
                font=FONTS["sidebar_menu"],
                bg=COLORS["sidebar_dark"],
                fg="white",
                relief="flat",
                anchor="w",
                padx=SPACING["md"],
                pady=SPACING["md"],
                command=self.show_catalog_view
            )
            self.btn_catalog.pack(fill="x", pady=SPACING["xs"])

        # Bottom actions
        bottom = tk.Frame(self.sidebar, bg=COLORS["sidebar_dark"])
        bottom.grid(row=1, column=0, sticky="s", pady=SPACING["xl"])
        tk.Button(
            bottom,
            text="Logout",
            font=FONTS["sidebar_menu"],
            bg=COLORS["sidebar_dark"],
            fg="white",
            relief="flat",
            anchor="w",
            padx=SPACING["md"],
            pady=SPACING["md"],
            command=self._logout
        ).pack(fill="x", padx=SPACING["sm"])
    # ===================== MAIN =====================
    def _create_main(self):
        self.main = tk.Frame(self.shell, bg=COLORS["bg"])
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        # Header
        self.header = tk.Frame(self.main, bg=COLORS["card"], height=DIMENSIONS["header_height"])
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_propagate(False)

        self.header_title = tk.Label(
            self.header,
            text="Invoices",
            font=FONTS["page_title"],
            bg=COLORS["card"],
            fg=COLORS["text_dark"]
        )
        self.header_title.pack(side="left", padx=SPACING["xl"])

        self.header_action = tk.Button(
            self.header,
            text="New Invoice",
            command=self.show_invoice_form,
            **get_button_style("primary")
        )
        self.header_action.pack(side="right", padx=SPACING["xl"], ipady=4)

        border = tk.Frame(self.header, bg=COLORS["border"], height=1)
        border.pack(side="bottom", fill="x")

        # Content area
        self.content = tk.Frame(self.main, bg=COLORS["bg"])
        self.content.grid(row=1, column=0, sticky="nsew", padx=SPACING["xl"], pady=SPACING["xl"])
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _logout(self):
        for w in self.root.winfo_children():
            w.destroy()
        from ui.login import LoginWindow
        LoginWindow(self.root)

    def show_service_manager(self):
        if self.role != "admin":
            return
        ServiceManager(self.root)

    def show_package_manager(self):
        if self.role != "admin":
            return
        PackageManager(self.root)

    def show_voucher_manager(self):
        if self.role != "admin":
            return
        VoucherManager(self.root)

    def show_catalog_view(self):
        if self.role != "admin":
            return

        self._clear_content()
        self.header_title.config(text="Catalog")
        self.header_action.config(text="Refresh", command=self._refresh_catalog_rows)

        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        outer = tk.Frame(self.content, bg=COLORS["border"])
        outer.grid(row=0, column=0, sticky="nsew")
        card = tk.Frame(outer, bg=COLORS["card"])
        card.pack(fill="both", expand=True, padx=1, pady=1)
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        body = tk.Frame(card, bg=COLORS["card"])
        body.grid(row=0, column=0, sticky="nsew", padx=SPACING["lg"], pady=SPACING["lg"])
        body.grid_rowconfigure(0, weight=1)
        body.grid_rowconfigure(1, weight=1)
        body.grid_rowconfigure(2, weight=1)
        body.grid_columnconfigure(0, weight=1)

        # Row-wise sections: Package, Service, Voucher
        self.catalog_package_tree = self._create_catalog_section(
            body, 0, "Package", ("Name", "Price", "Created"), (300, 120, 180), self._edit_selected_package
        )
        self.catalog_service_tree = self._create_catalog_section(
            body, 1, "Service", ("Name", "Price", "Created"), (300, 120, 180), self._edit_selected_service
        )
        self.catalog_voucher_tree = self._create_catalog_section(
            body, 2, "Voucher", ("Code", "Type", "Value"), (300, 140, 140), self._edit_selected_voucher
        )

        self.catalog_package_tree.bind("<Double-1>", lambda _e: self._edit_selected_package())
        self.catalog_service_tree.bind("<Double-1>", lambda _e: self._edit_selected_service())
        self.catalog_voucher_tree.bind("<Double-1>", lambda _e: self._edit_selected_voucher())

        self._refresh_catalog_rows()

    def _create_catalog_section(self, parent, row, title, columns, widths, edit_command):
        section = tk.Frame(parent, bg=COLORS["border"])
        section.grid(row=row, column=0, sticky="nsew", pady=(0 if row == 0 else SPACING["md"], 0))
        section.grid_rowconfigure(1, weight=1)
        section.grid_columnconfigure(0, weight=1)

        section_card = tk.Frame(section, bg=COLORS["card"])
        section_card.pack(fill="both", expand=True, padx=1, pady=1)
        section_card.grid_rowconfigure(1, weight=1)
        section_card.grid_columnconfigure(0, weight=1)

        top = tk.Frame(section_card, bg=COLORS["card"])
        top.grid(row=0, column=0, sticky="ew", padx=SPACING["md"], pady=SPACING["sm"])
        tk.Label(top, text=title, font=FONTS["label"], bg=COLORS["card"], fg=COLORS["text_dark"]).pack(side="left")
        tk.Button(top, text="Edit Selected", command=edit_command, **get_button_style("secondary")).pack(side="right")

        table_wrap = tk.Frame(section_card, bg=COLORS["card"])
        table_wrap.grid(row=1, column=0, sticky="nsew", padx=SPACING["md"], pady=(0, SPACING["md"]))
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(table_wrap, orient="vertical")
        scrollbar.grid(row=0, column=1, sticky="ns")

        tree = ttk.Treeview(table_wrap, columns=columns, show="headings", yscrollcommand=scrollbar.set)
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=tree.yview)

        for idx, col in enumerate(columns):
            anchor = "e" if col in ("Price", "Value") else "w"
            tree.heading(col, text=col, anchor=anchor)
            tree.column(col, width=widths[idx], minwidth=90, anchor=anchor)

        create_zebra_table(tree)
        return tree

    def _refresh_catalog_rows(self):
        if self.role != "admin":
            return
        if not hasattr(self, "catalog_package_tree"):
            return

        for item in self.catalog_package_tree.get_children():
            self.catalog_package_tree.delete(item)
        for idx, (package_id, name, created_at, price) in enumerate(list_packages()):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            self.catalog_package_tree.insert(
                "", "end", iid=str(package_id), values=(name, f"{price:,.2f}", created_at or ""), tags=(tag,)
            )

        for item in self.catalog_service_tree.get_children():
            self.catalog_service_tree.delete(item)
        for idx, (service_id, name, price, created_at) in enumerate(list_services()):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            self.catalog_service_tree.insert(
                "", "end", iid=str(service_id), values=(name, f"{price:,.2f}", created_at or ""), tags=(tag,)
            )

        for item in self.catalog_voucher_tree.get_children():
            self.catalog_voucher_tree.delete(item)
        for idx, (voucher_id, code, discount_type, discount_value, _created_at) in enumerate(list_vouchers()):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            type_text = "Percent" if discount_type == "percent" else "Amount"
            value_text = f"{discount_value:,.2f}% " if discount_type == "percent" else f"{discount_value:,.2f}"
            self.catalog_voucher_tree.insert(
                "", "end", iid=str(voucher_id), values=(code, type_text, value_text.strip()), tags=(tag,)
            )

    def _edit_selected_service(self):
        if not hasattr(self, "catalog_service_tree"):
            return
        selection = self.catalog_service_tree.selection()
        editor = ServiceManager(self.root)
        if selection and editor.tree.exists(selection[0]):
            editor.tree.selection_set(selection[0])
            editor.tree.focus(selection[0])
            editor.tree.event_generate("<<TreeviewSelect>>")
        self.root.wait_window(editor)
        self._refresh_catalog_rows()

    def _edit_selected_package(self):
        if not hasattr(self, "catalog_package_tree"):
            return
        selection = self.catalog_package_tree.selection()
        editor = PackageManager(self.root)
        if selection and editor.tree.exists(selection[0]):
            editor.tree.selection_set(selection[0])
            editor.tree.focus(selection[0])
            editor.tree.event_generate("<<TreeviewSelect>>")
        self.root.wait_window(editor)
        self._refresh_catalog_rows()

    def _edit_selected_voucher(self):
        if not hasattr(self, "catalog_voucher_tree"):
            return
        selection = self.catalog_voucher_tree.selection()
        editor = VoucherManager(self.root)
        if selection and editor.tree.exists(selection[0]):
            editor.tree.selection_set(selection[0])
            editor.tree.focus(selection[0])
            editor.tree.event_generate("<<TreeviewSelect>>")
        self.root.wait_window(editor)
        self._refresh_catalog_rows()

    def _create_date_filter(self, parent):
        self.filter_frame = tk.Frame(parent, bg=COLORS["card"])
        self.filter_frame.grid(row=0, column=0, sticky="ew", padx=SPACING["lg"], pady=(0, SPACING["lg"]))

        self.date_from_var = tk.StringVar()
        self.date_to_var = tk.StringVar()
        self.search_name_var = tk.StringVar()
        self.search_phone_var = tk.StringVar()

        row = tk.Frame(self.filter_frame, bg=COLORS["card"])
        row.pack(fill="x")
        row.grid_columnconfigure(0, weight=1)
        row.grid_columnconfigure(1, weight=1)
        row.grid_columnconfigure(2, weight=1)
        row.grid_columnconfigure(3, weight=1)

        name_box = tk.Frame(row, bg=COLORS["card"])
        name_box.grid(row=0, column=0, sticky="ew", padx=(0, SPACING["md"]))
        tk.Label(name_box, text="Customer Name", font=FONTS["small"], fg=COLORS["text_medium"], bg=COLORS["card"]).pack(anchor="w")
        tk.Entry(name_box, textvariable=self.search_name_var, **get_input_style()).pack(fill="x", ipady=4)

        phone_box = tk.Frame(row, bg=COLORS["card"])
        phone_box.grid(row=0, column=1, sticky="ew", padx=(0, SPACING["md"]))
        tk.Label(phone_box, text="Phone", font=FONTS["small"], fg=COLORS["text_medium"], bg=COLORS["card"]).pack(anchor="w")
        tk.Entry(phone_box, textvariable=self.search_phone_var, **get_input_style()).pack(fill="x", ipady=4)

        from_box = tk.Frame(row, bg=COLORS["card"])
        from_box.grid(row=0, column=2, sticky="ew", padx=(0, SPACING["md"]))
        tk.Label(from_box, text="From", font=FONTS["small"], fg=COLORS["text_medium"], bg=COLORS["card"]).pack(anchor="w")
        from_row = tk.Frame(from_box, bg=COLORS["card"])
        from_row.pack(fill="x")
        self.date_from_entry = tk.Entry(from_row, width=10, textvariable=self.date_from_var, **get_input_style())
        self.date_from_entry.pack(side="left", fill="x", expand=True, ipady=3)
        tk.Button(
            from_row,
            text="Pick",
            command=lambda: self._open_date_picker(self.date_from_var),
            **get_button_style("secondary")
        ).pack(side="left", padx=(SPACING["xs"], 0), ipady=1)

        to_box = tk.Frame(row, bg=COLORS["card"])
        to_box.grid(row=0, column=3, sticky="ew")
        tk.Label(to_box, text="To", font=FONTS["small"], fg=COLORS["text_medium"], bg=COLORS["card"]).pack(anchor="w")
        to_row = tk.Frame(to_box, bg=COLORS["card"])
        to_row.pack(fill="x")
        self.date_to_entry = tk.Entry(to_row, width=10, textvariable=self.date_to_var, **get_input_style())
        self.date_to_entry.pack(side="left", fill="x", expand=True, ipady=3)
        tk.Button(
            to_row,
            text="Pick",
            command=lambda: self._open_date_picker(self.date_to_var),
            **get_button_style("secondary")
        ).pack(side="left", padx=(SPACING["xs"], 0), ipady=1)

        actions = tk.Frame(self.filter_frame, bg=COLORS["card"])
        actions.pack(fill="x", pady=(SPACING["sm"], 0))
        tk.Button(actions, text="Search", command=self.load_data, **get_button_style("secondary")).pack(side="left")
        tk.Button(actions, text="Clear", command=self._clear_filters, **get_button_style("secondary")).pack(side="left", padx=(SPACING["sm"], 0))

    def _open_date_picker(self, target_var):
        def _set_date(value):
            target_var.set(value)
        DatePicker(self.root, _set_date)

    def _clear_filters(self):
        if self.date_from_var:
            self.date_from_var.set("")
        if self.date_to_var:
            self.date_to_var.set("")
        if self.search_name_var:
            self.search_name_var.set("")
        if self.search_phone_var:
            self.search_phone_var.set("")
        self.load_data()

    # ===================== TABLE VIEW =====================
    def show_invoice_table(self):
        if self.role != "admin":
            self.show_invoice_form()
            return
        self._clear_content()
        self.header_title.config(text="Invoices")
        self.header_action.config(text="New Invoice", command=self.show_invoice_form)

        self.content.grid_rowconfigure(0, weight=0)
        self.content.grid_rowconfigure(1, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        # Filters (inside invoices tab)
        self._create_date_filter(self.content)

        # Outer card with border
        card_outer = tk.Frame(self.content, bg=COLORS["border"])
        card_outer.grid(row=1, column=0, sticky="nsew")
        card_outer.grid_rowconfigure(0, weight=1)
        card_outer.grid_columnconfigure(0, weight=1)

        card = tk.Frame(card_outer, bg=COLORS["card"])
        card.grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        # âœ… Stack container: table + empty state share same area
        stack = tk.Frame(card, bg=COLORS["card"])
        stack.grid(row=0, column=0, sticky="nsew")
        stack.grid_rowconfigure(0, weight=1)
        stack.grid_columnconfigure(0, weight=1)

        # ---- Table layer (fills full size) ----
        table_layer = tk.Frame(stack, bg=COLORS["card"])
        table_layer.place(relx=0, rely=0, relwidth=1, relheight=1)

        table_layer.grid_rowconfigure(0, weight=1)
        table_layer.grid_columnconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(table_layer, orient="vertical")
        scrollbar.grid(row=0, column=1, sticky="ns")

        columns = ("Invoice No", "Customer", "Service", "Payment", "Phone", "Paid", "Date")

        self.table = ttk.Treeview(
            table_layer,
            columns=columns,
            show="headings",
            yscrollcommand=scrollbar.set
        )
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.table.yview)

        widths = {
            "Invoice No": 140,
            "Customer": 240,
            "Service": 180,
            "Payment": 120,
            "Phone": 160,
            "Paid": 130,
            "Date": 160,
        }

        for col in columns:
            anchor = "e" if col == "Paid" else "w"
            self.table.heading(col, text=col, anchor=anchor)
            self.table.column(col, width=widths[col], minwidth=110, anchor=anchor)

        create_zebra_table(self.table)

        # ---- Empty layer (fills full size) ----
        self.empty_layer = tk.Frame(stack, bg=COLORS["card"])
        self.empty_layer.place(relx=0, rely=0, relwidth=1, relheight=1)

        center = tk.Frame(self.empty_layer, bg=COLORS["card"])
        center.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center, text="No invoices yet", font=("Segoe UI", 18, "bold"), bg=COLORS["card"], fg=COLORS["text_dark"]).pack()
        tk.Label(center, text="Create your first invoice to get started", font=FONTS["body"], bg=COLORS["card"], fg=COLORS["text_medium"]).pack(pady=(SPACING["sm"], SPACING["lg"]))
        tk.Button(center, text="+ Create Invoice", command=self.show_invoice_form, **get_button_style("primary")).pack(ipady=6)

        # Load data and toggle layers
        self.load_data()

    def load_data(self):
        if self.role != "admin":
            return

        # clear tree
        for i in self.table.get_children():
            self.table.delete(i)

        conn = get_connection()
        cur = conn.cursor()

        query = """
            SELECT invoice_no, customer_name, service_type, payment_mode, phone, paid_amount, created_at
            FROM invoices
        """
        params = []
        where = []

        start = self._parse_date(self.date_from_var.get()) if self.date_from_var else None
        end = self._parse_date(self.date_to_var.get()) if self.date_to_var else None
        name_q = (self.search_name_var.get() if self.search_name_var else "").strip()
        phone_q = (self.search_phone_var.get() if self.search_phone_var else "").strip()

        if start:
            where.append("date(created_at) >= date(?)")
            params.append(start)
        if end:
            where.append("date(created_at) <= date(?)")
            params.append(end)
        if name_q:
            where.append("customer_name LIKE ?")
            params.append(f"%{name_q}%")
        if phone_q:
            where.append("phone LIKE ?")
            params.append(f"%{phone_q}%")

        if where:
            query += " WHERE " + " AND ".join(where)
        query += " ORDER BY created_at DESC"

        cur.execute(query, params)
        rows = cur.fetchall()
        conn.close()

        if not rows:
            # âœ… show empty state
            self.empty_layer.lift()
            return

        # âœ… show table
        self.empty_layer.lower()

        for idx, (inv, cust, srv, pay_mode, phone, amt, created_at) in enumerate(rows):
            try:
                d = datetime.fromisoformat(created_at).strftime("%b %d, %Y")
            except Exception:
                d = created_at

            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            self.table.insert(
                "",
                "end",
                values=(inv, cust, srv, pay_mode or "-", phone or "-", f"{(amt or 0):,.2f}", d),
                tags=(tag,)
            )

    # ===================== FORM VIEW =====================
    def show_invoice_form(self):
        self._clear_content()
        self.header_title.config(text="New Invoice")
        if self.role == "admin":
            self.header_action.config(text="Invoices", command=self.show_invoice_table)
        else:
            self.header_action.config(text="New Invoice", command=self.show_invoice_form)

        # Form embedded INSIDE content (no new window)
        InvoiceForm(self.content, on_done=self._after_invoice)

    def _after_invoice(self):
        # Return to table & refresh
        if self.role == "admin":
            self.show_invoice_table()
        else:
            self.show_invoice_form()

    def _parse_date(self, value):
        value = (value or "").strip()
        if not value:
            return None
        try:
            return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
        except Exception:
            return None








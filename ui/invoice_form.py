import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from services.invoice_service import save_invoice
from ui.service_picker import ServicePicker
from ui.package_picker import PackagePicker
from ui.voucher_picker import VoucherPicker
from ui.theme import COLORS, FONTS, SPACING, get_button_style


class InvoiceForm:
    def __init__(self, parent, on_done):
        self.parent = parent
        self.on_done = on_done
        self._build()

    def _build(self):
        root = tk.Frame(self.parent, bg=COLORS["bg"])
        root.pack(fill="both", expand=True)

        # ===================== CARD =====================
        card_outer = tk.Frame(root, bg=COLORS["border"])
        card_outer.pack(fill="both", expand=True, padx=SPACING["xl"], pady=SPACING["xl"])

        card = tk.Frame(card_outer, bg=COLORS["card"])
        card.pack(fill="both", expand=True, padx=1, pady=1)

        # ===================== HEADER =====================
        header = tk.Frame(card, bg=COLORS["card"])
        header.pack(fill="x", padx=SPACING["xl"], pady=(SPACING["lg"], SPACING["md"]))

        tk.Label(
            header,
            text="Create Invoice",
            font=FONTS["section_header"],
            bg=COLORS["card"],
            fg=COLORS["text_dark"]
        ).pack(side="left")

        now = datetime.now().strftime("%d %b %Y • %I:%M %p")
        tk.Label(
            header,
            text=now,
            font=FONTS["small"],
            bg=COLORS["card"],
            fg=COLORS["text_medium"]
        ).pack(side="right")

        divider = tk.Frame(card, bg=COLORS["divider"], height=1)
        divider.pack(fill="x", padx=SPACING["xl"], pady=(0, SPACING["lg"]))

        # ===================== FORM GRID =====================
        form = tk.Frame(card, bg=COLORS["card"])
        form.pack(fill="both", expand=True, padx=SPACING["xl"])

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        # ---- Customer Name ----
        self._field(
            form,
            row=0,
            col=0,
            label="Customer Name",
            placeholder="Enter customer full name"
        )

        # ---- Phone ----
        self._field(
            form,
            row=0,
            col=1,
            label="Phone Number",
            placeholder="e.g. 0300 1234567"
        )

        # ---- Service ----
        self._service_field(
            form,
            row=1,
            col=0,
            label="Type of Service"
        )
        self.selected_voucher = None

        # ---- Payment Mode ----
        self._payment_mode_field(
            form,
            row=1,
            col=1,
            label="Payment Mode"
        )

        # ---- Paid Amount ----
        self._amount_field(
            form,
            row=2,
            col=0,
            label="Paid Amount"
        )

        # ===================== SUMMARY =====================
        summary = tk.Frame(card, bg=COLORS["card"])
        summary.pack(fill="x", padx=SPACING["xl"], pady=SPACING["lg"])

        tk.Label(
            summary,
            text="Total Amount",
            font=FONTS["label"],
            bg=COLORS["card"],
            fg=COLORS["text_medium"]
        ).pack(anchor="e")

        self.total_label = tk.Label(
            summary,
            text="0.00",
            font=("Segoe UI", 22, "bold"),
            bg=COLORS["card"],
            fg=COLORS["text_dark"]
        )
        self.total_label.pack(anchor="e")

        divider2 = tk.Frame(card, bg=COLORS["divider"], height=1)
        divider2.pack(fill="x", padx=SPACING["xl"], pady=(0, SPACING["lg"]))

        # ===================== ACTIONS =====================
        actions = tk.Frame(card, bg=COLORS["card"])
        actions.pack(fill="x", padx=SPACING["xl"], pady=(0, SPACING["xl"]))

        tk.Button(
            actions,
            text="Cancel",
            command=self.on_done,
            **get_button_style("secondary")
        ).pack(side="right", padx=(SPACING["md"], 0))

        tk.Button(
            actions,
            text="Save & Generate Invoice",
            command=self._save,
            **get_button_style("primary")
        ).pack(side="right")

    # ===================== FIELD BUILDER =====================
    def _field(self, parent, row, col, label, placeholder):
        container = tk.Frame(parent, bg=COLORS["card"])
        container.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else SPACING["lg"], 0), pady=(0, SPACING["lg"]))

        tk.Label(
            container,
            text=label,
            font=FONTS["label"],
            bg=COLORS["card"],
            fg=COLORS["text_medium"]
        ).pack(anchor="w", pady=(0, 6))

        entry = tk.Entry(
            container,
            font=FONTS["body"],
            relief="solid",
            bd=1
        )
        entry.pack(fill="x", ipady=10)

        entry.insert(0, placeholder)
        entry.config(fg=COLORS["text_light"])
        entry.placeholder = placeholder

        def on_focus_in(_):
            if entry.get() == entry.placeholder:
                entry.delete(0, tk.END)
                entry.config(fg=COLORS["text_dark"])

        def on_focus_out(_):
            if not entry.get():
                entry.insert(0, entry.placeholder)
                entry.config(fg=COLORS["text_light"])

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

        # store reference
        if "Customer" in label:
            self.customer_entry = entry
        elif "Phone" in label:
            self.phone_entry = entry
        return entry

    def _service_field(self, parent, row, col, label):
        container = tk.Frame(parent, bg=COLORS["card"])
        container.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else SPACING["lg"], 0), pady=(0, SPACING["lg"]))

        tk.Label(
            container,
            text=label,
            font=FONTS["label"],
            bg=COLORS["card"],
            fg=COLORS["text_medium"]
        ).pack(anchor="w", pady=(0, 6))

        self.selected_services = []
        self.service_list = tk.Listbox(
            container,
            height=4,
            font=FONTS["body"],
            bd=1,
            relief="solid"
        )
        self.service_list.pack(fill="x", pady=(0, SPACING["sm"]))

        actions = tk.Frame(container, bg=COLORS["card"])
        actions.pack(anchor="w")
        tk.Button(
            actions,
            text="Select Service",
            command=self._open_service_picker,
            **get_button_style("secondary")
        ).pack(side="left", ipady=4)
        tk.Button(
            actions,
            text="Select Package",
            command=self._open_package_picker,
            **get_button_style("secondary")
        ).pack(side="left", padx=(SPACING["sm"], 0), ipady=4)
        tk.Button(
            actions,
            text="Select Voucher",
            command=self._open_voucher_picker,
            **get_button_style("secondary")
        ).pack(side="left", padx=(SPACING["sm"], 0), ipady=4)
        tk.Button(
            actions,
            text="Clear Voucher",
            command=self._clear_voucher,
            **get_button_style("secondary")
        ).pack(side="left", padx=(SPACING["sm"], 0), ipady=4)
        tk.Button(
            actions,
            text="Remove Selected",
            command=self._remove_selected_service,
            **get_button_style("secondary")
        ).pack(side="left", padx=(SPACING["sm"], 0), ipady=4)

        self.voucher_label = tk.Label(
            container,
            text="Voucher: None",
            font=FONTS["small"],
            bg=COLORS["card"],
            fg=COLORS["text_medium"]
        )
        self.voucher_label.pack(anchor="w", pady=(SPACING["xs"], 0))

    def _amount_field(self, parent, row, col, label):
        container = tk.Frame(parent, bg=COLORS["card"])
        container.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else SPACING["lg"], 0), pady=(0, SPACING["lg"]))

        tk.Label(
            container,
            text=label,
            font=FONTS["label"],
            bg=COLORS["card"],
            fg=COLORS["text_medium"]
        ).pack(anchor="w", pady=(0, 6))

        self.amount_var = tk.StringVar()
        self.amount_var.set("0.00")
        self.amount_value = tk.Label(
            container,
            text="0.00",
            font=FONTS["body"],
            fg=COLORS["text_light"],
            bg=COLORS["card"]
        )
        self.amount_value.pack(anchor="w")

    def _payment_mode_field(self, parent, row, col, label):
        container = tk.Frame(parent, bg=COLORS["card"])
        container.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else SPACING["lg"], 0), pady=(0, SPACING["lg"]))

        tk.Label(
            container,
            text=label,
            font=FONTS["label"],
            bg=COLORS["card"],
            fg=COLORS["text_medium"]
        ).pack(anchor="w", pady=(0, 6))

        self.payment_mode_var = tk.StringVar(value="Cash")
        options = ("Cash", "Card", "Online Transfer")
        dropdown = tk.OptionMenu(container, self.payment_mode_var, *options)
        dropdown.config(
            font=FONTS["body"],
            bg=COLORS["card"],
            fg=COLORS["text_dark"],
            relief="solid",
            bd=1,
            highlightthickness=0
        )
        dropdown["menu"].config(font=FONTS["body"])
        dropdown.pack(fill="x", ipady=6)

    # ===================== LOGIC =====================
    def _update_total(self, _=None):
        try:
            subtotal = sum(price for _, price in self.selected_services)
            discount = self._calculate_discount(subtotal)
            total = max(0.0, subtotal - discount)
            self.amount_var.set(f"{total:.2f}")
            self.amount_value.config(text=f"{total:,.2f}", fg=COLORS["text_dark"] if total > 0 else COLORS["text_light"])
            self.total_label.config(text=f"{total:,.2f}")
        except Exception:
            self.total_label.config(text="0.00")

    def _open_service_picker(self):
        ServicePicker(self.parent.winfo_toplevel(), self._set_service)

    def _set_service(self, name, price):
        self.selected_services.append((name, float(price)))
        self._refresh_services()
        self._update_total()

    def _open_package_picker(self):
        PackagePicker(self.parent.winfo_toplevel(), self._set_package)

    def _set_package(self, package_name, package_price, services):
        label = f"[Package] {package_name}"
        if services:
            label = f"{label} ({', '.join(services)})"
        self.selected_services.append((label, float(package_price)))
        self._refresh_services()
        self._update_total()

    def _open_voucher_picker(self):
        VoucherPicker(self.parent.winfo_toplevel(), self._set_voucher)

    def _set_voucher(self, code, discount_type, discount_value):
        self.selected_voucher = {
            "code": code,
            "discount_type": discount_type,
            "discount_value": float(discount_value),
        }
        if discount_type == "percent":
            detail = f"{discount_value:,.2f}%"
        else:
            detail = f"{discount_value:,.2f}"
        self.voucher_label.config(text=f"Voucher: {code} ({detail})")
        self._update_total()

    def _clear_voucher(self):
        self.selected_voucher = None
        self.voucher_label.config(text="Voucher: None")
        self._update_total()

    def _remove_selected_service(self):
        selection = list(self.service_list.curselection())
        if not selection:
            return
        for idx in reversed(selection):
            if 0 <= idx < len(self.selected_services):
                self.selected_services.pop(idx)
        self._refresh_services()
        self._update_total()

    def _refresh_services(self):
        self.service_list.delete(0, tk.END)
        for name, price in self.selected_services:
            self.service_list.insert(tk.END, f"{name} — {price:,.2f}")

    def _calculate_discount(self, subtotal):
        if not self.selected_voucher or subtotal <= 0:
            return 0.0

        discount_type = self.selected_voucher.get("discount_type")
        discount_value = float(self.selected_voucher.get("discount_value", 0.0))
        if discount_value <= 0:
            return 0.0

        if discount_type == "percent":
            discount = subtotal * (discount_value / 100.0)
        else:
            discount = discount_value

        return min(subtotal, discount)

    def _clean(self, entry):
        return "" if entry.get() == entry.placeholder else entry.get().strip()

    def _save(self):
        customer = self._clean(self.customer_entry)
        service = ", ".join([name for name, _ in self.selected_services]).strip()
        phone = self._clean(self.phone_entry)
        amount_raw = self.amount_var.get().strip()

        if not customer or not phone or not service or not amount_raw:
            messagebox.showerror("Validation", "Please fill all required fields.")
            return

        try:
            amount = float(amount_raw)
        except ValueError:
            messagebox.showerror("Validation", "Paid Amount must be a number.")
            return

        payment_mode = (self.payment_mode_var.get() or "").strip()
        if not payment_mode:
            messagebox.showerror("Validation", "Please select payment mode.")
            return

        save_invoice(customer, service, phone, amount, payment_mode)
        messagebox.showinfo("Success", "Invoice saved successfully.")
        self.on_done()

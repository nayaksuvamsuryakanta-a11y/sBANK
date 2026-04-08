"""
main.py - Interactive Bank Account Simulation GUI
Features: Real-time validation, dynamic status bar, instant balance updates,
smooth frame transitions, and modern ttk styling.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import re
from bank_core import BankSystem

# ---------------- THEME & STYLING ----------------
COLORS = {
    "bg": "#F8FAFC", "header": "#0F172A", "card": "#FFFFFF",
    "primary": "#3B82F6", "success": "#10B981", "danger": "#EF4444",
    "warning": "#F59E0B", "text": "#0F172A", "text_muted": "#64748B",
    "border": "#E2E8F0", "hover": "#2563EB"
}


def setup_theme():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TFrame", background=COLORS["bg"])
    style.configure("Header.TFrame", background=COLORS["header"])
    style.configure("Card.TFrame", background=COLORS["card"], relief="flat")
    style.configure("TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=("Segoe UI", 10))
    style.configure("Header.TLabel", background=COLORS["header"], foreground="white", font=("Segoe UI", 14, "bold"))
    style.configure("Title.TLabel", background=COLORS["card"], foreground=COLORS["text"], font=("Segoe UI", 12, "bold"))
    style.configure("Muted.TLabel", background=COLORS["bg"], foreground=COLORS["text_muted"], font=("Segoe UI", 9))
    style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(12, 6), borderwidth=0)
    style.map("TButton", background=[("active", COLORS["hover"]), ("pressed", "#1D4ED8")],
              foreground=[("active", "white")])
    style.configure("Primary.TButton", background=COLORS["primary"], foreground="white")
    style.configure("Success.TButton", background=COLORS["success"], foreground="white")
    style.map("Success.TButton", background=[("active", "#059669")])
    style.configure("Danger.TButton", background=COLORS["danger"], foreground="white")
    style.map("Danger.TButton", background=[("active", "#DC2626")])
    style.configure("Secondary.TButton", background="#E2E8F0", foreground=COLORS["text"])
    style.map("Secondary.TButton", background=[("active", "#CBD5E1")])
    style.configure("TEntry", font=("Segoe UI", 11), padding=(8, 4), borderwidth=1, focuscolor=COLORS["primary"])
    style.configure("Treeview", background=COLORS["card"], fieldbackground=COLORS["card"], font=("Segoe UI", 10),
                    rowheight=30)
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background=COLORS["header"], foreground="white",
                    borderwidth=0)


# ---------------- VALIDATION ----------------
def validate_positive_decimal(P):
    return bool(re.match(r"^\d*\.?\d{0,2}$", P)) if P else True


# ---------------- MAIN APP ----------------
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        setup_theme()
        self.title("SecureBank | Account Simulator")
        self.geometry("680x580")
        self.resizable(False, False)
        self.configure(background=COLORS["bg"])

        self.bank = BankSystem()
        self.current_acc = None

        # Header
        ttk.Frame(self, style="Header.TFrame").pack(fill=tk.X, side=tk.TOP)
        ttk.Label(self, text="🏦 SecureBank Simulation", style="Header.TLabel").pack(pady=12)

        # Main Container
        self.container = ttk.Frame(self)
        self.container.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)

        # Interactive Status Bar
        self.status_var = tk.StringVar(value="🟡 Ready | Enter demo credentials to begin")
        self.status_lbl = ttk.Label(self, textvariable=self.status_var, anchor=tk.W, style="Muted.TLabel")
        self.status_lbl.pack(fill=tk.X, side=tk.BOTTOM, padx=25, pady=(5, 10))

        # Frame Management
        self.frames = {}
        for F in (LoginFrame, DashboardFrame, TransactionFrame, TransferFrame, HistoryFrame):
            frame = F(self.container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.show_frame(LoginFrame)

    def show_frame(self, cont):
        frame = self.frames[cont]
        frame.tkraise()
        if cont == DashboardFrame and self.current_acc:
            frame.refresh()

    def set_status(self, msg: str, level: str = "info"):
        """Update status bar with color-coded feedback."""
        self.status_var.set(msg)
        colors = {"info": COLORS["text_muted"], "success": COLORS["success"],
                  "error": COLORS["danger"], "warning": COLORS["warning"]}
        self.status_lbl.configure(foreground=colors.get(level, COLORS["text_muted"]))
        self.update_idletasks()


# ---------------- FRAMES ----------------
class LoginFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller

        card = ttk.Frame(self, style="Card.TFrame")
        card.place(relx=0.5, rely=0.5, anchor="center", width=400, height=320)

        ttk.Label(card, text="🔐 Account Login", style="Title.TLabel").pack(pady=(35, 20))

        ttk.Label(card, text="Account Number", style="Muted.TLabel").pack(anchor="w", padx=45)
        self.acc_var = tk.StringVar()
        ttk.Entry(card, textvariable=self.acc_var, width=28).pack(pady=(5, 15), padx=45, fill=tk.X)

        ttk.Label(card, text="PIN (4 digits)", style="Muted.TLabel").pack(anchor="w", padx=45)
        self.pin_var = tk.StringVar()
        ttk.Entry(card, textvariable=self.pin_var, show="•", width=28).pack(pady=(5, 25), padx=45, fill=tk.X)

        ttk.Button(card, text="Login Securely", command=self.login, style="Primary.TButton").pack(fill=tk.X, padx=45,
                                                                                                  pady=5)
        ttk.Label(card, text="📝 Demo: 1001/1111 | 1002/2222 | 1003/3333", style="Muted.TLabel").pack(pady=(15, 0))

    def login(self):
        acc, pin = self.acc_var.get().strip(), self.pin_var.get().strip()
        if not acc or not pin:
            return self.controller.set_status("⚠️ Please enter both Account Number and PIN.", "warning")
        try:
            self.controller.bank.authenticate(acc, pin)
            self.controller.current_acc = acc
            self.controller.set_status(f"✅ Welcome, {self.controller.bank.accounts[acc]['name']}!", "success")
            self.acc_var.set("");
            self.pin_var.set("")
            self.controller.show_frame(DashboardFrame)
        except Exception as e:
            self.controller.set_status(f"❌ {str(e)}", "error")


class DashboardFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller

        ttk.Label(self, text="📊 Account Dashboard", style="Title.TLabel").pack(pady=(0, 15))

        self.card = ttk.Frame(self, style="Card.TFrame")
        self.card.pack(fill=tk.X, pady=(0, 15))
        self.acc_info = ttk.Label(self.card, text="", style="Title.TLabel")
        self.acc_info.pack(pady=15)
        self.bal_label = ttk.Label(self.card, text="$0.00", font=("Segoe UI", 26, "bold"), background=COLORS["card"],
                                   foreground=COLORS["success"])
        self.bal_label.pack(pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=10)
        actions = [
            ("💵 Deposit", lambda: self._open_txn("Deposit"), "Primary.TButton"),
            ("💸 Withdraw", lambda: self._open_txn("Withdraw"), "Secondary.TButton"),
            ("🔄 Transfer", lambda: controller.show_frame(TransferFrame), "Secondary.TButton"),
            ("📈 Interest", self._apply_interest, "Success.TButton")
        ]
        for i, (txt, cmd, st) in enumerate(actions):
            r, c = divmod(i, 2)
            ttk.Button(btn_frame, text=txt, command=cmd, style=st).grid(row=r, column=c, padx=12, pady=8, sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        ttk.Button(self, text="📜 Transaction History", command=lambda: controller.show_frame(HistoryFrame)).pack(
            fill=tk.X, pady=5)
        ttk.Button(self, text="📤 Export to CSV", command=self._export).pack(fill=tk.X, pady=5)
        ttk.Button(self, text="🚪 Secure Logout", command=self._logout, style="Danger.TButton").pack(fill=tk.X,
                                                                                                    pady=(15, 0))

    def refresh(self):
        if not self.controller.current_acc: return
        acc = self.controller.bank.accounts[self.controller.current_acc]
        self.acc_info.config(text=f"{acc['name']} | {acc['type']} Account")
        self.bal_label.config(text=f"${acc['balance']:,.2f}")

    def _open_txn(self, typ):
        self.controller.frames[TransactionFrame].set_type(typ)
        self.controller.show_frame(TransactionFrame)

    def _apply_interest(self):
        try:
            interest = self.controller.bank.calculate_interest(self.controller.current_acc)
            self.controller.set_status(f"✅ Interest credited: ${interest:,.2f}", "success")
            self.refresh()
        except Exception as e:
            self.controller.set_status(f"❌ {str(e)}", "error")

    def _export(self):
        try:
            fname = f"history_{self.controller.current_acc}.csv"
            self.controller.bank.export_history(self.controller.current_acc, fname)
            self.controller.set_status(f"📤 Exported to {fname}", "success")
        except Exception as e:
            self.controller.set_status(f"❌ {str(e)}", "error")

    def _logout(self):
        self.controller.current_acc = None
        self.controller.set_status("🟡 Logged out securely. Ready for next login.", "info")
        self.controller.show_frame(LoginFrame)


class TransactionFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.txn_type = "Deposit"

        ttk.Label(self, text="💰 Process Transaction", style="Title.TLabel").pack(pady=(0, 15))
        self.type_lbl = ttk.Label(self, text="", style="Muted.TLabel")
        self.type_lbl.pack()

        card = ttk.Frame(self, style="Card.TFrame")
        card.pack(fill=tk.X, pady=15)

        self.amount_var = tk.StringVar()
        vcmd = (self.register(validate_positive_decimal), "%P")
        ttk.Label(card, text="Amount ($)", style="Muted.TLabel").pack(anchor="w", padx=35, pady=(15, 5))
        self.amount_entry = ttk.Entry(card, textvariable=self.amount_var, validate="key", validatecommand=vcmd,
                                      width=22)
        self.amount_entry.pack(padx=35, pady=5, fill=tk.X)

        ttk.Button(card, text="Confirm Transaction", command=self._process, style="Success.TButton").pack(fill=tk.X,
                                                                                                          padx=35,
                                                                                                          pady=20)
        ttk.Button(self, text="⬅️ Back to Dashboard", command=lambda: controller.show_frame(DashboardFrame),
                   style="Secondary.TButton").pack(fill=tk.X, pady=(0, 10), padx=25)

    def set_type(self, typ):
        self.txn_type = typ
        self.type_lbl.config(text=f"🔹 Selected: {typ}")
        self.amount_var.set("")
        self.amount_entry.focus_set()

    def _process(self):
        try:
            amount = float(self.amount_var.get())
            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")
            acc = self.controller.current_acc
            if self.txn_type == "Deposit":
                self.controller.bank.deposit(acc, amount)
            else:
                self.controller.bank.withdraw(acc, amount)
            self.controller.set_status(f"✅ {self.txn_type} successful: ${amount:,.2f}", "success")
            self.controller.show_frame(DashboardFrame)
        except ValueError as ve:
            self.controller.set_status(f"⚠️ {str(ve)}", "warning")
        except Exception as e:
            self.controller.set_status(f"❌ {str(e)}", "error")


class TransferFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller

        ttk.Label(self, text="🔄 Fund Transfer", style="Title.TLabel").pack(pady=(0, 15))
        card = ttk.Frame(self, style="Card.TFrame")
        card.pack(fill=tk.X, pady=10)

        self.rec_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        vcmd = (self.register(validate_positive_decimal), "%P")

        ttk.Label(card, text="Recipient Account", style="Muted.TLabel").pack(anchor="w", padx=35, pady=(15, 5))
        ttk.Entry(card, textvariable=self.rec_var, width=22).pack(padx=35, pady=5, fill=tk.X)

        ttk.Label(card, text="Amount ($)", style="Muted.TLabel").pack(anchor="w", padx=35, pady=(10, 5))
        ttk.Entry(card, textvariable=self.amount_var, validate="key", validatecommand=vcmd, width=22).pack(padx=35,
                                                                                                           pady=5,
                                                                                                           fill=tk.X)

        ttk.Button(card, text="Send Funds", command=self._transfer, style="Primary.TButton").pack(fill=tk.X, padx=35,
                                                                                                  pady=20)
        ttk.Button(self, text="⬅️ Back to Dashboard", command=lambda: controller.show_frame(DashboardFrame),
                   style="Secondary.TButton").pack(fill=tk.X, pady=(0, 10), padx=25)

    def _transfer(self):
        try:
            to_acc = self.rec_var.get().strip()
            amount = float(self.amount_var.get())
            self.controller.bank.transfer(self.controller.current_acc, to_acc, amount)
            self.controller.set_status(f"✅ ${amount:,.2f} sent to {to_acc}", "success")
            self.rec_var.set("");
            self.amount_var.set("")
            self.controller.show_frame(DashboardFrame)
        except ValueError as ve:
            self.controller.set_status(f"⚠️ {str(ve)}", "warning")
        except Exception as e:
            self.controller.set_status(f"❌ {str(e)}", "error")


class HistoryFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller

        ttk.Label(self, text="📜 Transaction History", style="Title.TLabel").pack(pady=(0, 10))

        cols = ("Type", "Amount", "Timestamp", "Details")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols:
            self.tree.heading(c, text=c)
            width = 100 if c != "Timestamp" else 150
            anchor = "center" if c == "Amount" else "w"
            self.tree.column(c, width=width, anchor=anchor)

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=5)

        ttk.Button(self, text="⬅️ Back to Dashboard", command=lambda: controller.show_frame(DashboardFrame),
                   style="Secondary.TButton").pack(fill=tk.X, pady=10, padx=25)

    def tkraise(self):
        super().tkraise()
        self._refresh()

    def _refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        if self.controller.current_acc:
            for t in self.controller.bank.get_history(self.controller.current_acc):
                self.tree.insert("", tk.END, values=(t["type"], f"${t['amount']:,.2f}", t["timestamp"], t["details"]))


if __name__ == "__main__":
    app = BankApp()
    app.mainloop()
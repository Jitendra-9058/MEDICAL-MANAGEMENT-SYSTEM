import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# ================= DATABASE CONNECTION =================
def init_db():
    conn = sqlite3.connect("hospital.db")
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS patients 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, age TEXT, gender TEXT, mobile TEXT, bg TEXT)""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS doctors 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, spec TEXT, shift TEXT, contact TEXT)""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS inventory 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, brand TEXT, mg TEXT, qty INTEGER, expiry TEXT)""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS sales 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, p_name TEXT, date TEXT, total TEXT, items TEXT)""")
    conn.commit()
    conn.close()

# ================= MAIN APPLICATION =================
class MedicalDashboard:
    def __init__(self):
        init_db()
        self.root = tk.Tk()
        self.root.title("HEALTH CARE MEDICAL - FULL SYSTEM")
        self.root.state('zoomed')
        self.root.config(bg="#f0f2f5")

        self.primary_color = "#9575CD"
        self.secondary_color = "#F06292"
        self.sidebar_color = "#ffffff"
        self.active_btn_color = "#E1BEE7"

        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=self.sidebar_color, width=280)
        self.sidebar.pack(side="left", fill="y")
        tk.Label(self.sidebar, text="HEALTH CARE\nMEDICAL", font=("Impact", 25), fg=self.primary_color, bg="white").pack(pady=25)

        self.nav_buttons = {}
        menu = [("Dashboard", self.show_dashboard), ("Patient Entry", self.show_patient), 
                ("Doctor Records", self.show_doctor), ("Inventory", self.show_inventory),
                ("Sales / Billing", self.show_billing), ("History", self.show_history), ("Logout", self.logout)]
        
        for text, cmd in menu:
            btn = tk.Button(self.sidebar, text=f"  {text}", font=("Segoe UI", 12, "bold"), bg=self.sidebar_color, 
                            fg="#555", bd=0, cursor="hand2", anchor="w", padx=30, height=2, command=cmd)
            btn.pack(fill="x", pady=2)
            self.nav_buttons[text] = btn

        self.content = tk.Frame(self.root, bg="#f0f2f5")
        self.content.pack(side="right", fill="both", expand=True)
        
        self.show_dashboard()
        self.root.mainloop()

    def clear_screen(self, name):
        for widget in self.content.winfo_children(): widget.destroy()
        for b in self.nav_buttons.values(): b.config(bg=self.sidebar_color, fg="#555")
        if name in self.nav_buttons: self.nav_buttons[name].config(bg=self.active_btn_color, fg=self.primary_color)

    def fetch_data(self, query):
        conn = sqlite3.connect("hospital.db")
        cur = conn.cursor()
        cur.execute(query)
        rows = cur.fetchall()
        conn.close()
        return rows

    def execute_query(self, query, params=()):
        conn = sqlite3.connect("hospital.db")
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        conn.close()

    # --- 1. DASHBOARD (TABLES RE-ADDED) ---
    def show_dashboard(self):
        self.clear_screen("Dashboard")
        tk.Label(self.content, text="Hospital Overview", font=("Segoe UI", 22, "bold"), bg="#f0f2f5").pack(anchor="w", padx=30, pady=20)
        
        cards_f = tk.Frame(self.content, bg="#f0f2f5")
        cards_f.pack(fill="x", padx=20)
        
        p_count = len(self.fetch_data("SELECT * FROM patients"))
        d_count = len(self.fetch_data("SELECT * FROM doctors"))
        s_count = len(self.fetch_data("SELECT * FROM sales"))

        stats = [("Total Patients", str(p_count), "#4facfe"), ("Active Doctors", str(d_count), "#43e97b"),
                 ("Total Bills", str(s_count), "#fa709a"), ("Inventory Status", "Active", "#f6d365")]

        for title, val, color in stats:
            card = tk.Frame(cards_f, bg="white", width=250, height=100)
            card.pack(side="left", padx=15, pady=10, expand=True, fill="both")
            tk.Frame(card, bg=color, height=4).pack(fill="x", side="top")
            tk.Label(card, text=title, font=("Arial", 10), bg="white", fg="gray").pack(pady=(10,0))
            tk.Label(card, text=val, font=("Arial", 18, "bold"), bg="white").pack()

        # Dashboard Tables (The 3 Tables requested)
        t_frame = tk.Frame(self.content, bg="#f0f2f5")
        t_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        self.create_dash_table(t_frame, "Recent Patients", ["Name", "Mobile", "Blood Group"], 0, 0, "SELECT name, mobile, bg FROM patients ORDER BY id DESC LIMIT 5")
        self.create_dash_table(t_frame, "Doctor List", ["Name", "Specialization"], 0, 1, "SELECT name, spec FROM doctors LIMIT 5")
        self.create_dash_table(t_frame, "Recent Sales", ["Patient", "Amount"], 1, 0, "SELECT p_name, total FROM sales ORDER BY id DESC LIMIT 5", colspan=2)

    def create_dash_table(self, parent, title, cols, r, c, query, colspan=1):
        f = tk.Frame(parent, bg="white", bd=1, relief="flat")
        f.grid(row=r, column=c, columnspan=colspan, padx=10, pady=10, sticky="nsew")
        tk.Label(f, text=title, font=("Arial", 12, "bold"), bg="white", fg=self.primary_color).pack(pady=5, anchor="w", padx=10)
        tree = ttk.Treeview(f, columns=cols, show="headings", height=5)
        for col in cols: tree.heading(col, text=col); tree.column(col, width=150)
        tree.pack(fill="both", expand=True, padx=10, pady=5)
        for row in self.fetch_data(query): tree.insert("", "end", values=row)

    # --- 2. SECTIONS ---
    def show_patient(self):
        self.clear_screen("Patient Entry")
        self.setup_header("Patient Directory", "Patient", "DELETE FROM patients WHERE id=?")
        self.create_main_tree(["ID", "Name", "Age", "Gender", "Mobile", "Blood Group"])
        for row in self.fetch_data("SELECT * FROM patients"): self.main_tree.insert("", "end", values=row)

    def show_doctor(self):
        self.clear_screen("Doctor Records")
        self.setup_header("Doctor Records", "Doctor", "DELETE FROM doctors WHERE id=?")
        self.create_main_tree(["ID", "Name", "Spec", "Shift", "Contact"])
        for row in self.fetch_data("SELECT * FROM doctors"): self.main_tree.insert("", "end", values=row)

    def show_inventory(self):
        self.clear_screen("Inventory")
        self.setup_header("Medicine Inventory", "Inventory", "DELETE FROM inventory WHERE id=?")
        self.create_main_tree(["ID", "Name", "Brand", "MG", "Qty", "Expiry"])
        for row in self.fetch_data("SELECT * FROM inventory"): self.main_tree.insert("", "end", values=row)

    # --- 3. SALES / BILLING ---
    def show_billing(self):
        self.clear_screen("Sales / Billing")
        frame = tk.Frame(self.content, bg="white", bd=1, relief="solid")
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        inv_data = [r[0] for r in self.fetch_data("SELECT name FROM inventory")]

        top_f = tk.Frame(frame, bg="white")
        top_f.pack(fill="x", padx=20, pady=10)
        tk.Label(top_f, text="Patient Name:", bg="white").grid(row=0, column=0)
        self.bill_name_ent = tk.Entry(top_f); self.bill_name_ent.grid(row=0, column=1, padx=10)
        
        add_f = tk.LabelFrame(frame, text="Add Medicine", bg="white", padx=10, pady=10)
        add_f.pack(fill="x", padx=20, pady=10)
        
        tk.Label(add_f, text="Medicine:", bg="white").grid(row=0, column=0)
        self.bill_med = ttk.Combobox(add_f, values=inv_data)
        self.bill_med.grid(row=1, column=0, padx=5)
        tk.Label(add_f, text="Quantity:", bg="white").grid(row=0, column=1)
        self.bill_qty = tk.Entry(add_f, width=10); self.bill_qty.grid(row=1, column=1, padx=5)
        tk.Label(add_f, text="Rate:", bg="white").grid(row=0, column=2)
        self.bill_rate = tk.Entry(add_f, width=10); self.bill_rate.grid(row=1, column=2, padx=5)
        tk.Button(add_f, text="ADD TO LIST", bg=self.primary_color, fg="white", command=self.add_to_bill).grid(row=1, column=3, padx=10)

        self.bill_tree = ttk.Treeview(frame, columns=("Item", "Qty", "Rate", "Total"), show="headings", height=8)
        for c in ("Item", "Qty", "Rate", "Total"): self.bill_tree.heading(c, text=c)
        self.bill_tree.pack(fill="x", padx=20)

        total_f = tk.Frame(frame, bg="white")
        total_f.pack(fill="x", padx=20, pady=10)
        self.total_lbl = tk.Label(total_f, text="Total Amount (Incl. 18% GST): ₹0.00", font=("bold", 14), fg="red", bg="white")
        self.total_lbl.pack(side="right")
        tk.Button(total_f, text="Delete Item", bg="red", fg="white", command=self.delete_bill_item).pack(side="left")
        tk.Button(total_f, text="GENERATE & SAVE BILL", bg=self.secondary_color, fg="white", command=self.save_bill_to_db).pack(side="left", padx=20)

    def add_to_bill(self):
        try:
            total = float(self.bill_qty.get()) * float(self.bill_rate.get())
            self.bill_tree.insert("", "end", values=(self.bill_med.get(), self.bill_qty.get(), self.bill_rate.get(), total))
            self.update_bill_total()
        except: messagebox.showerror("Error", "Check Qty/Rate")

    def update_bill_total(self):
        sub = sum(float(self.bill_tree.item(i)['values'][3]) for i in self.bill_tree.get_children())
        grand = sub + (sub * 0.18)
        self.total_lbl.config(text=f"Total Amount (Incl. 18% GST): ₹{grand:.2f}")

    def save_bill_to_db(self):
        name = self.bill_name_ent.get()
        if not name: messagebox.showwarning("Warning", "Enter Patient Name"); return
        items_str = " | ".join([str(self.bill_tree.item(i)['values']) for i in self.bill_tree.get_children()])
        self.execute_query("INSERT INTO sales (p_name, date, total, items) VALUES (?,?,?,?)", 
                           (name, datetime.now().strftime("%d-%m-%Y %H:%M"), self.total_lbl.cget("text"), items_str))
        messagebox.showinfo("Success", "Bill Saved!"); self.show_history()

    # --- 4. HISTORY ---
    def show_history(self):
        self.clear_screen("History")
        tk.Label(self.content, text="Billing History (Double Click to View)", font=("bold", 18), bg="#f0f2f5").pack(pady=10)
        self.hist_tree = ttk.Treeview(self.content, columns=("ID", "Name", "Date", "Amount"), show="headings")
        for c in ("ID", "Name", "Date", "Amount"): self.hist_tree.heading(c, text=c)
        self.hist_tree.pack(fill="both", expand=True, padx=30, pady=10)
        for row in self.fetch_data("SELECT id, p_name, date, total FROM sales"): self.hist_tree.insert("", "end", values=row)
        self.hist_tree.bind("<Double-1>", self.view_db_bill)

    def view_db_bill(self, event):
        sel = self.hist_tree.selection()[0]
        bill_id = self.hist_tree.item(sel)['values'][0]
        data = self.fetch_data(f"SELECT p_name, total, items FROM sales WHERE id={bill_id}")[0]
        win = tk.Toplevel(self.root); win.geometry("450x500"); win.title("Invoice Detail")
        tk.Label(win, text=f"Patient: {data[0]}", font=("bold", 12)).pack(pady=10)
        tk.Label(win, text=data[2].replace(" | ", "\n"), justify="left").pack(padx=20)
        tk.Label(win, text=data[1], font=("bold", 12), fg="red").pack(pady=10)

    # --- HELPERS ---
    def setup_header(self, title, type, del_query):
        header = tk.Frame(self.content, bg="#f0f2f5")
        header.pack(fill="x", padx=30, pady=20)
        tk.Label(header, text=title, font=("Segoe UI", 20, "bold"), bg="#f0f2f5").pack(side="left")
        tk.Button(header, text="DELETE", bg="red", fg="white", command=lambda: self.delete_from_db(del_query)).pack(side="right", padx=10)
        tk.Button(header, text="+ ADD NEW", bg=self.secondary_color, fg="white", command=lambda: self.open_db_form(type)).pack(side="right")

    def create_main_tree(self, cols):
        self.main_tree = ttk.Treeview(self.content, columns=cols, show="headings")
        for c in cols: self.main_tree.heading(c, text=c); self.main_tree.column(c, width=100)
        self.main_tree.pack(fill="both", expand=True, padx=30, pady=10)

    def delete_from_db(self, query):
        try:
            sel = self.main_tree.selection()[0]
            self.execute_query(query, (self.main_tree.item(sel)['values'][0],))
            self.main_tree.delete(sel); messagebox.showinfo("Success", "Deleted")
        except: messagebox.showwarning("Select", "Select an item first")

    def delete_bill_item(self):
        try:
            self.bill_tree.delete(self.bill_tree.selection()[0]); self.update_bill_total()
        except: messagebox.showwarning("Select", "Select item in bill table")

    def open_db_form(self, type):
        win = tk.Toplevel(self.root); win.geometry("400x550")
        cfg = {"Patient": (["Name", "Age", "Gender", "Mobile", "BG"], "INSERT INTO patients (name, age, gender, mobile, bg) VALUES (?,?,?,?,?)"),
               "Doctor": (["Name", "Spec", "Shift", "Contact"], "INSERT INTO doctors (name, spec, shift, contact) VALUES (?,?,?,?)"),
               "Inventory": (["Name", "Brand", "MG", "Qty", "Expiry"], "INSERT INTO inventory (name, brand, mg, qty, expiry) VALUES (?,?,?,?,?)")}
        flds, query = cfg[type]; ents = []
        for f in flds:
            tk.Label(win, text=f).pack()
            e = tk.Entry(win, bg="#F3E5F5"); e.pack(pady=5, fill="x", padx=40); ents.append(e)
        tk.Button(win, text="SAVE", bg=self.secondary_color, fg="white", command=lambda: self.save_form_data(query, ents, win, type)).pack(pady=20)

    def save_form_data(self, query, ents, win, type):
        self.execute_query(query, tuple([e.get() for e in ents])); win.destroy()
        getattr(self, f"show_{type.lower() if type != 'Inventory' else 'inventory'}")()

    def logout(self): self.root.destroy(); main_app()

# ================= LOGIN PAGE =================
class MedicalLogin:
    def __init__(self, root):
        self.root = root
        self.root.title("Medical Login")
        self.root.state('zoomed')
        tk.Canvas(self.root, bg="#F8BBD0", highlightthickness=0).place(x=0, y=0, relwidth=1, relheight=1)
        f = tk.Frame(self.root, bg="white", padx=40, pady=40)
        f.place(relx=0.5, rely=0.5, anchor="center", width=450, height=450)
        tk.Label(f, text="HEALTH CARE\nMEDICAL", font=("Impact", 30), bg="white", fg="#9575CD").pack(pady=20)
        self.u = tk.Entry(f, font=("Arial", 14), bg="#F3E5F5", bd=0); self.u.pack(fill="x", pady=5); self.u.focus()
        self.p = tk.Entry(f, font=("Arial", 14), bg="#F3E5F5", bd=0, show="*"); self.p.pack(fill="x", pady=5)
        tk.Button(f, text="LOGIN", bg="#F06292", fg="white", font=("bold", 15), command=self.check).pack(fill="x", pady=30)
        self.root.bind('<Return>', lambda e: self.check())

    def check(self):
        if self.u.get() == "daksh" and self.p.get() == "123":
            self.root.destroy(); MedicalDashboard()
        else: messagebox.showerror("Error", "Invalid Details")

def main_app():
    root = tk.Tk()
    MedicalLogin(root)
    root.mainloop()

if __name__ == "__main__":
    main_app()
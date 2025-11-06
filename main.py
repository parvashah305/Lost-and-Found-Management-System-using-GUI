import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime

# ------------------ DATABASE CONNECTION ------------------
def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",         
            password="Pa@120705",  
            database="lostfounddb"
        )
        return conn
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Error: {err}")
        return None

# ------------------ ADD ITEM FUNCTION ------------------
def add_item():
    title = title_entry.get()
    desc = desc_entry.get("1.0", tk.END)
    status = status_var.get()
    user_id = user_id_entry.get()
    cat_id = category_id_entry.get()
    loc_id = location_id_entry.get()

    if not all([title, desc.strip(), user_id, cat_id, loc_id]):
        messagebox.showwarning("Missing Info", "Please fill all fields.")
        return

    conn = connect_db()
    if conn:
        cur = conn.cursor()
        try:
            query = """
            INSERT INTO item (title, description, status, date_posted, user_id, category_id, location_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cur.execute(query, (title, desc.strip(), status, datetime.now().date(), user_id, cat_id, loc_id))
            conn.commit()
            messagebox.showinfo("Success", "Item added successfully!")
            fetch_items()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Failed: {err}")
        finally:
            cur.close()
            conn.close()

# ------------------ FETCH ITEMS ------------------
def fetch_items():
    for row in tree.get_children():
        tree.delete(row)

    conn = connect_db()
    if conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT item_id, title, status, date_posted FROM item ORDER BY item_id DESC
        """)
        rows = cur.fetchall()
        for r in rows:
            tree.insert("", tk.END, values=r)
        cur.close()
        conn.close()

# ------------------ CLAIM ITEM ------------------
def claim_item():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Select Item", "Select an item to claim.")
        return
    item_id = tree.item(selected)['values'][0]
    claimer_id = claimer_id_entry.get()
    if not claimer_id:
        messagebox.showwarning("Missing", "Enter your User ID to claim.")
        return

    conn = connect_db()
    if conn:
        cur = conn.cursor()
        try:
            query = "INSERT INTO claims (item_id, claimer_id, claim_date, claim_status) VALUES (%s, %s, %s, %s)"
            cur.execute(query, (item_id, claimer_id, datetime.now().date(), "pending"))
            conn.commit()
            messagebox.showinfo("Claim Sent", f"Claim submitted for Item ID: {item_id}")
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Failed: {err}")
        finally:
            cur.close()
            conn.close()

# ------------------ APPROVE OR REJECT CLAIM ------------------
def update_claim(status):
    claim_id = claim_id_entry.get()
    if not claim_id:
        messagebox.showwarning("Missing", "Enter Claim ID to update.")
        return
    conn = connect_db()
    if conn:
        cur = conn.cursor()
        try:
            cur.execute("UPDATE claims SET claim_status=%s WHERE claim_id=%s", (status, claim_id))
            conn.commit()
            messagebox.showinfo("Updated", f"Claim #{claim_id} set to {status}.")
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Failed: {err}")
        finally:
            cur.close()
            conn.close()

# ------------------ GUI SETUP ------------------
root = tk.Tk()
root.title("Lost & Found Management System")
root.geometry("900x600")
root.config(bg="#f0f4f8")

title_label = tk.Label(root, text="📦 Lost & Found Management", font=("Arial", 18, "bold"), bg="#f0f4f8", fg="#2b6777")
title_label.pack(pady=10)

frame = tk.Frame(root, bg="#f0f4f8")
frame.pack(pady=10)

tk.Label(frame, text="Title:", bg="#f0f4f8").grid(row=0, column=0)
title_entry = tk.Entry(frame, width=20)
title_entry.grid(row=0, column=1)

tk.Label(frame, text="Description:", bg="#f0f4f8").grid(row=1, column=0)
desc_entry = tk.Text(frame, width=30, height=3)
desc_entry.grid(row=1, column=1)

tk.Label(frame, text="Status:", bg="#f0f4f8").grid(row=0, column=2)
status_var = tk.StringVar(value="lost")
status_menu = ttk.Combobox(frame, textvariable=status_var, values=["lost", "found"])
status_menu.grid(row=0, column=3)

tk.Label(frame, text="User ID:", bg="#f0f4f8").grid(row=1, column=2)
user_id_entry = tk.Entry(frame, width=10)
user_id_entry.grid(row=1, column=3)

tk.Label(frame, text="Category ID:", bg="#f0f4f8").grid(row=2, column=0)
category_id_entry = tk.Entry(frame, width=10)
category_id_entry.grid(row=2, column=1)

tk.Label(frame, text="Location ID:", bg="#f0f4f8").grid(row=2, column=2)
location_id_entry = tk.Entry(frame, width=10)
location_id_entry.grid(row=2, column=3)

add_btn = tk.Button(frame, text="➕ Add Item", command=add_item, bg="#2b6777", fg="white")
add_btn.grid(row=3, column=0, columnspan=4, pady=10)

# ------------------ ITEMS TABLE ------------------
cols = ("Item ID", "Title", "Status", "Date Posted")
tree = ttk.Treeview(root, columns=cols, show="headings", height=10)
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=150)
tree.pack(pady=10)

fetch_items()

# ------------------ CLAIM SECTION ------------------
claim_frame = tk.Frame(root, bg="#f0f4f8")
claim_frame.pack(pady=10)

tk.Label(claim_frame, text="Your User ID:", bg="#f0f4f8").grid(row=0, column=0)
claimer_id_entry = tk.Entry(claim_frame, width=10)
claimer_id_entry.grid(row=0, column=1, padx=5)

claim_btn = tk.Button(claim_frame, text="📝 Claim Selected Item", command=claim_item, bg="#52ab98", fg="white")
claim_btn.grid(row=0, column=2, padx=10)

# ------------------ CLAIM MANAGEMENT ------------------
admin_frame = tk.Frame(root, bg="#f0f4f8")
admin_frame.pack(pady=10)

tk.Label(admin_frame, text="Claim ID:", bg="#f0f4f8").grid(row=0, column=0)
claim_id_entry = tk.Entry(admin_frame, width=10)
claim_id_entry.grid(row=0, column=1, padx=5)

tk.Button(admin_frame, text="✅ Approve", bg="green", fg="white",
          command=lambda: update_claim("approved")).grid(row=0, column=2, padx=5)
tk.Button(admin_frame, text="❌ Reject", bg="red", fg="white",
          command=lambda: update_claim("rejected")).grid(row=0, column=3, padx=5)

root.mainloop()
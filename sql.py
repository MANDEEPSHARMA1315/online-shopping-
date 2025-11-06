import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ---------- DATABASE ----------
conn = sqlite3.connect("shop.db")
cur = conn.cursor()

cur.execute("CREATE TABLE IF NOT EXISTS Customers(CustID INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT, Email TEXT, Address TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS Products(ProdID INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT, Price REAL, Stock INTEGER)")
cur.execute("CREATE TABLE IF NOT EXISTS Orders(OrderID INTEGER PRIMARY KEY AUTOINCREMENT, CustID INTEGER, ProdID INTEGER, Quantity INTEGER, Total REAL)")
conn.commit()

# ---------- FUNCTIONS ----------
def add_customer():
    name = entry_cname.get()
    email = entry_cemail.get()
    addr = entry_caddr.get()
    
    if name == "" or email == "" or addr == "":
        messagebox.showwarning("Warning", "Fill all fields.")
        return
    
    cur.execute("INSERT INTO Customers(Name, Email, Address) VALUES (?, ?, ?)", (name, email, addr))
    conn.commit()
    messagebox.showinfo("Success", "Customer Added!")
    entry_cname.delete(0, tk.END)
    entry_cemail.delete(0, tk.END)
    entry_caddr.delete(0, tk.END)
    load_customers()

def add_product():
    name = entry_pname.get()
    price = entry_pprice.get()
    stock = entry_pstock.get()
    
    if name == "" or price == "" or stock == "":
        messagebox.showwarning("Warning", "Fill all fields.")
        return
    
    cur.execute("INSERT INTO Products(Name, Price, Stock) VALUES (?, ?, ?)", (name, price, stock))
    conn.commit()
    messagebox.showinfo("Success", "Product Added!")
    entry_pname.delete(0, tk.END)
    entry_pprice.delete(0, tk.END)
    entry_pstock.delete(0, tk.END)
    load_products()

def place_order():
    cust = customer_var.get()
    prod = product_var.get()
    qty = entry_qty.get()

    if cust == "" or prod == "" or qty == "":
        messagebox.showwarning("Warning", "Fill all fields.")
        return
    
    cust_id = cust.split(" - ")[0]
    prod_id = prod.split(" - ")[0]

    cur.execute("SELECT Price, Stock FROM Products WHERE ProdID=?", (prod_id,))
    price, stock = cur.fetchone()

    qty = int(qty)
    if qty > stock:
        messagebox.showerror("Error", "Not enough stock!")
        return

    total = price * qty
    cur.execute("INSERT INTO Orders(CustID, ProdID, Quantity, Total) VALUES (?, ?, ?, ?)", (cust_id, prod_id, qty, total))
    cur.execute("UPDATE Products SET Stock = Stock - ? WHERE ProdID=?", (qty, prod_id))
    conn.commit()

    messagebox.showinfo("Success", f"Order Placed! Total = ₹{total}")
    entry_qty.delete(0, tk.END)
    load_products()

def show_top_selling():
    cur.execute("""
        SELECT Products.Name, SUM(Orders.Quantity) AS Sold 
        FROM Orders JOIN Products ON Orders.ProdID = Products.ProdID
        GROUP BY Orders.ProdID ORDER BY Sold DESC LIMIT 1
    """)
    result = cur.fetchone()
    if result:
        messagebox.showinfo("Top Selling Product", f"Product: {result[0]}\nSold: {result[1]}")
    else:
        messagebox.showinfo("Info", "No orders yet.")

def load_customers():
    customer_var.set("")
    menu = customer_menu["menu"]
    menu.delete(0, "end")
    for row in cur.execute("SELECT CustID, Name FROM Customers"):
        menu.add_command(label=f"{row[0]} - {row[1]}", command=lambda value=f"{row[0]} - {row[1]}": customer_var.set(value))

def load_products():
    product_var.set("")
    menu = product_menu["menu"]
    menu.delete(0, "end")
    for row in cur.execute("SELECT ProdID, Name FROM Products"):
        menu.add_command(label=f"{row[0]} - {row[1]}", command=lambda value=f"{row[0]} - {row[1]}": product_var.set(value))

# ---------- GUI ----------
root = tk.Tk()
root.title("Online Shopping / E-Commerce System")
root.geometry("600x450")

tabControl = ttk.Notebook(root)
tab1 = ttk.Frame(tabControl)
tab2 = ttk.Frame(tabControl)
tab3 = ttk.Frame(tabControl)
tab4 = ttk.Frame(tabControl)
tabControl.add(tab1, text='Add Customer')
tabControl.add(tab2, text='Add Product')
tabControl.add(tab3, text='Place Order')
tabControl.add(tab4, text='Reports')
tabControl.pack(expand=1, fill="both")

# TAB 1: Add Customer
tk.Label(tab1, text="Name:").pack()
entry_cname = tk.Entry(tab1)
entry_cname.pack()

tk.Label(tab1, text="Email:").pack()
entry_cemail = tk.Entry(tab1)
entry_cemail.pack()

tk.Label(tab1, text="Address:").pack()
entry_caddr = tk.Entry(tab1)
entry_caddr.pack()

tk.Button(tab1, text="Add Customer", command=add_customer).pack(pady=10)

# TAB 2: Add Product
tk.Label(tab2, text="Product Name:").pack()
entry_pname = tk.Entry(tab2)
entry_pname.pack()

tk.Label(tab2, text="Price:").pack()
entry_pprice = tk.Entry(tab2)
entry_pprice.pack()

tk.Label(tab2, text="Stock:").pack()
entry_pstock = tk.Entry(tab2)
entry_pstock.pack()

tk.Button(tab2, text="Add Product", command=add_product).pack(pady=10)

# TAB 3: Place Order
customer_var = tk.StringVar(tab3)
product_var = tk.StringVar(tab3)

tk.Label(tab3, text="Select Customer:").pack()
customer_menu = tk.OptionMenu(tab3, customer_var, "")
customer_menu.pack()

tk.Label(tab3, text="Select Product:").pack()
product_menu = tk.OptionMenu(tab3, product_var, "")
product_menu.pack()

tk.Label(tab3, text="Quantity:").pack()
entry_qty = tk.Entry(tab3)
entry_qty.pack()

tk.Button(tab3, text="Place Order", command=place_order).pack(pady=10)

# TAB 4: Report
tk.Button(tab4, text="Show Top Selling Product", command=show_top_selling).pack(pady=20)

# Load dropdowns
load_customers()
load_products()

root.mainloop()
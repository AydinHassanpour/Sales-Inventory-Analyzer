
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox, StringVar

from database.database import initialize_database

from modules.analytics import (
    get_sales_summary,
    get_top_selling_products
)

from modules.inventory import get_inventory_summary

from modules.products import (
    add_product,
    get_all_products,
    get_product_by_id,
    search_products,
    update_product_with_stock,
    delete_product,
    get_low_stock_products
)


class SalesInventoryApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Sales & Inventory Analyzer")
        self.root.geometry("1350x800")
        self.root.minsize(1100, 650)

        self.selected_product_id = None
        self.product_fields = {}

        self.create_layout()

    # ==========================================
    # MAIN LAYOUT
    # ==========================================

    def create_layout(self):

        main_container = tb.Frame(self.root)
        main_container.pack(fill=BOTH, expand=True)

        self.sidebar = tb.Frame(
            main_container,
            bootstyle="secondary",
            width=220
        )
        self.sidebar.pack(side=LEFT, fill=Y)
        self.sidebar.pack_propagate(False)

        tb.Label(
            self.sidebar,
            text="SIA",
            font=("Segoe UI", 26, "bold"),
            bootstyle="inverse-secondary"
        ).pack(pady=(30, 5))

        tb.Label(
            self.sidebar,
            text="Sales & Inventory",
            font=("Segoe UI", 10),
            bootstyle="inverse-secondary"
        ).pack(pady=(0, 30))

        menu_items = [
            "Dashboard",
            "Products",
            "Inventory",
            "Sales",
            "Analytics",
            "Reports"
        ]

        for item in menu_items:
            tb.Button(
                self.sidebar,
                text=f"  {item}",
                bootstyle="secondary",
                width=23,
                command=lambda name=item: self.show_page(name)
            ).pack(pady=5, padx=10)

        tb.Label(
            self.sidebar,
            text="Version 1.0.0",
            bootstyle="inverse-secondary"
        ).pack(side=BOTTOM, pady=20)

        self.content = tb.Frame(
            main_container,
            padding=25
        )
        self.content.pack(
            side=LEFT,
            fill=BOTH,
            expand=True
        )

        self.show_page("Dashboard")

    # ==========================================
    # PAGE NAVIGATION
    # ==========================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def show_page(self, page):

        self.clear_content()

        if page == "Dashboard":
            self.create_dashboard()
            self.refresh_dashboard()

        elif page == "Products":
            self.create_products_page()

        else:
            tb.Label(
                self.content,
                text=page,
                font=("Segoe UI", 25, "bold")
            ).pack(anchor=W, pady=20)

            tb.Label(
                self.content,
                text="This section will be developed in the next steps.",
                font=("Segoe UI", 11)
            ).pack(anchor=W)

    # ==========================================
    # DASHBOARD
    # ==========================================

    def create_dashboard(self):

        header = tb.Frame(self.content)
        header.pack(fill=X, pady=(0, 25))

        tb.Label(
            header,
            text="Dashboard",
            font=("Segoe UI", 25, "bold")
        ).pack(side=LEFT)

        tb.Button(
            header,
            text="Refresh Data",
            bootstyle="info",
            command=self.refresh_dashboard
        ).pack(side=RIGHT)

        self.cards_frame = tb.Frame(self.content)
        self.cards_frame.pack(fill=X, pady=10)

        self.revenue_label = self.create_card(
            self.cards_frame, "Total Revenue", "0", 0
        )

        self.profit_label = self.create_card(
            self.cards_frame, "Gross Profit", "0", 1
        )

        self.orders_label = self.create_card(
            self.cards_frame, "Total Orders", "0", 2
        )

        self.products_label = self.create_card(
            self.cards_frame, "Products in Stock", "0", 3
        )

        lower_frame = tb.Frame(self.content)
        lower_frame.pack(
            fill=BOTH,
            expand=True,
            pady=25
        )

        products_frame = tb.Labelframe(
            lower_frame,
            text="Top Selling Products",
            padding=15
        )
        products_frame.pack(
            side=LEFT,
            fill=BOTH,
            expand=True,
            padx=(0, 10)
        )

        self.top_products_box = tb.Text(
            products_frame,
            height=12,
            font=("Consolas", 10),
            wrap="word"
        )
        self.top_products_box.pack(fill=BOTH, expand=True)
        self.top_products_box.configure(state="disabled")

        alerts_frame = tb.Labelframe(
            lower_frame,
            text="Low Stock Alerts",
            padding=15
        )
        alerts_frame.pack(
            side=LEFT,
            fill=BOTH,
            expand=True,
            padx=(10, 0)
        )

        self.alerts_box = tb.Text(
            alerts_frame,
            height=12,
            font=("Consolas", 10),
            wrap="word"
        )
        self.alerts_box.pack(fill=BOTH, expand=True)
        self.alerts_box.configure(state="disabled")

    def create_card(self, parent, title, value, column):

        card = tb.Frame(
            parent,
            bootstyle="secondary",
            padding=18
        )

        card.grid(
            row=0,
            column=column,
            padx=7,
            sticky="nsew"
        )

        parent.columnconfigure(column, weight=1)

        tb.Label(
            card,
            text=title,
            font=("Segoe UI", 10),
            bootstyle="inverse-secondary"
        ).pack(anchor=W)

        value_label = tb.Label(
            card,
            text=value,
            font=("Segoe UI", 19, "bold"),
            bootstyle="inverse-secondary"
        )
        value_label.pack(anchor=W, pady=(12, 0))

        return value_label

    def refresh_dashboard(self):

        try:
            summary = get_sales_summary()
            inventory = get_inventory_summary()

            self.revenue_label.config(
                text=f"{summary.get('total_revenue', 0):,.0f}"
            )

            self.profit_label.config(
                text=f"{summary.get('total_profit', 0):,.0f}"
            )

            self.orders_label.config(
                text=f"{summary.get('total_orders', 0):,}"
            )

            self.products_label.config(
                text=f"{inventory.get('total_units', 0):,}"
            )

            self.update_top_products()
            self.update_low_stock()

        except Exception as error:
            messagebox.showerror(
                "Dashboard Error",
                f"Could not load dashboard data:\n{error}"
            )

    def update_top_products(self):

        products = get_top_selling_products(limit=10)

        self.top_products_box.configure(state="normal")
        self.top_products_box.delete("1.0", END)

        if not products:
            self.top_products_box.insert(
                END,
                "No sales data available yet."
            )

        else:
            for index, product in enumerate(products, start=1):

                name = product.get("product_name", "Unknown")
                quantity = product.get("total_quantity", 0)

                self.top_products_box.insert(
                    END,
                    f"{index}. {name} | {quantity} units\n\n"
                )

        self.top_products_box.configure(state="disabled")

    def update_low_stock(self):

        products = get_low_stock_products()

        self.alerts_box.configure(state="normal")
        self.alerts_box.delete("1.0", END)

        if not products:
            self.alerts_box.insert(
                END,
                "All products have sufficient stock."
            )

        else:
            for product in products:

                name = product.get("name", "Unknown")
                quantity = product.get("stock_quantity", 0)
                minimum = product.get("min_stock_level", 0)

                self.alerts_box.insert(
                    END,
                    f"WARNING: {name}\n"
                    f"Stock: {quantity} | Minimum: {minimum}\n\n"
                )

        self.alerts_box.configure(state="disabled")

    # ==========================================
    # PRODUCTS PAGE
    # ==========================================

    def create_products_page(self):

        header = tb.Frame(self.content)
        header.pack(fill=X, pady=(0, 20))

        tb.Label(
            header,
            text="Products Management",
            font=("Segoe UI", 25, "bold")
        ).pack(side=LEFT)

        tb.Button(
            header,
            text="Refresh",
            bootstyle="info",
            command=self.refresh_products
        ).pack(side=RIGHT)

        form_frame = tb.Labelframe(
            self.content,
            text="Product Information",
            padding=15
        )
        form_frame.pack(fill=X, pady=(0, 20))

        fields = [
            ("SKU", "sku"),
            ("Product Name", "name"),
            ("Category", "category"),
            ("Purchase Price", "purchase_price"),
            ("Selling Price", "selling_price"),
            ("Current Stock", "stock_quantity"),
            ("Minimum Stock", "min_stock_level")
        ]

        for index, (label_text, field_name) in enumerate(fields):

            column = index % 4
            row = index // 4

            field_container = tb.Frame(form_frame)
            field_container.grid(
                row=row,
                column=column,
                padx=8,
                pady=8,
                sticky="ew"
            )

            tb.Label(
                field_container,
                text=label_text,
                font=("Segoe UI", 9, "bold")
            ).pack(anchor=W, pady=(0, 5))

            entry = tb.Entry(
                field_container,
                width=25
            )
            entry.pack(fill=X)

            self.product_fields[field_name] = entry

        for column in range(4):
            form_frame.columnconfigure(column, weight=1)

        buttons_frame = tb.Frame(form_frame)
        buttons_frame.grid(
            row=2,
            column=0,
            columnspan=4,
            sticky=E,
            pady=(12, 0)
        )

        tb.Button(
            buttons_frame,
            text="Add Product",
            bootstyle="success",
            command=self.add_product_action
        ).pack(side=LEFT, padx=5)

        tb.Button(
            buttons_frame,
            text="Update Selected",
            bootstyle="warning",
            command=self.update_product_action
        ).pack(side=LEFT, padx=5)

        tb.Button(
            buttons_frame,
            text="Delete Selected",
            bootstyle="danger",
            command=self.delete_product_action
        ).pack(side=LEFT, padx=5)

        tb.Button(
            buttons_frame,
            text="Clear Form",
            bootstyle="secondary",
            command=self.clear_product_form
        ).pack(side=LEFT, padx=5)

        # SEARCH BAR

        search_frame = tb.Frame(self.content)
        search_frame.pack(fill=X, pady=(0, 12))

        tb.Label(
            search_frame,
            text="Search Products:",
            font=("Segoe UI", 10, "bold")
        ).pack(side=LEFT, padx=(0, 10))

        self.search_var = StringVar()

        self.search_entry = tb.Entry(
            search_frame,
            textvariable=self.search_var,
            width=40
        )
        self.search_entry.pack(side=LEFT)

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_products()
        )

        tb.Button(
            search_frame,
            text="Clear Search",
            bootstyle="secondary",
            command=self.clear_search
        ).pack(side=LEFT, padx=8)

        # PRODUCTS TABLE

        table_frame = tb.Labelframe(
            self.content,
            text="Product List",
            padding=10
        )
        table_frame.pack(fill=BOTH, expand=True)

        columns = (
            "id",
            "sku",
            "name",
            "category",
            "purchase_price",
            "selling_price",
            "stock_quantity",
            "min_stock_level"
        )

        self.products_tree = tb.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            bootstyle="info",
            height=14
        )

        headings = {
            "id": "ID",
            "sku": "SKU",
            "name": "Product Name",
            "category": "Category",
            "purchase_price": "Purchase Price",
            "selling_price": "Selling Price",
            "stock_quantity": "Stock",
            "min_stock_level": "Min Stock"
        }

        widths = {
            "id": 50,
            "sku": 110,
            "name": 190,
            "category": 120,
            "purchase_price": 120,
            "selling_price": 120,
            "stock_quantity": 80,
            "min_stock_level": 90
        }

        for column in columns:

            self.products_tree.heading(
                column,
                text=headings[column]
            )

            self.products_tree.column(
                column,
                width=widths[column],
                anchor=CENTER
            )

        vertical_scroll = tb.Scrollbar(
            table_frame,
            orient=VERTICAL,
            command=self.products_tree.yview
        )

        horizontal_scroll = tb.Scrollbar(
            table_frame,
            orient=HORIZONTAL,
            command=self.products_tree.xview
        )

        self.products_tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.products_tree.pack(
            side=TOP,
            fill=BOTH,
            expand=True
        )

        vertical_scroll.pack(
            side=RIGHT,
            fill=Y
        )

        horizontal_scroll.pack(
            side=BOTTOM,
            fill=X
        )

        self.products_tree.bind(
            "<<TreeviewSelect>>",
            self.on_product_select
        )

        self.refresh_products()

    # ==========================================
    # PRODUCT FORM HELPERS
    # ==========================================

    def clear_product_form(self):

        for entry in self.product_fields.values():
            entry.delete(0, END)

        self.product_fields["stock_quantity"].insert(0, "0")
        self.product_fields["min_stock_level"].insert(0, "5")

        self.selected_product_id = None

        if hasattr(self, "products_tree"):
            self.products_tree.selection_remove(
                self.products_tree.selection()
            )

    def get_product_form_data(self):

        sku = self.product_fields["sku"].get().strip()
        name = self.product_fields["name"].get().strip()
        category = self.product_fields["category"].get().strip()

        try:
            purchase_price = int(
                self.product_fields["purchase_price"].get() or 0
            )

            selling_price = int(
                self.product_fields["selling_price"].get() or 0
            )

            stock_quantity = int(
                self.product_fields["stock_quantity"].get() or 0
            )

            min_stock_level = int(
                self.product_fields["min_stock_level"].get() or 0
            )

        except ValueError:
            raise ValueError(
                "Prices and stock values must be valid whole numbers."
            )

        if purchase_price < 0 or selling_price < 0:
            raise ValueError("Prices cannot be negative.")

        if stock_quantity < 0 or min_stock_level < 0:
            raise ValueError("Stock values cannot be negative.")

        return {
            "sku": sku,
            "name": name,
            "category": category,
            "purchase_price": purchase_price,
            "selling_price": selling_price,
            "stock_quantity": stock_quantity,
            "min_stock_level": min_stock_level
        }

    # ==========================================
    # ADD PRODUCT
    # ==========================================

    def add_product_action(self):

        try:
            data = self.get_product_form_data()

            add_product(
                sku=data["sku"],
                name=data["name"],
                category=data["category"],
                purchase_price=data["purchase_price"],
                selling_price=data["selling_price"],
                stock_quantity=data["stock_quantity"],
                min_stock_level=data["min_stock_level"]
            )

            messagebox.showinfo(
                "Success",
                "Product added successfully!"
            )

            self.clear_product_form()
            self.refresh_products()

        except Exception as error:
            messagebox.showerror(
                "Add Product Error",
                str(error)
            )

    # ==========================================
    # UPDATE PRODUCT - ATOMIC TRANSACTION
    # ==========================================

    def update_product_action(self):

        if self.selected_product_id is None:
            messagebox.showwarning(
                "Select Product",
                "Please select a product from the table first."
            )
            return

        try:
            data = self.get_product_form_data()

            result = update_product_with_stock(
                product_id=self.selected_product_id,
                sku=data["sku"],
                name=data["name"],
                category=data["category"],
                purchase_price=data["purchase_price"],
                selling_price=data["selling_price"],
                stock_quantity=data["stock_quantity"],
                min_stock_level=data["min_stock_level"]
            )

            messagebox.showinfo(
                "Success",
                "Product updated successfully!\n\n"
                f"Previous stock: {result['old_stock']}\n"
                f"New stock: {result['new_stock']}\n"
                f"Stock difference: {result['stock_change']:+}"
            )

            self.clear_product_form()
            self.refresh_products()

        except Exception as error:
            messagebox.showerror(
                "Update Product Error",
                str(error)
            )

    # ==========================================
    # DELETE PRODUCT
    # ==========================================

    def delete_product_action(self):

        if self.selected_product_id is None:
            messagebox.showwarning(
                "Select Product",
                "Please select a product from the table first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this product?\n\n"
            "The product will be hidden, but its sales history "
            "will be preserved."
        )

        if not confirm:
            return

        try:
            success = delete_product(self.selected_product_id)

            if success:
                messagebox.showinfo(
                    "Success",
                    "Product deleted successfully!"
                )

                self.clear_product_form()
                self.refresh_products()

            else:
                messagebox.showwarning(
                    "Not Found",
                    "The selected product could not be found."
                )

        except Exception as error:
            messagebox.showerror(
                "Delete Product Error",
                str(error)
            )

    # ==========================================
    # PRODUCT SEARCH AND TABLE
    # ==========================================

    def refresh_products(self):

        if not hasattr(self, "products_tree"):
            return

        try:
            keyword = self.search_var.get().strip()

            if keyword:
                products = search_products(keyword)
            else:
                products = get_all_products()

            for item in self.products_tree.get_children():
                self.products_tree.delete(item)

            for product in products:

                self.products_tree.insert(
                    "",
                    END,
                    iid=str(product["id"]),
                    values=(
                        product["id"],
                        product["sku"],
                        product["name"],
                        product["category"] or "",
                        f"{product['purchase_price']:,}",
                        f"{product['selling_price']:,}",
                        product["stock_quantity"],
                        product["min_stock_level"]
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Products Error",
                str(error)
            )

    def clear_search(self):

        self.search_var.set("")
        self.refresh_products()

    # ==========================================
    # SELECT PRODUCT
    # ==========================================

    def on_product_select(self, event):

        selection = self.products_tree.selection()

        if not selection:
            return

        product_id = int(selection[0])

        try:
            product = get_product_by_id(product_id)

            if not product:
                return

            self.selected_product_id = product_id

            fields = {
                "sku": product["sku"],
                "name": product["name"],
                "category": product["category"] or "",
                "purchase_price": str(product["purchase_price"]),
                "selling_price": str(product["selling_price"]),
                "stock_quantity": str(product["stock_quantity"]),
                "min_stock_level": str(product["min_stock_level"])
            }

            for field_name, value in fields.items():

                entry = self.product_fields[field_name]

                entry.delete(0, END)
                entry.insert(0, value)

        except Exception as error:
            messagebox.showerror(
                "Selection Error",
                str(error)
            )


# ==========================================
# APPLICATION START
# ==========================================

if __name__ == "__main__":

    initialize_database()

    root = tb.Window(themename="darkly")

    app = SalesInventoryApp(root)

    root.mainloop()

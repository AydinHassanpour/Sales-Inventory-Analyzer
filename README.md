# Sales & Inventory Analyzer

A Python-based desktop application for managing products, tracking inventory, recording sales, and analyzing business performance.

Built with Python, SQLite, and ttkbootstrap, this application provides a modern dark-themed graphical interface designed for small businesses.

## Application Screenshot

![Sales & Inventory Analyzer Dashboard](screenshots/dashboard.webp)

## Features

### Product Management
- Add new products
- Edit product information
- Search and retrieve products
- Soft-delete products
- Identify low-stock products

### Inventory Management
- Track product stock levels
- Adjust inventory quantities
- Record stock movements
- View inventory movement history
- Maintain inventory consistency

### Sales Management
- Create sales transactions
- Add multiple products to a sale
- Automatically update inventory after sales
- Prevent sales exceeding available stock
- Cancel sales and restore inventory

### Sales Analytics
- Daily sales reports
- Monthly sales reports
- Yearly sales reports
- Custom date-range reports
- Revenue summaries
- Best-selling products
- Highest-revenue products

### User Interface
- Modern dark-themed interface
- Dashboard with business statistics
- Organized navigation
- Built with ttkbootstrap and Tkinter

## Technologies

- **Python** – Core programming language
- **SQLite** – Database management
- **Tkinter** – Desktop graphical interface
- **ttkbootstrap** – Modern UI styling
- **Pillow** – Image processing
- **Unittest** – Automated testing

## Project Structure

```text
Sales-Inventory-Analyzer/
│
├── database/
│   └── database.py
│
├── modules/
│   ├── analytics.py
│   ├── inventory.py
│   ├── products.py
│   └── sales.py
│
├── screenshots/
│   └── dashboard.webp
│
├── tests/
│   ├── test_analytics.py
│   ├── test_database.py
│   ├── test_inventory.py
│   ├── test_products.py
│   └── test_sales.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/AydinHassanpour/Sales-Inventory-Analyzer.git
```

### 2. Navigate to the project directory

```bash
cd Sales-Inventory-Analyzer
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python main.py
```

## Running Tests

The project includes automated unit tests covering database operations, product management, inventory management, sales processing, and analytics.

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

**Current test status:** 40 tests passed successfully.

## Database

The application uses SQLite for local data storage.

The database is initialized and managed by the application.

## Project Status

The current version includes:

- Product management
- Inventory tracking
- Sales processing
- Sales analytics
- Automated unit tests
- Dark-themed graphical interface

The project is under continuous development, with additional features and improvements planned for future releases.

## Author

**Aydin Hassanpour**

- GitHub: [AydinHassanpour](https://github.com/AydinHassanpour)
- LinkedIn: [Connect on LinkedIn](https://www.linkedin.com/in/aydin-hassanpour/)

---

If you find this project useful, feel free to explore the repository and give it a star!
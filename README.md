# Sales & Inventory Analyzer

A Python-based desktop application for managing products, tracking inventory, recording sales, and analyzing business performance.

Built with Python, SQLite, and ttkbootstrap, this project provides a modern dark-themed graphical interface for small businesses.

## Features

### Product Management
- Add new products
- Edit product information
- Search and retrieve products
- Soft-delete products
- Identify low-stock products

### Inventory Management
- Track stock levels
- Adjust inventory quantities
- Record stock movements
- View inventory movement history
- Maintain stock consistency

### Sales Management
- Create sales transactions
- Add multiple products to a sale
- Automatically update inventory after sales
- Prevent sales exceeding available stock
- Cancel sales and restore inventory

### Sales Analytics
- Daily, monthly, and yearly sales reports
- Custom date-range reports
- Revenue summaries
- Best-selling products
- Highest-revenue products

### User Interface
- Modern dark theme
- Desktop graphical interface
- Built with ttkbootstrap and Tkinter

## Technologies

- Python
- SQLite
- Tkinter
- ttkbootstrap
- Pillow
- Unittest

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
├── tests/
│   ├── test_analytics.py
│   ├── test_database.py
│   ├── test_inventory.py
│   ├── test_products.py
│   └── test_sales.py
│
├── exports/
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/AydinHassanpour/Sales-Inventory-Analyzer.git
```

2. Navigate to the project directory:

```bash
cd Sales-Inventory-Analyzer
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment.

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
python main.py
```

## Running Tests

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

## Database

The application uses SQLite
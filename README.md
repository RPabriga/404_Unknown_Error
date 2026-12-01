# 404_Unknown_Error

# CreepyPasta Hub

A desktop marketplace for horror authors and readers, built with **Python, PyQt6, and SQLite** using object-oriented programming.

Authors publish creepypasta, horror, paranormal, and psychological stories and sell merchandise for them. Readers buy digital copies, printed copies, or merch. Every payment, receipt, and earning is saved in a local SQLite database.

**Team:** 404:Unknown (Louie Jay Cinco and Reece Patrick Pabriga)
**Course:** CS 26 – Software Development Fundamentals, Exam 3

---

## Features

- Publish a work with a genre, a story format, and an optional Featured listing
- Add merch (T-Shirt, Mug, Poster) to your own works, with a minimum price for each type
- Browse every published work and its merch in a catalog
- Buy a digital copy, printed copy, or merch item with bulk discounts, shipping, and change
- Pay in one or more cash amounts, or cancel the payment
- Receipt for every payment
- Author earnings report
- Edit a work's title or genre, change a merch price, and delete merch or works (with confirmation)
- All data is kept between runs in `creepypasta.db`

---

## Requirements

- Python 3.9 or newer
- PyQt6
- A desktop environment (the program opens a window)

SQLite is included with Python, so nothing else needs to be installed.

---

## Installation

1. **Get the code.** Clone the repository, or download it as a ZIP and extract it.

   ```bash
   git clone <your-repository-url>
   cd <your-repository-folder>
   ```

2. **(Optional) Create a virtual environment.**

   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # macOS / Linux
   ```

3. **Install PyQt6.**

   ```bash
   pip install PyQt6
   ```

---

## Running the Program

Open a terminal in the project folder (the one that contains `main.py`) and run:

```bash
python main.py
```

The window opens with four tabs. On the first run, the program creates `creepypasta.db` in the same folder. To start fresh, close the program and delete that file.

---

## How to Use

### 1. Publish a work

1. Open the **Publish a work** tab.
2. Type the **author name** and the **title**, then choose a **genre** and a **story format**.
3. Tick **Featured** if you want the extra listing (the fee label updates right away).
4. Click **Publish and pay**.
5. In the payment dialog, type the cash amount and click **Add cash** (or press Enter). You can pay in several amounts. The dialog closes when the total is covered.
6. A receipt shows the total, cash paid, and change.

### 2. Add merch to your work

1. Open the **My works** tab.
2. Type your author name and click **Load my works** (capital letters do not matter).
3. Click one of your works in the table.
4. Click **Add merch**, choose the merch type, and enter a selling price (it cannot be below the minimum for that type).
5. Pay the set-up fee in the payment dialog.

### 3. Manage your works

In **My works**, load your works, select a row, then use the buttons:

| Button | What it does |
|---|---|
| **Earnings report** | Shows your earnings, number of works, and copies/items sold |
| **Change title** / **Change genre** | Updates the selected work |
| **Change merch price** | Updates the price of one merch item (not below the minimum) |
| **Delete merch** | Removes one merch item after confirmation (no refund) |
| **Delete work** | Removes the work and its merch after confirmation (no refund) |

You can only change works that belong to the author name you typed.

### 4. Browse the catalog

The **Catalog** tab lists every published work with its author, genre, format, sold count, and merch. It is read-only. To buy something, go to the **Buy** tab.

### 5. Buy as a reader

1. Open the **Buy** tab.
2. Choose a **work**, an **item** (digital copy, printed copy, or merch), and a **quantity** from 1 to 50.
3. The order summary and total update as you change the choices.
4. Click **Buy and pay** and pay in the payment dialog.
5. A receipt shows the total and your change.

---

## Pricing and Rules

| Rule | Value |
|---|---|
| Publishing fee | Short story PHP 150.00, multi-chapter story PHP 300.00 |
| Featured listing | + PHP 100.00 |
| Merch set-up fee | PHP 300.00 per merch item |
| Lowest merch price | T-Shirt PHP 350.00, Mug PHP 250.00, Poster PHP 150.00 |
| Digital copy | PHP 50.00 |
| Printed copy | PHP 250.00 |
| Bulk discount | 10% for 5–9 items, 15% for 10 or more |
| Shipping (printed copies and merch) | PHP 80.00, free when the discounted amount is PHP 1,500.00 or more |
| Platform commission | 10% of the discounted amount (shipping not included) |
| Limits | Up to 50 items per order; amounts up to PHP 1,000,000 |

Fixed values are in `config.py`. The discount thresholds are in `Order.discount_rate` in `models.py`.

---

## Running the Tests

The automated tests use Python's built-in `unittest` module. They use in-memory databases, so they never change `creepypasta.db`. Run them from the project folder:

```bash
python -m unittest discover -v tests         # all 25 tests
python -m unittest tests.test_gui_smoke -v   # only the 8 GUI smoke tests
```

| File | Tests | What it checks |
|---|---|---|
| `tests/test_logic.py` | 17 | Pricing rules, validation, service layer, SQLite constraints, rollback, ownership, persistence |
| `tests/test_gui_smoke.py` | 8 | The real tabs and slots, run without showing a window (dialogs are replaced with fake answers) |

---

## Project Structure

```text
.
├── main.py             # program start-up
├── config.py           # fees, prices, limits, genres, merch names, database file name
├── models.py           # OOP classes: Product family, Work, Order, Receipt
├── database.py         # SQLite connection, schema, and transactions
├── services.py         # MarketplaceService: business logic joining models and database
├── gui.py              # PyQt6 window, tabs, and payment dialog
├── tests/
│   ├── __init__.py
│   ├── test_logic.py
│   └── test_gui_smoke.py
└── creepypasta.db      # created automatically on the first run
```

**How the layers work together:** the GUI collects input and shows results, `services.py` applies the business rules and saves data, `models.py` holds the rule-checking classes, and `database.py` handles SQLite and transactions (commit on success, rollback on any failure).

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'PyQt6'` | Run `pip install PyQt6` (inside your virtual environment, if you use one) |
| The window does not open on a server or in a container | The program needs a desktop environment. Run it on your own computer. |
| A "Database error" message appears at start-up | Make sure the folder is writable, or delete `creepypasta.db` and run again |
| `ModuleNotFoundError` when running tests | Run the test command from the project folder, not from inside `tests/` |
| Manual test T1 expects an empty catalog | Delete `creepypasta.db` before starting |

---

## Limitations

- No login: an author is identified only by the name typed in
- Money is stored as `REAL` and rounded to two decimals (an accounting system should use whole centavos)
- No stock limits for printed copies or merch
- The platform revenue and receipt history are saved in the database, but there is no screen to view them yet
- Built for a single user on one computer

---

## Documentation

Full technical documentation (class design, database schema, CRUD operations, GUI integration, and test results) is in `CS26_Exam3_Cinco_Pabriga.md`.

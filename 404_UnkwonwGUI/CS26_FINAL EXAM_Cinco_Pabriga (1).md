x`# 404:Unknown (Creepypasta Hub) – Technical Documentation
## CS 26 Exam 3: Object-Oriented Programming, SQLite, and PyQt6 Desktop Application

## 1. Project Information

| Field | Details |
|---|---|
| Project title | 404:Unknown – a desktop marketplace for horror authors and readers |
| Team name | 404:Unknown |
| Student(s) | Louie Jay Cinco, Reece Patrick Pabriga |
| Course / section | CS 26 – Software Development Fundamentals, Section 3573 |
| Examination | Exam 3 – Technical Documentation (Weeks 6–7) |
| Development tools | Python 3, VS Code, SQLite (`sqlite3` standard library module), PyQt6, `unittest` |
| Python / PyQt6 versions |Python 3.13.5 / PyQt6 6.12.1 |
| Database file | `creepypasta.db` (created automatically on the first run) |
| Submission date | December 1, 2026 |

## 2. System Overview and Objectives

### 2.1 Problem Description

Independent authors of creepypasta, horror, paranormal, and psychological stories have no simple way to earn from their work or to sell related items such as shirts, mugs, and posters. A platform owner who runs such a marketplace must also keep track of the money that comes in: publishing fees, merchandise set-up fees, sales commissions, and shipping. Doing this on paper or in a spreadsheet easily leads to calculation mistakes (especially with discounts and free-shipping rules), lost records, and authors editing things that do not belong to them.

**404:Unknown** solves this with a desktop application. Authors publish works and set up merchandise, readers buy digital copies, printed copies, or merchandise, and every transaction is saved in an SQLite database. The business rules are the same as in our earlier console version (Exam 2). In this version we organized them into classes (OOP), saved the data in a real database instead of a text file, and replaced the typed menu with a PyQt6 graphical interface.

### 2.2 Intended Users

- **Authors:** publish works, add merchandise to their own works, change or delete their own works, and view their earnings.
- **Readers:** browse the catalog and buy a digital copy, a printed copy, or merchandise.
- **Platform owner:** the platform's income (fees, commission, shipping) is accumulated in the database. A screen for viewing it is **not yet part of the GUI** (see Section 9).

### 2.3 Objectives

1. Represent products, works, orders, and receipts as classes so that every business rule (fees, minimum merch price, bulk discount, shipping, commission) is calculated in one place. *Evidence: T2, T6, T7, T8, AT-01–AT-07.*
2. Store authors, works, merchandise, receipts, and revenue in SQLite and support create, read, update, and delete operations. *Evidence: T2, T6, T11, T12, T14, AT-13–AT-15.*
3. Provide a PyQt6 interface with four tabs, a payment dialog, and message boxes that connect user actions to the application logic through signals and slots. *Evidence: T1–T14, AT-18–AT-25.*
4. Protect the data: check input before asking for payment, use parameterized SQL, save each transaction atomically (all or nothing), and let authors change only their own works. *Evidence: T3, T5, T10, AT-09, AT-10, AT-11, AT-17.*
5. Test the system with 14 manual GUI test cases and 25 automated unit tests (17 for the model, service, and database layers and 8 headless GUI smoke tests). *Evidence: Section 8.*

### 2.4 Business Rules Used by the System

All fixed values are constants in `config.py`, except the bulk-discount thresholds, which are written inside `Order.discount_rate` in `models.py`.

| Rule | Value | Where defined |
|---|---|---|
| Publishing fee: short story | PHP 150.00 | `PUBLISHING_FEES[0]` |
| Publishing fee: multi-chapter story | PHP 300.00 | `PUBLISHING_FEES[1]` |
| Featured listing add-on | PHP 100.00 | `FEATURED_FEE` |
| Merch set-up fee (each merch item) | PHP 300.00 | `MERCH_SETUP_FEE` |
| Lowest merch selling price | T-Shirt 350.00, Mug 250.00, Poster 150.00 | `MERCH_MIN_PRICES` |
| Digital copy price | PHP 50.00 | `DIGITAL_PRICE` |
| Printed copy price | PHP 250.00 | `PRINT_PRICE` |
| Bulk discount | 10% for 5–9 items, 15% for 10 or more | `Order.discount_rate` |
| Shipping (printed copies and merch) | PHP 80.00, free when the discounted amount is PHP 1,500.00 or more | `SHIPPING_FEE`, `FREE_SHIPPING_MIN` |
| Platform commission | 10% of the discounted amount (shipping is not included) | `COMMISSION_RATE` |
| Limits | At most 50 items per order; amounts up to PHP 1,000,000 | `MAX_QUANTITY`, `MAX_AMOUNT` |

## 3. Functional Requirements and Workflow

### 3.1 Functional Requirements

| ID | Requirement | Where implemented | Status | Evidence |
|---|---|---|---|---|
| FR-01 | Publish a work with a genre, a story format, an optional Featured listing, and payment of the fee | `PublishTab.publish()`, `MarketplaceService.publish_work()` | Implemented | T2, T3, T4 |
| FR-02 | Add merchandise to an author's own work, at or above the minimum price, after paying the set-up fee | `MyWorksTab.add_merch()`, `MarketplaceService.add_merch()` | Implemented | T6 |
| FR-03 | Browse all works and their merchandise | `CatalogTab.refresh()` | Implemented | T1, T2 |
| FR-04 | Buy a digital copy, printed copy, or merch item with bulk discount and shipping | `BuyTab.buy()`, `MarketplaceService.buy()`, `Order` | Implemented | T7, T8 |
| FR-05 | Pay in one or more cash amounts, receive change, or cancel | `PaymentDialog` | Implemented | T4, T5 |
| FR-06 | Create and show a receipt for every payment | `Receipt`, `show_receipt()` | Implemented | T2, T4, T6, T7, T8 |
| FR-07 | Show an author's earnings report | `MyWorksTab.show_report()`, `MarketplaceService.author_report()` | Implemented | T9, T10, T13 |
| FR-08 | Update a work's title or genre and a merch item's price | `MyWorksTab.edit_title()`, `edit_genre()`, `edit_price()` | Implemented | T11 |
| FR-09 | Delete a merch item or a work, with confirmation | `MyWorksTab.delete_merch()`, `delete_work()` | Implemented | T12, T13 |
| FR-10 | Keep all records between runs | SQLite file `creepypasta.db` | Implemented | T14 |
| FR-11 | Show understandable error messages | `ValidationError`, `DatabaseError`, `show_error()` | Implemented | T3, T5, T10 |

**Planned enhancements (not implemented):**

| ID | Enhancement | Current state |
|---|---|---|
| FR-P1 | Screen showing the platform's revenue | `MarketplaceService.revenue_summary()` and `stats()` exist, but no screen in `gui.py` calls them |
| FR-P2 | Screen listing past receipts | `MarketplaceService.list_receipts()` exists, but no screen calls it |
| FR-P3 | Stock limits for printed copies and merchandise | Not implemented; these items never sell out |
| FR-P4 | Author login | Not implemented; an author is identified only by the name typed in |

### 3.2 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Author, title, genre, story format, Featured choice, cash | Build a `Work` (validates the text), compute the fee, take payment, save work, fee, and receipt in one transaction | Work added to the catalog, receipt, status-bar message |
| Author name, selected work, merch type, price, cash | Check ownership and the minimum price, take the set-up fee, save the merch item and receipt | Merch shown under the work in the catalog, receipt |
| Work, item, quantity, cash | Build an `Order` (discount, shipping, total, commission), take payment, update revenue, author earnings, and sold count, save receipt | Order summary, receipt with change, updated catalog |
| Author name | Query the author, works, and earnings | Earnings report window |
| New title, genre, or price; delete confirmation | Check ownership, validate, update or delete rows | Updated or reduced tables, status-bar message |

### 3.3 Workflow: A Reader Buys Five Printed Copies

This workflow follows test case T7 and shows how the GUI, the classes, and the database cooperate.

1. The reader opens the **Buy** tab. `BuyTab.refresh()` fills the work list from `service.list_works()`.
2. The reader selects Work #2. `load_products()` calls `service.products_for_work(2)`, which returns a `DigitalCopy`, a `PrintedCopy`, and one `MerchItem` for each merch row of that work.
3. The reader chooses **Printed copy** and sets the quantity to 5. `update_summary()` builds `Order(PrintedCopy, 5)` and shows the subtotal PHP 1,250.00, a 10% discount of PHP 125.00, PHP 80.00 shipping, and a total of PHP 1,205.00. The shipping amount comes from the polymorphic call `product.shipping(net_amount)`.
4. The reader clicks **Buy and pay**. `BuyTab.buy()` calls `collect_payment()`, which opens a `PaymentDialog`. The reader pays PHP 2,000; the dialog closes and returns the cash paid.
5. `MarketplaceService.buy()` loads the work, builds the `Order` again (this re-validates the quantity), and checks that the cash covers the total.
6. Inside **one database transaction**, the service adds the commission (PHP 112.50) and the shipping (PHP 80.00) to the `revenue` table, adds the author's share (PHP 1,012.50) to `authors.earnings`, adds 5 to `works.sold`, and saves the `Receipt`.
7. The transaction is committed and the service returns the order and the receipt. If any step had failed, everything would have been rolled back.
8. The GUI shows the thank-you message in the status bar and the receipt in a message box (change PHP 795.00), then emits `data_changed`. `MainWindow.refresh_all()` reloads every tab so the catalog shows the new sold count.

### 3.4 Validation and How Errors Are Shown

| Situation | Checked in | Message | How the user sees it |
|---|---|---|---|
| Blank author name or title | `Work` setters | “Author name cannot be blank.” / “Title cannot be blank.” | Warning box “Cannot continue”; the payment dialog does not open (T3) |
| Invalid genre or story format | `Work` | “Choose a valid genre.” / “Choose a valid story format.” | Warning box |
| Cash is not a number | `PaymentDialog.add_cash()` | “Please type numbers only, for example: 500” | Message label under the cash box (T5) |
| Cash is zero, negative, `nan`, `inf`, or above the maximum | `PaymentDialog.add_cash()` | “The payment must be more than zero.” | Label under the cash box |
| Payment cancelled | `collect_payment()` returns `None` | “Payment cancelled. No transaction was made.” | Status bar (T5) |
| Cash less than the total (safety net) | `MarketplaceService._check_cash()` | “The cash paid is less than the total.” | Warning box |
| Merch price below the minimum | Price dialog limits, `MerchItem.set_price()` | “The Mug price must be at least PHP 250.00.” | Warning box |
| Quantity outside 1–50 | `QSpinBox` range, `Order` | “Quantity must be from 1 to 50.” | Spin box stops at the limits; warning box otherwise |
| Author not found | `MarketplaceService.author_report()` | “No author found with that name.” | Warning box (T10) |
| Editing another author's work | `MarketplaceService._own_work()` | “You can only choose your own works.” | Warning box |
| No work selected in the table | `MyWorksTab._selected_work_id()` | “Select one of your works in the table first.” | Warning box |
| Work does not exist | `MarketplaceService.buy()` | “That work does not exist.” | Warning box |
| Deletion declined | `QMessageBox.question` | “Cancelled. Nothing was deleted.” | Status bar (T12) |
| SQLite problem | `Database` | “Database error, nothing was saved: …” | Warning box |

## 4. OOP Design

### 4.1 Classes, Attributes, and Methods

The program is organized in layers. Each layer only talks to the one below it, so a rule can be changed in one place.

```text
gui.py        MainWindow ── PublishTab, MyWorksTab, CatalogTab, BuyTab, PaymentDialog
                  │  (every tab is a Tab, which is a QWidget)
                  ▼
services.py   MarketplaceService ── business operations (publish, buy, update, delete ...)
                  │                          │
                  ▼                          ▼
models.py     Work, Order, Receipt,      database.py   Database
              Product ─┬─ DigitalCopy                   (SQLite connection,
                       └─ PhysicalProduct               schema, transactions)
                            ├─ PrintedCopy
                            └─ MerchItem
config.py     fixed settings used by all of the above
```

**Class relationships.** `DigitalCopy` and `PhysicalProduct` inherit from `Product`; `PrintedCopy` and `MerchItem` inherit from `PhysicalProduct`. An `Order` *has a* `Product` and a quantity. `MarketplaceService` *has a* `Database` and creates `Work`, `Order`, `MerchItem`, and `Receipt` objects. Each GUI tab *has a* `MarketplaceService`. `MainWindow` *has* the four tabs.

**Why the layers exist.** The model classes contain the rules and know nothing about SQLite or PyQt. `Database` only handles the connection and transactions. `MarketplaceService` combines the two: it asks the models to validate and calculate, then saves the result. The GUI only collects input and shows output. This is why the pricing rules from the console version could be reused as they were, and why we could test the rules without opening a window (Section 8.3).

| Class | Module | Key attributes | Important methods | Responsibility |
|---|---|---|---|---|
| `ValidationError` | `models.py` | inherits `Exception` | – | Signals that input or an operation breaks a business rule |
| `Product` (abstract) | `models.py` | `_name`, `_unit_price` | `name`, `unit_price` (properties); abstract `is_physical` and `shipping()` | Common interface of everything a reader can buy |
| `DigitalCopy` | `models.py` | inherited | `is_physical` returns `False`; `shipping()` returns `0.0` | A digital copy that is never shipped |
| `PhysicalProduct` | `models.py` | inherited | `is_physical` returns `True`; `shipping(net_amount)` | Shared shipping rule of printed copies and merch |
| `PrintedCopy` | `models.py` | inherited | constructor | A printed copy sold at `PRINT_PRICE` |
| `MerchItem` | `models.py` | `merch_id`, `work_id`, inherited fields | `minimum_price()` (static), `set_price()` | Merch with its own price, never below the minimum for its type |
| `Work` | `models.py` | `work_id`, `_author`, `_title`, `_genre`, `_format`, `featured`, `sold` | property setters, `publishing_fee()` | A published story whose text fields are validated |
| `Order` | `models.py` | `product`, `quantity` | properties `subtotal`, `discount_rate`, `discount`, `net_amount`, `shipping`, `total`, `commission`, `author_share` | All the money rules of one purchase |
| `Receipt` | `models.py` | `receipt_id`, `receipt_type`, `description`, `total`, `cash_paid`, `change`, `discount`, `discount_rate` | `format()` | The result of one payment |
| `DatabaseError` | `database.py` | inherits `Exception` | – | Wraps `sqlite3` errors in a readable message |
| `Database` | `database.py` | `conn` | `transaction()`, `query()`, `close()` | Opens the file, creates the tables, runs transactions |
| `MarketplaceService` | `services.py` | `db` | see Section 7 | Business operations that combine models and database |
| `PaymentDialog` | `gui.py` | `total`, `paid`, `info`, `cash`, `message` | `add_cash()` | Collects cash in one or more amounts |
| `Tab` | `gui.py` | `service`; signals `data_changed`, `message` | `refresh()` | Base class of all tabs |
| `PublishTab` | `gui.py` | author, title, genre, format, featured, fee label | `update_fee()`, `publish()` | Form for publishing a work |
| `MyWorksTab` | `gui.py` | `author`, `author_edit`, `table` | `load_works()`, `show_report()`, `add_merch()`, `edit_title()`, `edit_genre()`, `edit_price()`, `delete_work()`, `delete_merch()` | An author's works: report, merch, update, delete |
| `CatalogTab` | `gui.py` | `table` | `refresh()` | Read-only list of all works |
| `BuyTab` | `gui.py` | `products`, `work_box`, `product_box`, `quantity`, `summary`, `total_label` | `refresh()`, `load_products()`, `update_summary()`, `buy()` | Reader's purchase form |
| `MainWindow` | `gui.py` | `tabs`, `pages` | `refresh_all()` | Holds the tabs and the status bar |

### 4.2 Objects, Constructors, Encapsulation, Inheritance, and Polymorphism

#### Objects and constructors

A class describes a kind of object; an object is one instance of it. The constructor `__init__()` sets the starting values. A subclass constructor calls `super().__init__()` so the parent sets up the shared attributes first.

```python
class Product(ABC):
    def __init__(self, name, unit_price):
        self._name = name
        self._unit_price = float(unit_price)
```

```python
class PrintedCopy(PhysicalProduct):
    def __init__(self):
        super().__init__("Printed copy", config.PRINT_PRICE)
```

Objects are created while the program runs. For example, `MarketplaceService.products_for_work()` builds the list of things a reader can buy for one work:

```python
products = [DigitalCopy(), PrintedCopy()]
for row in self.list_merch(work_id):
    products.append(MerchItem(row["name"], row["price"], row["merch_id"], work_id))
```

Each row in the `merch_items` table becomes a `MerchItem` object, so the database data and the business rules meet in the object.

#### Encapsulation

Attributes such as `_name`, `_unit_price`, and `_title` start with an underscore, which is Python's convention for “internal, do not set directly.” Other code reads them through properties, and values can only be changed through setters or methods that validate them. A `Work` cannot get a blank title, and a `MerchItem` cannot get a price below its minimum:

```python
    @title.setter
    def title(self, value):
        value = (value or "").strip()
        if not value:
            raise ValidationError("Title cannot be blank.")
        self._title = value
```

```python
    def set_price(self, price):
        """Change the selling price; it cannot be below the minimum of this type."""
        price = round(float(price), 2)
        minimum = self.minimum_price(self._name)
        if not (minimum <= price <= config.MAX_AMOUNT):
            raise ValidationError(f"The {self._name} price must be at least PHP {minimum:,.2f}.")
        self._unit_price = price
```

A single underscore is a convention, not a lock: Python would still allow `work._title = ""`. The protection works because the rest of the program uses the validated setters. Also, `Work.work_id`, `featured`, and `sold` are ordinary public attributes without validation.

#### Inheritance

`DigitalCopy` and `PhysicalProduct` reuse the name, price, and properties of `Product`. `PrintedCopy` and `MerchItem` reuse the shipping rule of `PhysicalProduct`, so the rule is written only once.

```python
class PhysicalProduct(Product):
    """Shared shipping rule of printed copies and merch."""

    @property
    def is_physical(self):
        return True

    def shipping(self, net_amount):          # polymorphism: same method, different rule
        return config.SHIPPING_FEE if net_amount < config.FREE_SHIPPING_MIN else 0.0
```

#### Abstraction

`Product` is an abstract class. It declares `is_physical` and `shipping()` as abstract, so every concrete product must supply them, and a plain `Product` cannot be created. If the program tried `Product("x", 1)`, Python would raise a `TypeError` saying that the abstract class cannot be instantiated. Only `DigitalCopy`, `PrintedCopy`, and `MerchItem` are ever created.

#### Polymorphism

Different product classes answer the same method call, `shipping()`, in different ways. `Order` does not need to know which kind of product it holds:

```python
class DigitalCopy(Product):
    def __init__(self):
        super().__init__("Digital copy", config.DIGITAL_PRICE)

    @property
    def is_physical(self):
        return False

    def shipping(self, net_amount):          # polymorphism: digital never ships
        return 0.0
```

```python
    @property
    def shipping(self):
        return self.product.shipping(self.net_amount)   # polymorphic call

    @property
    def total(self):
        return round(self.net_amount + self.shipping, 2)
```

The GUI uses polymorphism too. Every tab is a `Tab` with a `refresh()` method (`Tab` itself has an empty one), and `MainWindow` refreshes them all without checking their types:

```python
    def refresh_all(self):
        for page in self.pages:
            page.refresh()
```

#### Money rules in one class

The discount, shipping, total, commission, and author share are all properties of `Order`, so the order summary on the screen, the receipt, and the saved revenue always come from the same numbers:

```python
    @property
    def discount_rate(self):
        if self.quantity >= 10:
            return 0.15
        if self.quantity >= 5:
            return 0.10
        return 0.0
```

## 5. SQLite Database Design

### 5.1 Tables and Relationships

**Database file:** `creepypasta.db` (the name is the constant `DB_FILE` in `config.py`).  
**Tables:** `authors`, `works`, `merch_items`, `receipts`, `revenue`.

The `Database` class creates all tables when it opens the file. `CREATE TABLE IF NOT EXISTS` lets the same code run on a new file and on an existing one.

```text
authors (1) ──────< (many) works (1) ──────< (many) merch_items
  author_id (PK)           work_id (PK)            merch_id (PK)
  name (unique)            author_id (FK)          work_id (FK, ON DELETE CASCADE)
  earnings                 sold, featured ...      name, price

receipts   no foreign keys, so receipts stay as records when a work is deleted
revenue    four fixed rows: publishing, merch_setup, commission, shipping
```

An author can have many works, and a work can have many merch items. A receipt describes a payment in text, and the `revenue` table keeps one running total per income category.

**Schema (from `database.py`):**

```sql
CREATE TABLE IF NOT EXISTS authors (
    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    earnings  REAL    NOT NULL DEFAULT 0 CHECK (earnings >= 0)
);

CREATE TABLE IF NOT EXISTS works (
    work_id   INTEGER PRIMARY KEY AUTOINCREMENT,   -- AUTOINCREMENT: an ID is never reused
    author_id INTEGER NOT NULL REFERENCES authors(author_id),
    title     TEXT    NOT NULL CHECK (length(trim(title)) > 0),
    genre     TEXT    NOT NULL,
    format    TEXT    NOT NULL,
    featured  INTEGER NOT NULL DEFAULT 0 CHECK (featured IN (0, 1)),
    sold      INTEGER NOT NULL DEFAULT 0 CHECK (sold >= 0)
);

CREATE TABLE IF NOT EXISTS merch_items (
    merch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    work_id  INTEGER NOT NULL REFERENCES works(work_id) ON DELETE CASCADE,
    name     TEXT    NOT NULL,
    price    REAL    NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS receipts (
    receipt_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    receipt_type  TEXT NOT NULL,
    description   TEXT NOT NULL,
    total         REAL,
    cash_paid     REAL,
    change_amount REAL,
    discount      REAL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS revenue (
    category TEXT PRIMARY KEY
             CHECK (category IN ('publishing', 'merch_setup', 'commission', 'shipping')),
    amount   REAL NOT NULL DEFAULT 0
);
INSERT OR IGNORE INTO revenue (category) VALUES
    ('publishing'), ('merch_setup'), ('commission'), ('shipping');
```

### 5.2 Data Dictionary

**Table: `authors`**

| Column | Type | Constraints | Purpose |
|---|---|---|---|
| `author_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Author identifier |
| `name` | TEXT | NOT NULL, UNIQUE, NOCASE | Author name; `Ana` and `ana` are the same author |
| `earnings` | REAL | NOT NULL, DEFAULT 0, CHECK ≥ 0 | Money earned after the platform commission |

**Table: `works`**

| Column | Type | Constraints | Purpose |
|---|---|---|---|
| `work_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Work number shown as `#id`; never reused |
| `author_id` | INTEGER | NOT NULL, FOREIGN KEY → `authors` | Owner of the work |
| `title` | TEXT | NOT NULL, CHECK not blank | Title |
| `genre` | TEXT | NOT NULL | One of the genres in `config.GENRES` |
| `format` | TEXT | NOT NULL | Short story or multi-chapter story |
| `featured` | INTEGER | NOT NULL, DEFAULT 0, CHECK 0 or 1 | 1 if a Featured listing was paid for |
| `sold` | INTEGER | NOT NULL, DEFAULT 0, CHECK ≥ 0 | Number of copies/items sold |

**Table: `merch_items`**

| Column | Type | Constraints | Purpose |
|---|---|---|---|
| `merch_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Merch identifier |
| `work_id` | INTEGER | NOT NULL, FOREIGN KEY → `works`, ON DELETE CASCADE | The work the merch belongs to |
| `name` | TEXT | NOT NULL | T-Shirt, Mug, or Poster |
| `price` | REAL | NOT NULL, CHECK > 0 | Selling price set by the author |

**Table: `receipts`**

| Column | Type | Constraints | Purpose |
|---|---|---|---|
| `receipt_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Receipt number |
| `receipt_type` | TEXT | NOT NULL | Publishing Fee, Merch Set-up Fee, or Purchase |
| `description` | TEXT | NOT NULL | What was paid for |
| `total`, `cash_paid`, `change_amount`, `discount` | REAL | none | Amounts on the receipt |
| `created_at` | TEXT | NOT NULL, DEFAULT local date and time | When the receipt was created |

**Table: `revenue`**

| Column | Type | Constraints | Purpose |
|---|---|---|---|
| `category` | TEXT | PRIMARY KEY, CHECK one of four values | `publishing`, `merch_setup`, `commission`, or `shipping` |
| `amount` | REAL | NOT NULL, DEFAULT 0 | Running total of that income |

> **Design notes.** (1) Money is stored as `REAL` (floating point) for simplicity; the program rounds to two decimals. An accounting application should store whole centavos as integers. (2) Genre and story format are validated in Python (`Work`), not by a `CHECK` in SQL, so only the program, not the database alone, enforces those lists. (3) `works.author_id` has no `ON DELETE` rule, and deleting authors is not a feature of the program.

### 5.3 Connection Management and Transactions

The `Database` class opens one SQLite connection when the program starts. It turns on foreign-key enforcement (SQLite ignores foreign keys by default), creates the tables, and wraps SQLite errors in `DatabaseError`:

```python
class Database:
    def __init__(self, path=config.DB_FILE):
        try:
            self.conn = sqlite3.connect(path)
            self.conn.row_factory = sqlite3.Row          # columns can be read by name
            self.conn.execute("PRAGMA foreign_keys = ON")  # SQLite ignores foreign keys by default
            self.conn.executescript(SCHEMA)
        except sqlite3.Error as error:
            raise DatabaseError(f"Could not open the database: {error}") from error
```

Every change goes through the `transaction()` context manager. If the block finishes, the changes are committed. If anything fails, they are rolled back, so a half-finished sale or publication is never saved:

```python
    @contextmanager
    def transaction(self):
        """commit() when the block succeeds, rollback() when anything fails,
        so a half-finished sale or publish is never saved."""
        try:
            yield self.conn
            self.conn.commit()
        except sqlite3.Error as error:
            self.conn.rollback()
            raise DatabaseError(f"Database error, nothing was saved: {error}") from error
        except Exception:
            self.conn.rollback()
            raise
```

Reading uses `query()`, which returns all rows and converts SQLite errors to `DatabaseError` (“Could not read the database: …”). `close()` closes the connection. The GUI catches `DatabaseError` and `ValidationError` and shows them in a message box instead of crashing.

### 5.4 CRUD Operations

All SQL in `services.py` is **parameterized**: values are passed separately in a tuple and never joined into the SQL text, which prevents SQL injection (automated test AT-17 saves the text `x'); DROP TABLE works;--` as an ordinary title).

| Operation | Service method | SQL statement (simplified) | GUI action |
|---|---|---|---|
| **Create** | `publish_work()` | `INSERT OR IGNORE INTO authors (name) VALUES (?)`; `INSERT INTO works (...) VALUES (?, ?, ?, ?, ?)`; `UPDATE revenue SET amount = amount + ? ...`; `INSERT INTO receipts (...)` | **Publish and pay** |
| **Create** | `add_merch()` | `INSERT INTO merch_items (work_id, name, price) VALUES (?, ?, ?)` | **Add merch** |
| **Read** | `list_works()` | `SELECT ... FROM works w JOIN authors a USING (author_id) [WHERE a.name = ?] ORDER BY w.work_id` | Catalog, My works table, Buy list |
| **Read** | `list_merch()` | `SELECT * FROM merch_items WHERE work_id = ? ORDER BY merch_id` | Catalog merch column, Buy list |
| **Read** | `author_report()` | `SELECT * FROM authors WHERE name = ?` and `list_works()` | **Earnings report** |
| **Read** | `revenue_summary()`, `stats()`, `list_receipts()` | `SELECT` on `revenue`, `works`, `authors`, `receipts` | Implemented in the service, but no screen in `gui.py` uses them yet |
| **Update** | `update_title()`, `update_genre()` | `UPDATE works SET title = ? WHERE work_id = ?` (or `genre`) | **Change title**, **Change genre** |
| **Update** | `update_merch_price()` | `UPDATE merch_items SET price = ? WHERE merch_id = ?` | **Change merch price** |
| **Update** | `buy()` | `UPDATE authors SET earnings = earnings + ? ...`; `UPDATE works SET sold = sold + ? ...`; `UPDATE revenue ...` | **Buy and pay** |
| **Delete** | `delete_work()` | `DELETE FROM works WHERE work_id = ?` (merch deleted by `ON DELETE CASCADE`) | **Delete work** |
| **Delete** | `delete_merch()` | `DELETE FROM merch_items WHERE merch_id = ? AND work_id = ?` | **Delete merch** |

**Create: publishing a work.** The author row is created only if it does not exist yet, and then the work, the revenue, and the receipt are saved together:

```python
        with self.db.transaction() as conn:
            conn.execute("INSERT OR IGNORE INTO authors (name) VALUES (?)", (work.author,))
            author_id = conn.execute("SELECT author_id FROM authors WHERE name = ?",
                                     (work.author,)).fetchone()["author_id"]
            cur = conn.execute(
                "INSERT INTO works (author_id, title, genre, format, featured) "
                "VALUES (?, ?, ?, ?, ?)",
                (author_id, work.title, work.genre, work.story_format, int(work.featured)))
            work.work_id = cur.lastrowid
            self._add_revenue(conn, "publishing", fee)
            receipt = Receipt("Publishing Fee", f"'{work.title}' (Work #{work.work_id})",
                              fee, cash_paid)
            self._save_receipt(conn, receipt)
```

**Read: listing works.** The `WHERE` part is added only when an author name is given. The `NOCASE` collation makes the search ignore capital letters:

```python
    def list_works(self, author=None):
        sql = ("SELECT w.work_id, w.title, a.name AS author, w.genre, w.format, "
               "w.featured, w.sold FROM works w JOIN authors a USING (author_id) ")
        params = ()
        if author is not None:
            sql += "WHERE a.name = ? "          # NOCASE collation: capital letters don't matter
            params = (author.strip(),)
        return self.db.query(sql + "ORDER BY w.work_id", params)
```

**Update: changing a title.** Ownership is checked first, and the new title is validated by building a `Work`:

```python
    def update_title(self, author, work_id, new_title):
        work = self._own_work(author, work_id)
        probe = Work(work["author"], new_title, work["genre"], work["format"])  # validates
        with self.db.transaction() as conn:
            conn.execute("UPDATE works SET title = ? WHERE work_id = ?",
                         (probe.title, work["work_id"]))
```

**Delete: deleting a work.** The merch rows disappear through the cascade. Earnings and receipts are kept as records:

```python
    def delete_work(self, author, work_id):
        work = self._own_work(author, work_id)
        with self.db.transaction() as conn:
            # merch rows are removed by ON DELETE CASCADE; fees are not refunded and
            # the author's earnings and old receipts stay as records
            conn.execute("DELETE FROM works WHERE work_id = ?", (work["work_id"],))
```

**Ownership check.** Every update and delete first calls `_own_work()`, so the GUI is not the only protection:

```python
    def _own_work(self, author, work_id):
        """Return the work only if it exists AND belongs to this author."""
        rows = self.db.query(
            "SELECT w.*, a.name AS author FROM works w JOIN authors a USING (author_id) "
            "WHERE w.work_id = ?", (work_id,))
        if not rows or rows[0]["author"].casefold() != (author or "").strip().casefold():
            raise ValidationError("You can only choose your own works.")
        return rows[0]
```

### 5.5 Transaction Handling During a Sale

A sale changes four places in the database: the platform revenue, the author's earnings, the work's sold count, and the receipts. All of them are saved in one transaction:

```python
        with self.db.transaction() as conn:
            self._add_revenue(conn, "commission", order.commission)
            self._add_revenue(conn, "shipping", order.shipping)
            conn.execute("UPDATE authors SET earnings = earnings + ? WHERE author_id = ?",
                         (order.author_share, work["author_id"]))
            conn.execute("UPDATE works SET sold = sold + ? WHERE work_id = ?",
                         (quantity, work["work_id"]))
            receipt = Receipt("Purchase",
                              f"{quantity} x {product.name} - '{work['title']}'",
                              order.total, cash_paid, order.discount, order.discount_rate)
            self._save_receipt(conn, receipt)
```

Because of the transaction, the revenue, earnings, sold count, and receipt cannot disagree. Section 8.4 forces a failure in the last step of a purchase (automated test AT-10) and checks that none of the earlier updates are kept.

## 6. PyQt6 GUI Design and Integration

### 6.1 Screens and Their Purpose

The program has one main window with four tabs, a payment dialog, and several message boxes. Everything is placed in layouts (not fixed positions), so the window can be resized or maximized.

| Screen | Class | Purpose | Main controls |
|---|---|---|---|
| Main window | `MainWindow` (`QMainWindow`) | Holds the tabs and a status bar for short messages | `QTabWidget`, status bar |
| **Publish a work** | `PublishTab` | An author fills in a form and pays the publishing fee | 2 `QLineEdit` (author, title), 2 `QComboBox` (genre, story format), `QCheckBox` (Featured), `QLabel` (fee), `QPushButton` |
| **My works** | `MyWorksTab` | An author loads their works and reports, adds merch, changes, or deletes | `QLineEdit` (author name), `QTableWidget` (ID, Title, Genre, Format, Featured, Sold), 8 `QPushButton` |
| **Catalog** | `CatalogTab` | Read-only list of every work with its merchandise | `QTableWidget` (8 columns), `QLabel` |
| **Buy** | `BuyTab` | A reader chooses a work, an item, and a quantity and pays | 2 `QComboBox` (work, item), `QSpinBox` (quantity), `QLabel` (order summary and total), `QPushButton` |
| Payment dialog | `PaymentDialog` (`QDialog`) | Collects cash in one or more amounts until the total is paid | `QLabel`, `QLineEdit`, message `QLabel`, “Add cash” and “Cancel payment” buttons |
| Message boxes | `QMessageBox`, `QInputDialog` | Warnings, receipts, confirmations, choosing a merch type or entering a price | – |

### 6.2 Layout and Reusable Helpers

The small helper functions at the top of `gui.py` keep the screens consistent:

| Helper | What it does |
|---|---|
| `field(widget)` | Makes an input taller and lets it use the full row width |
| `make_button(text)` | Creates a button with a minimum height |
| `make_form()` | Creates a `QFormLayout` (labels on the left, inputs on the right) |
| `center(layout, max_width)` | Puts a form in the middle of the page and limits its width (620 px) |
| `make_table(headers, stretch_column)` | Creates a read-only, single-row-selection `QTableWidget` |
| `fill_table(table, rows)` | Fills a table from a list of rows |
| `money(value)` | Formats an amount as `PHP 1,205.00` |
| `show_error(parent, error)` | Shows an error in a warning box titled “Cannot continue” |
| `show_receipt(parent, receipt)` | Shows a receipt in a message box (`<pre>` keeps the columns aligned) |
| `collect_payment(parent, total)` | Opens the payment dialog; returns the cash paid or `None` if cancelled |

### 6.3 Signals, Slots, and Event Handling

A **signal** is an event announced by a widget (a button click, a changed value). A **slot** is the method that reacts. `connect()` joins them.

| Signal | Slot | Result |
|---|---|---|
| `button.clicked` (Publish and pay) | `PublishTab.publish` | Validate, pay, save |
| `format.currentIndexChanged`, `featured.toggled` | `PublishTab.update_fee` | The fee label updates as soon as the choice changes |
| `add_button.clicked`, `cash.returnPressed` | `PaymentDialog.add_cash` | Add cash; pressing Enter works too |
| `cancel_button.clicked` | `PaymentDialog.reject` | Close the dialog without paying |
| `author_edit.returnPressed`, `load.clicked` (My works) | `MyWorksTab.load_works` | Load the typed author's works; Enter works too |
| `work_box.currentIndexChanged` | `BuyTab.load_products` | Load the items of the chosen work |
| `product_box.currentIndexChanged`, `quantity.valueChanged` | `BuyTab.update_summary` | Recalculate the order summary and total |
| Buttons in **My works** | `load_works`, `show_report`, `edit_title`, `add_merch`, ... | One slot for each action |
| `data_changed` (custom) | `MainWindow.refresh_all` | Reload every tab after a change |
| `message` (custom) | `statusBar().showMessage` | Show text in the status bar |

Wiring inside `PublishTab` and `PaymentDialog`:

```python
        self.format.currentIndexChanged.connect(self.update_fee)
        self.featured.toggled.connect(self.update_fee)
        button.clicked.connect(self.publish)
```

```python
        add_button.clicked.connect(self.add_cash)         # signal -> slot
        self.cash.returnPressed.connect(self.add_cash)    # pressing Enter does the same
        cancel_button.clicked.connect(self.reject)
```

**Custom signals.** The base class `Tab` declares two signals that every tab can emit. Tabs do not need to know about each other; they only announce that something changed:

```python
class Tab(QWidget):
    """Base class of every tab: two signals and an empty refresh()."""
    data_changed = pyqtSignal()       # tells the other tabs to reload their data
    message = pyqtSignal(str)         # text for the status bar at the bottom
```

`MainWindow` connects the signals of every tab once:

```python
        self.pages = [PublishTab(service), MyWorksTab(service), CatalogTab(service),
                      BuyTab(service)]
        for page, name in zip(self.pages, ["Publish a work", "My works", "Catalog", "Buy"]):
            self.tabs.addTab(page, name)
            page.data_changed.connect(self.refresh_all)           # a change in one tab ...
            page.message.connect(self.statusBar().showMessage)    # ... updates all the others
```

For example, after a purchase in the **Buy** tab, the **Catalog** and **My works** tabs show the new sold count without any extra code in the Buy tab.

### 6.4 Input Validation in the GUI

Validation happens in three places, from the screen down to the database:

| Level | Examples |
|---|---|
| **Widget** | The quantity `QSpinBox` only allows 1–50; the genre and format are chosen from drop-down lists; the merch price dialog (`QInputDialog.getDouble`) cannot go below the minimum price |
| **Model objects** | `Work` rejects a blank author or title; `MerchItem` rejects a price below the minimum; `Order` rejects a quantity outside 1–50 |
| **Database** | `CHECK`, `NOT NULL`, `UNIQUE`, and foreign-key constraints reject bad rows even if the layers above miss something |

The GUI builds the model object **before** asking for money, so the user is never asked to pay for something that would be rejected. In `PublishTab.publish()` the `Work` object is created first, then the payment dialog opens:

```python
    def publish(self):
        try:
            # build the Work first: if the form is wrong, the user is not asked to pay
            work = Work(self.author.text(), self.title.text(), self.genre.currentText(),
                        self._format_name(), self.featured.isChecked())
            paid = collect_payment(self, work.publishing_fee())
            if paid is None:
                self.message.emit("Payment cancelled. No transaction was made.")
                return
            work, receipt = self.service.publish_work(
                work.author, work.title, work.genre, work.story_format, work.featured, paid)
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit(f"Published! '{work.title}' is now Work #{work.work_id}.")
        show_receipt(self, receipt)
        self.title.clear()
        self.data_changed.emit()
```

The payment dialog validates every amount typed. The comparison `0 < amount <= MAX_AMOUNT` is false for `nan` and `inf`, so those are rejected too. The dialog closes only when the total is covered, and partial payments are added up:

```python
    def add_cash(self):
        try:
            amount = float(self.cash.text())
        except ValueError:
            self.message.setText("Please type numbers only, for example: 500")
            return
        if not (0 < amount <= config.MAX_AMOUNT):        # also rejects nan and inf
            self.message.setText("The payment must be more than zero.")
            return
        self.paid += amount
        self.cash.clear()
        self.message.clear()
        if round(self.paid, 2) >= self.total:
            self.accept()                                # fully paid: close the dialog
        else:
            self._refresh()
```

### 6.5 Flow: User Action → Event Handler → Logic → SQLite → Feedback

```text
1. User action        clicks "Publish and pay" / "Buy and pay" / "Add merch" ...
2. PyQt event         the button emits clicked, which calls the connected slot (publish, buy ...)
3. Event handler      builds model objects (Work, Order, MerchItem): validation happens here
4. Payment            collect_payment() opens PaymentDialog and returns the cash, or None
5. Application logic  MarketplaceService method: ownership and cash checks, creates Receipt
6. SQLite             Database.transaction(): parameterized SQL, then commit or rollback
7. GUI feedback       status-bar message + receipt box (or error box), then
                      data_changed.emit() -> MainWindow.refresh_all() reloads all tabs
```

### 6.6 Screenshots

The screenshots taken during the manual tests are compiled in the companion PDF `CS26_Exam3_Cinco_Pabriga.pdf`. They are labeled “Figure” plus the test number and are listed in Appendix B and in the **Evidence** column of Section 8.2. For example, Figure 1 shows the empty Catalog tab on start-up, Figures 2.1–2.4 show the Publish form, receipt, and catalog for T2, and Figures 7–7.1 show the order summary and receipt for five printed copies.

## 7. Implemented Functions

### 7.1 Service Layer (`services.py`, class `MarketplaceService`)

| Method | Parameters | Returns | Purpose |
|---|---|---|---|
| `_check_cash` | `total`, `cash_paid` | `None` | Raises `ValidationError` if the cash is less than the total |
| `_save_receipt` | `conn`, `receipt` | `None` | Inserts the receipt and stores its new ID |
| `_add_revenue` | `conn`, `category`, `amount` | `None` | Adds an amount to one row of `revenue` |
| `_own_work` | `author`, `work_id` | row | Returns the work only if it belongs to that author |
| `list_works` | `author=None` | rows | Reads all works, or one author's works |
| `list_merch` | `work_id` | rows | Reads the merch of one work |
| `products_for_work` | `work_id` | list of `Product` | Digital copy, printed copy, then the work's merch |
| `author_report` | `name` | dict | Author name, earnings, works, and sold count |
| `revenue_summary` | none | dict | Total of each income category (not yet used by a screen) |
| `stats` | none | dict | Counts and total revenue (not yet used by a screen) |
| `list_receipts` | none | rows | All receipts, newest first (not yet used by a screen) |
| `quote_publishing_fee` | `story_format`, `featured` | `float` | Fee shown in the Publish form before paying |
| `publish_work` | `author`, `title`, `genre`, `story_format`, `featured`, `cash_paid` | `(Work, Receipt)` | Create a work, take the fee, update revenue (Create) |
| `add_merch` | `author`, `work_id`, `merch_name`, `price`, `cash_paid` | `Receipt` | Create a merch item and take the set-up fee (Create) |
| `buy` | `work_id`, `product`, `quantity`, `cash_paid` | `(Order, Receipt)` | Record a sale: commission, shipping, earnings, sold count, receipt |
| `update_title`, `update_genre` | `author`, `work_id`, new value | `None` | Change a work's title or genre (Update) |
| `update_merch_price` | `author`, `work_id`, `merch_id`, `new_price` | `None` | Change a merch price, not below the minimum (Update) |
| `delete_work` | `author`, `work_id` | `None` | Delete a work and its merch (Delete) |
| `delete_merch` | `author`, `work_id`, `merch_id` | `None` | Delete one merch item (Delete) |

### 7.2 Other Functions

| Layer | Function or method | Purpose |
|---|---|---|
| Models | `Work.publishing_fee()` | Fee for the chosen format plus the Featured fee if selected |
| Models | `MerchItem.minimum_price(name)` | Lowest allowed price for a merch type |
| Models | `Receipt.format()` | Text of the receipt; includes the discount line for purchases |
| Database | `Database.transaction()`, `query()`, `close()` | Commit or roll back, read rows, close the connection |
| GUI | `PublishTab.update_fee()` | Update the fee label when the format or Featured box changes |
| GUI | `BuyTab.refresh()`, `load_products()`, `update_summary()` | Keep the work list, item list, and order summary current |
| GUI | `MyWorksTab.load_works()`, `show_report()` | Show an author's works and earnings report |
| GUI | `MyWorksTab.add_merch()`, `edit_title()`, `edit_genre()`, `edit_price()`, `delete_work()`, `delete_merch()` | Collect input, then call the matching service method |
| GUI | `MainWindow.refresh_all()` | Refresh every tab after a change |

## 8. Testing, Debugging, and Results

We tested the program in two ways. First, we ran **14 manual test cases** in the real PyQt6 window (Section 8.2). Second, we wrote **25 automated unit tests** with Python's `unittest` module (Section 8.3): 17 test the model, service, and database layers, and 8 are headless GUI smoke tests. A debugging and verification investigation follows in Section 8.4, and Section 8.5 lists a few observations from reading our own code.

### 8.1 Test Environment

| Item | Manual GUI tests (T1–T14) | Automated tests (AT-01–AT-25) |
|---|---|---|
| Python |Python Version: 3.13.5 (64-bit), Windows |
| PyQt6 | PyQt6 Version: 6.12.1 (GUI smoke tests only) |
| SQLite | Bundled with Python's `sqlite3` module | Same, using `:memory:` databases (one temporary file in AT-15) |
| Operating system | Windows 11, 64-bit (x64) |
| Database | `creepypasta.db`, a new file, tests done in order | A new in-memory database for every test |
| Test date | November 29, 2026 |

### 8.2 Manual GUI Test Cases

These tests were done by hand in the application window. They are **meant to be done in order on one database**, because later tests use the works and receipts created by earlier ones (for example, Receipt No. 3 in T6 follows Receipts 1 and 2). T1 must be done on a new database. The screenshots are the figures named in the **Evidence** column and are compiled in the companion PDF.

| Test ID | Feature | Input / precondition | Expected result | Observed actual result | Status | Evidence |
|:---:|---|---|---|---|:---:|:---:|
| T1 | Start-up and empty catalog | Run the application for the first time; open the **Catalog** tab. | The application opens. The Catalog table is empty because no works have been published. The status bar shows “Ready.” | The CreepyPasta Hub window opened. The Catalog tab showed an empty table, and the status bar displayed “Ready.” | Pass | Figure 1 |
| T2 | Publish a featured work | Publish form: Author `Ana`, Title `Dark Door`, Genre `Horror`, Format `Short story`, select Featured; click **Publish and pay** and pay PHP 500. | The publishing fee is PHP 250.00. A receipt shows total PHP 250.00, cash paid PHP 500.00, and change PHP 250.00. Work #1 appears in the Catalog as featured. | The form displayed a fee of PHP 250.00. Receipt No. 1 showed a total of PHP 250.00, cash paid of PHP 500.00, and change of PHP 250.00. The status bar confirmed that “Dark Door” was published as Work #1. The Catalog showed Work #1 as featured. | Pass | Figures 2.1–2.4 |
| T3 | Validation: empty title | Enter Author `Jay`, leave the Title field empty, and click **Publish and pay**. | A warning states “Title cannot be blank.” No payment is requested and no work is added. | The application displayed “Title cannot be blank.” The payment dialog did not open, and the Catalog remained unchanged. | Pass | Figure 3 |
| T4 | Partial payment | Enter Author `Jay`, Title `In This Town`, Genre `Paranormal`, and the multi-chapter story format. The fee is PHP 300.00. Pay PHP 100, then the remaining PHP 200. | After the first payment, the dialog shows PHP 200.00 still to pay. After the second payment, Receipt No. 2 shows total PHP 300.00, cash paid PHP 300.00, and change PHP 0.00. | After PHP 100 was entered, the dialog showed “Still to pay: PHP 200.00.” After the remaining PHP 200 was paid, Receipt No. 2 showed total PHP 300.00, cash paid PHP 300.00, and change PHP 0.00. The status bar confirmed that “In This Town” was published as Work #2. | Pass | Figures 4–4.1 |
| T5 | Validation: non-numeric payment and cancellation | Enter Author `Lendo`, Title `Last Night`, Genre `Horror`, and Short story format. In the payment dialog, type `abc` in the cash field, then cancel payment. | The dialog displays “Please type numbers only, for example: 500.” After cancellation, the status bar confirms that no transaction was made, and the Catalog remains unchanged. | The dialog displayed “Please type numbers only, for example: 500” after `abc` was entered. After cancellation, the status bar showed “Payment cancelled. No transaction was made.” The Catalog remained unchanged. | Pass | Figures 5–5.1 |
| T6 | Add merchandise and check minimum price | In **My works**, enter `ana` and click **Load my works**. Select Work #1, add a Mug at its minimum price of PHP 250.00, and pay PHP 500. | The author's works load regardless of letter case. Mug is accepted at PHP 250.00. Receipt No. 3 shows a PHP 300.00 set-up fee, PHP 500.00 cash paid, and PHP 200.00 change. The Catalog displays the Mug price. | Work #1 loaded when `ana` was entered in lowercase. Mug was available at the minimum price of PHP 250.00. Receipt No. 3 showed a PHP 300.00 set-up fee, PHP 500.00 cash paid, and PHP 200.00 change. The Catalog displayed Mug at PHP 250.00 for Work #1. | Pass | Figures 6–6.3 |
| T7 | Purchase five printed copies | In **Buy**, select Work #2, `In This Town` by Jay; choose Printed copy; set quantity to `5`; click **Buy and pay** and pay PHP 2,000. | The summary shows PHP 1,250.00 before discount, a 10% discount of PHP 125.00, PHP 80.00 shipping, and total PHP 1,205.00. Receipt No. 4 shows PHP 795.00 change. | The summary showed 5 printed copies costing PHP 1,250.00, a 10% discount of PHP 125.00, PHP 80.00 shipping, and total PHP 1,205.00. Receipt No. 4 showed PHP 2,000.00 cash paid and PHP 795.00 change. | Pass | Figures 7–7.1 |
| T8 | Purchase ten printed copies | In **Buy**, select Work #1, `Dark Door` by Ana; choose Printed copy; set quantity to `10`; click **Buy and pay** and pay PHP 3,000. | The summary shows a 15% discount of PHP 375.00, free shipping, and total PHP 2,125.00. Receipt No. 5 shows PHP 875.00 change. | The summary showed a 15% discount of PHP 375.00, free shipping, and total PHP 2,125.00. Receipt No. 5 showed PHP 3,000.00 cash paid and PHP 875.00 change. | Pass | Figures 8–8.1 |
| T9 | View author earnings report | In **My works**, enter `ana` in the author field and click **Earnings report**. | The report identifies Ana, shows earnings of PHP 1,912.50 after platform commission, one published work, and 10 copies/items sold. | The report displayed Ana, earnings of PHP 1,912.50 after platform commission, one published work, and 10 copies/items sold for Work #1, “Dark Door.” | Pass | Figure 9 |
| T10 | Validation: unknown author | In **My works**, enter `ahmad` in the author field and click **Earnings report**. | A warning states “No author found with that name.” | The application displayed “No author found with that name.” | Pass | Figure 10 |
| T11 | Update work details and merchandise price | Load Ana's works. Select Work #1; change its title to `White Door`, genre to `Psychological`, and Mug price to PHP 350.00. | The title and genre are updated, and the Catalog displays the Mug at PHP 350.00. | The title was changed to “White Door,” and the status bar showed “Title updated.” The genre was changed to “Psychological,” and the status bar confirmed the change. The Catalog showed the Mug price as PHP 350.00. | Pass | Figures 11–11.2 |
| T12 | Delete merchandise and confirm work deletion | In **My works**, select the Mug and choose to delete it. Then attempt to delete Work #1 and answer **No**; repeat and answer **Yes**. | The application asks for confirmation before deleting the Mug. Choosing No cancels work deletion without changing the record. Choosing Yes deletes Work #1 and its merchandise; only Work #2 remains in the Catalog. | A confirmation prompt appeared before deleting the Mug. When work deletion was declined, the status bar showed “Cancelled. Nothing was deleted.” After confirming deletion, the status bar stated that Work #1 and its merchandise were deleted. The Catalog showed only Work #2, “In This Town.” | Pass | Figures 12–12.2 |
| T13 | Retain earnings after work deletion | After deleting Work #1, open Ana's earnings report in **My works**. | Ana's recorded earnings remain PHP 1,912.50 even though the report shows zero published works and zero copies/items sold. | The report displayed earnings of PHP 1,912.50, zero published works, and zero copies/items sold. | Pass | Figure 13 |
| T14 | Verify data persistence after restart | Close the application, run it again, and open the Catalog tab. | Work #2, “In This Town,” remains listed in the Catalog after the application restarts. | After the application was closed and reopened, the Catalog still displayed Work #2, “In This Town,” by Jay, with 5 sold copies. | Pass | Figure 14 |

**Result:** 14 of 14 manual test cases passed. The tests cover successful operations (T2, T4, T6–T9, T11), boundary cases (the 5-item and 10-item discount steps in T7 and T8, and the minimum merch price in T6), invalid input (T3, T5, T10), cancellation (T5, T12), and persistence (T14).

### 8.3 Automated Tests

The manual tests prove that the window works when a person uses it, but they take time and must be repeated by hand after every change. So we also wrote automated tests that repeat the same scenarios and a few more (boundaries, ownership, rollback) in a few seconds. They use the `unittest` module from Python's standard library and live in the `tests/` folder.

#### 8.3.1 How the automated tests are built

| File | Tests | What it checks | How it avoids side effects |
|---|---|---|---|
| `tests/test_logic.py` | AT-01 to AT-17 | Model rules (`Order`, `MerchItem`, `Work`), the service layer, SQLite constraints, transactions, and persistence | `setUp()` creates `Database(":memory:")` for every test, so `creepypasta.db` is never touched. AT-15 uses a temporary file on purpose, to test reopening. |
| `tests/test_gui_smoke.py` | AT-18 to AT-25 | The real tab classes and slots (`PublishTab.publish()`, `BuyTab.buy()`, `MyWorksTab.add_merch()` ...) working with the real service and SQLite | `QT_QPA_PLATFORM=offscreen` runs Qt without a visible window. `unittest.mock` replaces `collect_payment`, `show_error`, `show_receipt`, `QInputDialog`, and `QMessageBox` with fixed answers, so no dialog blocks the test. |

The shared pattern in `test_logic.py` is a small base class:

```python
class Base(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.s = MarketplaceService(self.db)

    def publish(self, author="Ana", title="Dark Door", featured=True, cash=500):
        return self.s.publish_work(author, title, "Horror", "Short story", featured, cash)
```

In the GUI tests, the payment dialog is replaced by a fake that returns the cash paid, and the error and receipt boxes are replaced by functions that record what would have been shown:

```python
for target, value in (("show_error", lambda p, e: self.errors.append(str(e))),
                      ("show_receipt", lambda p, r: self.receipts.append(r))):
    patcher = mock.patch.object(gui, target, value)
    patcher.start()
    self.addCleanup(patcher.stop)
```

To run them, open a terminal in the project folder:

```text
python -m unittest discover -v tests        # all 25 tests
python -m unittest tests.test_gui_smoke -v  # the 8 GUI smoke tests only
```

#### 8.3.2 Logic and database tests (`tests/test_logic.py`)

| Test ID | Test method | Related manual test | Scenario / precondition | Expected result |
|---|---|---|---|---|
| AT-01 | `test_T01_discount_boundaries` | T7, T8 | `Order(PrintedCopy(), q)` for q = 4, 5, 9, 10 | Discount rates 0%, 10%, 10%, 15% |
| AT-02 | `test_T02_publish_featured_and_overpay` | T2 | Publish a featured short story and pay 500 | Work ID 1, total 250.0, change 250.0, `publishing` revenue 250.0 |
| AT-03 | `test_T03_buy_5_printed_pays_shipping` | T7, T9 | Buy 5 printed copies, pay 2,000 | Total 1,205.0, commission 112.5, shipping 80.0, change 795.0, author earnings 1,012.5, sold 5 |
| AT-04 | `test_T04_buy_10_printed_free_shipping` | T8 | Buy 10 printed copies, pay 3,000 | Discount 375.0, shipping 0.0, total 2,125.0 |
| AT-05 | `test_T05_digital_never_ships` | – | One digital copy | Shipping 0.0, total 50.0 |
| AT-06 | `test_T06_quantity_limits` | – | `Order(PrintedCopy(), q)` for q = 0 and 51 | `ValidationError` for both |
| AT-07 | `test_T07_merch_minimum_price` | T6 | `MerchItem("T-Shirt", 349.99)` and `MerchItem("T-Shirt", 350)` | 349.99 raises `ValidationError`; 350 is accepted with price 350.0 |
| AT-08 | `test_blank_fields_rejected` | T3 | `Work` with a blank title, then with a blank author | `ValidationError` both times |
| AT-09 | `test_T08_insufficient_cash_saves_nothing` | T4 | Publish a featured work with cash 100 (fee is 250) | `ValidationError`; 0 rows in `works` and 0 in `receipts` |
| AT-10 | `test_T09_rollback_on_database_error` | – | Force `_save_receipt` to raise `sqlite3.OperationalError("disk full")` during a purchase | `DatabaseError`; author earnings 0, sold 0, commission revenue 0 (see Section 8.4) |
| AT-11 | `test_T10_ownership_enforced` | – | Author `Ben` tries to update the title, delete the work, and add merch on Ana's work | `ValidationError` each time; the title is still “Dark Door” |
| AT-12 | `test_author_name_not_case_sensitive` | T6 | Use `ANA` and `ana` for an author saved as `Ana`; publish a second work as `ANA` | The update works; the report name is “Ana”; the `authors` table still has one row |
| AT-13 | `test_T11_delete_work_cascades_and_ids_not_reused` | T12, T13 | Add merch, buy a digital copy, delete the work, then publish a new work | 0 works and 0 merch rows; author earnings kept; the new work gets ID 2 |
| AT-14 | `test_update_merch_price_and_delete_merch` | T11, T12 | Change a Mug price to 100 (too low), then 300; then delete the Mug | 100 raises `ValidationError`; the price becomes 300; the merch table is empty |
| AT-15 | `test_T12_data_persists_after_reopen` | T14 | Publish into a temporary database file, close it, open it again | The work “Dark Door” is still listed |
| AT-16 | `test_unknown_author_report` | T10 | `author_report("Nobody")` | `ValidationError` |
| AT-17 | `test_sql_injection_text_is_just_text` | – | Publish a work titled `x'); DROP TABLE works;--` | The work is saved with that text; `works` has 1 row |

#### 8.3.3 GUI smoke tests (`tests/test_gui_smoke.py`)

These tests build the real `MainWindow` with an in-memory database, but they never show it. They fill the form fields, call the same slot a button click would call, and check both the widgets and the database. They are called “smoke tests” because they check that the main paths work; they do not simulate every mouse click.

| Test ID | Test method | Related manual test | Scenario / precondition | Expected result |
|---|---|---|---|---|
| AT-18 | `test_fee_label_updates` | T2 | Change the Featured box and the story format in the Publish tab | Fee label shows PHP 150.00, then PHP 250.00 (Featured), then PHP 400.00 (multi-chapter and Featured) |
| AT-19 | `test_publish_updates_other_tabs` | T2 | Publish a featured work and pay 500 | Receipt change is 250.0; the Catalog table has 1 row; the Buy tab's work list has 1 item |
| AT-20 | `test_blank_title_shows_error_and_saves_nothing` | T3 | Publish with a title of only spaces | The error list is `["Title cannot be blank."]`; no works are saved |
| AT-21 | `test_cancelled_payment_saves_nothing` | T5 | Publish, but the payment dialog returns `None` (cancelled) | No works are saved |
| AT-22 | `test_buy_summary_and_purchase` | T7 | Select Printed copy, set quantity 5, then buy and pay 2,000 | Total label “PHP 1,205.00”; summary contains “Bulk discount (10%)”; change 795.0; Ana's earnings 1,012.5 |
| AT-23 | `test_author_workflow_add_edit_delete` | T6, T11, T12 | In My works, load `ana`, add a Mug at PHP 250.00, change the title to `New Title`, then delete the work (answer Yes) | Merch is saved; the table shows “New Title”; after deletion there are no works and the table has 0 rows |
| AT-24 | `test_must_select_a_row` | – | Click **Change title** with no row selected | Error “Select one of your works in the table first.” |
| AT-25 | `test_author_report_button` | T9 | Type `ANA` and click **Earnings report** | The report text contains “Author: Ana” |

#### 8.3.4 Recorded results

The output of both commands from Section 8.3.1 on our computer:

test_author_workflow_add_edit_delete (test_gui_smoke.TestGui.test_author_workflow_add_edit_delete) ... ok
test_blank_title_shows_error_and_saves_nothing (test_gui_smoke.TestGui.test_blank_title_shows_error_and_saves_nothing) ... ok
test_buy_summary_and_purchase (test_gui_smoke.TestGui.test_buy_summary_and_purchase) ... ok
test_cancelled_payment_saves_nothing (test_gui_smoke.TestGui.test_cancelled_payment_saves_nothing) ... ok
test_fee_label_updates (test_gui_smoke.TestGui.test_fee_label_updates) ... ok
test_must_select_a_row (test_gui_smoke.TestGui.test_must_select_a_row) ... ok
test_publish_updates_other_tabs (test_gui_smoke.TestGui.test_publish_updates_other_tabs) ... ok
test_T08_insufficient_cash_saves_nothing (test_logic.TestDatabase.test_T08_insufficient_cash_saves_nothing) ... ok
test_T09_rollback_on_database_error (test_logic.TestDatabase.test_T09_rollback_on_database_error) ... ok
test_T10_ownership_enforced (test_logic.TestDatabase.test_T10_ownership_enforced) ... ok
test_T11_delete_work_cascades_and_ids_not_reused (test_logic.TestDatabase.test_T11_delete_work_cascades_and_ids_not_reused) ... ok
test_T12_data_persists_after_reopen (test_logic.TestDatabase.test_T12_data_persists_after_reopen) ... ok
test_author_name_not_case_sensitive (test_logic.TestDatabase.test_author_name_not_case_sensitive) ... ok
test_sql_injection_text_is_just_text (test_logic.TestDatabase.test_sql_injection_text_is_just_text) ... ok
test_unknown_author_report (test_logic.TestDatabase.test_unknown_author_report) ... ok
test_update_merch_price_and_delete_merch (test_logic.TestDatabase.test_update_merch_price_and_delete_merch) ... ok
test_T01_discount_boundaries (test_logic.TestRules.test_T01_discount_boundaries) ... ok
test_T02_publish_featured_and_overpay (test_logic.TestRules.test_T02_publish_featured_and_overpay) ... ok
test_T03_buy_5_printed_pays_shipping (test_logic.TestRules.test_T03_buy_5_printed_pays_shipping) ... ok
test_T04_buy_10_printed_free_shipping (test_logic.TestRules.test_T04_buy_10_printed_free_shipping) ... ok
test_T05_digital_never_ships (test_logic.TestRules.test_T05_digital_never_ships) ... ok
test_T06_quantity_limits (test_logic.TestRules.test_T06_quantity_limits) ... ok
test_T07_merch_minimum_price (test_logic.TestRules.test_T07_merch_minimum_price) ... ok
test_blank_fields_rejected (test_logic.TestRules.test_blank_fields_rejected) ... ok

----------------------------------------------------------------------
Ran 25 tests in 0.199s

**What the automated tests do not cover:** the real look of the window, real mouse and keyboard input, the `PaymentDialog` itself (it is replaced by a fake in the GUI tests), and several of the validation messages in Section 3.4. These were checked manually in Section 8.2.

### 8.4 Debugging and Verification Investigation

**Question (verification investigation).** Section 5.5 says that a sale is saved all-or-nothing. If something fails *after* the first change inside a transaction, is anything left behind? For a payment system this is the worst kind of defect, because the revenue, the author's earnings, and the receipts would no longer agree with each other.

**What we checked.** A purchase makes several changes in order: commission revenue, shipping revenue, the author's earnings, the work's sold count, and last of all the receipt. The failure that matters most is therefore one in the last step. In AT-10, `MarketplaceService._save_receipt` is replaced with a function that raises `sqlite3.OperationalError("disk full")`. A purchase of 5 printed copies is then attempted, so the first four updates have already run when the error happens:

```python
def test_T09_rollback_on_database_error(self):
    self.publish()
    with mock.patch.object(MarketplaceService, "_save_receipt",
                           side_effect=sqlite3.OperationalError("disk full")):
        with self.assertRaises(DatabaseError):
            self.s.buy(1, PrintedCopy(), 5, 2000)
    # the earlier updates in the same transaction were rolled back
    self.assertEqual(self.s.author_report("Ana")["earnings"], 0)
    self.assertEqual(self.s.author_report("Ana")["sold"], 0)
    self.assertEqual(self.s.revenue_summary()["commission"], 0)
```

**Evidence.** The test asserts three things after the failure: the exception is a `DatabaseError` (the message in `Database.transaction()` is “Database error, nothing was saved: …”), and the author's earnings, the sold count, and the commission revenue are all still 0. The line for this test in the run recorded in Section 8.3.4 is the evidence.

**Finding.** The earnings, sold count, and commission updates that ran before the error were undone, so the data stayed consistent. The error was also converted into a readable `DatabaseError`, which the GUI shows in a warning box instead of crashing. No defect was found, so no correction and no retest were needed.

**Limits of this check.** The failure is simulated with a mock, not a real full disk. It was tested at the service level, not through the window. Failures caused by constraints (for example a foreign key pointing to a work that does not exist) are handled by the same `transaction()` code, but they are not covered by a separate automated test.

### 8.5 Observations from Code Review (Not Tested)

While reading our source code we noticed the following points. We did **not** reproduce them in the GUI and did not change the code.

| # | Observation | Effect |
|---|---|---|
| O1 | In `PaymentDialog.add_cash()`, one message, “The payment must be more than zero.”, is used both for a payment of zero or less and for a payment above `MAX_AMOUNT` (PHP 1,000,000). | A very large amount gets a misleading message, although it is still rejected. |
| O2 | If the user cancels the payment dialog after paying part of the total, the partial amount is not recorded anywhere. | By design nothing is saved, but the user must pay again from zero. |
| O3 | `MarketplaceService.buy()` uses the `Product` object (and its price) passed in by the GUI and does not read the merch price again from the database. | We saw no problem in the single-window program because every change refreshes all tabs, but the service itself does not re-check the price. |
| O4 | The bulk-discount thresholds (5 and 10 items) and rates (10% and 15%) are written inside `Order.discount_rate`, not in `config.py`. | Changing the discount rules means editing a model class instead of the settings file. |

### 8.6 Summary of Results

| Group | Cases | Passed | Failed |
|---|---:|---:|---:|
| Manual GUI tests (T1–T14) | 14 | 14 | 0 |
| Automated logic and database tests (AT-01–AT-17) | 17 | 17 | 0 |
| Automated GUI smoke tests (AT-18–AT-25) | 8 | 8 | 0 |

The manual tests and the automated tests check the same business numbers (for example, a total of PHP 1,205.00 and change of PHP 795.00 for five printed copies), so the window, the classes, and the database agree with each other.

## 9. Conclusion and Limitations

### 9.1 Objectives Achieved

1. **Classes for the business rules.** `Product` and its subclasses, `Work`, `Order`, and `Receipt` calculate fees, minimum merch prices, bulk discounts, shipping, and commissions in one place (T2, T6, T7, T8, AT-01–AT-07).
2. **SQLite and CRUD.** Five tables with primary keys, foreign keys, and constraints store the data. Create, read, update, and delete are all implemented (T2, T6, T11, T12), and the data survives a restart (T14, AT-15).
3. **PyQt6 interface.** Four tabs, a payment dialog, and message boxes are connected to the logic through signals and slots (T1–T14, AT-18–AT-25).
4. **Protected data.** Input is validated before payment, SQL is parameterized (AT-17), transactions roll back on failure (AT-09, AT-10), and authors can change only their own works (AT-11).
5. **Tested.** We ran 14 manual GUI tests and 25 automated tests (Section 8).

### 9.2 Limitations

- **No login.** An author is identified only by the name typed in, so anyone who types the same name can edit that author's works.
- **Money is stored as `REAL`.** Amounts are rounded to two decimals in the program, but an accounting system should store whole centavos.
- **No stock limits.** Printed copies and merchandise never sell out.
- **No screen for the platform's revenue or receipt history.** `revenue_summary()`, `stats()`, and `list_receipts()` exist in the service, but `gui.py` does not call them.
- **Deleting a work does not refund fees.** The author's earnings and the receipts stay as records, but the work's sold count disappears with the work (T13).
- **Genre and format lists are enforced in Python only**, not by a `CHECK` in SQL.
- **GUI tests are limited.** The automated GUI tests call the slots directly with fake dialogs; they do not simulate mouse clicks or test the real payment dialog, so those parts were tested by hand.
- **Single user.** We did not consider or test several people using the same database file at the same time.
- **Stock Limits.** There is a limitation to the stocks.
- **User Buying Error.** Users can buy multiple items.
- **No duplications.** Author cannot duplicate his own works.
- **Additional implementation limitations.** Some minor issues remain in the current implementation. The payment dialog uses the same error message for zero, negative, and excessively large payment amounts. Partial payments are not saved when a transaction is cancelled, requiring the user to start the payment process again. The purchasing service also relies on the product information passed by the GUI instead of rechecking the merchandise price in the database. Lastly, the bulk-discount rates and quantity thresholds are defined directly in the `Order` class rather than in `config.py`, making future changes less convenient.

### 9.3 Planned Enhancements (Not Implemented)

1. A revenue and receipts screen that uses the existing service methods.
2. Stock counts for printed copies and merchandise.
3. Author login instead of typing a name.
4. Storing money as integer centavos.
5. Click-level GUI tests with `QTest`, and moving the discount settings into `config.py`.

## 10. References

- Python Software Foundation. *Python 3 documentation* (classes, `abc`, `contextlib`, exceptions). https://docs.python.org/3/
- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Python Software Foundation. *unittest — Unit testing framework*. https://docs.python.org/3/library/unittest.html
- Python Software Foundation. *unittest.mock — mock object library*. https://docs.python.org/3/library/unittest.mock.html
- van Rossum, G., Warsaw, B., and Coghlan, N. *PEP 8 – Style Guide for Python Code* (naming convention for internal attributes with a leading underscore). https://peps.python.org/pep-0008/
- SQLite. *SQLite Foreign Key Support*. https://www.sqlite.org/foreignkeys.html
- SQLite. *SQLite Autoincrement*. https://www.sqlite.org/autoinc.html
- SQLite. *Datatypes In SQLite* (includes collating sequences such as `NOCASE`). https://www.sqlite.org/datatype3.html
- Riverbank Computing. *PyQt6 Documentation*. https://www.riverbankcomputing.com/static/Docs/PyQt6/
- The Qt Company. *Qt 6 Documentation* (widgets, layouts, signals and slots, the `offscreen` platform plugin). https://doc.qt.io/qt-6/
- CS 26 course materials: Exam 3 student instructions and sample technical documentation (used as the format guide).

## Appendix A. Project Layout

```text
creepypasta_hub/
├── main.py            # program start-up: opens the database, builds the window, starts Qt
├── config.py          # fixed settings: fees, prices, limits, genres, merch names, DB file name
├── models.py          # OOP classes: Product family, Work, Order, Receipt, ValidationError
├── database.py        # Database class: SQLite connection, schema, transactions
├── services.py        # MarketplaceService: business logic that joins models and database
├── gui.py             # PyQt6 window, tabs, and payment dialog
├── tests/
│   ├── __init__.py
│   ├── test_logic.py       # 17 automated model, service, and database tests
│   └── test_gui_smoke.py   # 8 automated headless GUI tests
└── creepypasta.db     # SQLite database, created on the first run
```

**Start-up (`main.py`).** `main()` creates the `QApplication` and sets the font to Segoe UI 12 so every label is easy to read. It then opens the database with `Database(config.DB_FILE)`. If that fails, a `QMessageBox` shows the “Database error” message and the program exits with code 1. Otherwise it creates `MainWindow(MarketplaceService(db))`, shows it, runs the Qt event loop with `app.exec()`, and closes the database when the window is closed.

**Imports between the files:** `models.py` imports `config`; `database.py` imports `config`; `services.py` imports `config`, `database`, and `models`; `gui.py` imports `config`, `database` (for `DatabaseError`), `models`, and `services`; `main.py` imports `config`, `database`, `gui`, and `services`.

## Appendix B. Figure Index (Companion PDF)

| Figure | Test | Shows |
|---|---|---|
| 1 | T1 | Start-up with an empty Catalog |
| 2.1–2.4 | T2 | Publishing a featured work: fee, receipt, status message, Catalog |
| 3 | T3 | “Title cannot be blank.” warning |
| 4–4.1 | T4 | Partial payment and the receipt |
| 5–5.1 | T5 | Non-numeric payment and cancellation |
| 6–6.3 | T6 | Adding a Mug: My works, receipt, Catalog |
| 7–7.1 | T7 | Order summary and receipt for five printed copies |
| 8–8.1 | T8 | Order summary and receipt for ten printed copies |
| 9 | T9 | Author earnings report |
| 10 | T10 | “No author found with that name.” warning |
| 11–11.2 | T11 | Updating title, genre, and Mug price |
| 12–12.2 | T12 | Deleting the Mug and the work, with confirmation |
| 13 | T13 | Earnings kept after deleting the work |
| 14 | T14 | Catalog after restarting the program |

## Appendix C. How to Run the Program and the Tests

Open a terminal in the project folder (the one that contains `main.py`).

```text
pip install PyQt6                           # once
python main.py                              # start the application
python -m unittest discover -v tests        # run all 25 automated tests
python -m unittest tests.test_gui_smoke -v  # run only the 8 GUI smoke tests
```

The program creates `creepypasta.db` in the project folder on the first run. The automated tests use in-memory databases (and one temporary file), so they never change `creepypasta.db`. Delete `creepypasta.db` before repeating the manual tests, because T1 needs a new database.

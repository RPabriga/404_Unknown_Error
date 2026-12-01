"""services.py - the business logic. The GUI calls these methods; they use the
model classes for the rules and the Database class for saving (always with
parameterized SQL: values are passed separately, never joined into the text)."""
import config
from database import Database
from models import (DigitalCopy, PrintedCopy, MerchItem, Work, Order, Receipt,
                    ValidationError)


class MarketplaceService:
    def __init__(self, db: Database):
        self.db = db

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _check_cash(total, cash_paid):
        if round(cash_paid, 2) < round(total, 2):
            raise ValidationError("The cash paid is less than the total.")

    def _save_receipt(self, conn, receipt):
        cur = conn.execute(
            "INSERT INTO receipts (receipt_type, description, total, cash_paid, "
            "change_amount, discount) VALUES (?, ?, ?, ?, ?, ?)",
            (receipt.receipt_type, receipt.description, receipt.total,
             receipt.cash_paid, receipt.change, receipt.discount))
        receipt.receipt_id = cur.lastrowid

    @staticmethod
    def _add_revenue(conn, category, amount):
        conn.execute("UPDATE revenue SET amount = amount + ? WHERE category = ?",
                     (amount, category))

    def _own_work(self, author, work_id):
        """Return the work only if it exists AND belongs to this author."""
        rows = self.db.query(
            "SELECT w.*, a.name AS author FROM works w JOIN authors a USING (author_id) "
            "WHERE w.work_id = ?", (work_id,))
        if not rows or rows[0]["author"].casefold() != (author or "").strip().casefold():
            raise ValidationError("You can only choose your own works.")
        return rows[0]

    # -------------------------------------------------------------- READ
    def list_works(self, author=None):
        sql = ("SELECT w.work_id, w.title, a.name AS author, w.genre, w.format, "
               "w.featured, w.sold FROM works w JOIN authors a USING (author_id) ")
        params = ()
        if author is not None:
            sql += "WHERE a.name = ? "          # NOCASE collation: capital letters don't matter
            params = (author.strip(),)
        return self.db.query(sql + "ORDER BY w.work_id", params)

    def list_merch(self, work_id):
        return self.db.query("SELECT * FROM merch_items WHERE work_id = ? ORDER BY merch_id",
                             (work_id,))

    def products_for_work(self, work_id):
        """Digital copy, printed copy, then the merch of the work (polymorphic list)."""
        products = [DigitalCopy(), PrintedCopy()]
        for row in self.list_merch(work_id):
            products.append(MerchItem(row["name"], row["price"], row["merch_id"], work_id))
        return products

    def author_report(self, name):
        name = (name or "").strip()
        if not name:
            raise ValidationError("Author name cannot be blank.")
        rows = self.db.query("SELECT * FROM authors WHERE name = ?", (name,))
        if not rows:
            raise ValidationError("No author found with that name.")
        works = self.list_works(rows[0]["name"])
        return {"name": rows[0]["name"], "earnings": rows[0]["earnings"], "works": works,
                "sold": sum(w["sold"] for w in works)}

    def revenue_summary(self):
        return {r["category"]: r["amount"] for r in self.db.query("SELECT * FROM revenue")}

    def stats(self):
        """Numbers for the dashboard at the top of the window."""
        row = self.db.query(
            "SELECT (SELECT COUNT(*) FROM works) AS works, "
            "(SELECT COALESCE(SUM(sold), 0) FROM works) AS sold, "
            "(SELECT COUNT(*) FROM authors) AS authors")[0]
        return {"works": row["works"], "sold": row["sold"], "authors": row["authors"],
                "revenue": sum(self.revenue_summary().values())}

    def list_receipts(self):
        return self.db.query("SELECT * FROM receipts ORDER BY receipt_id DESC")

    # ------------------------------------------------------------ CREATE
    @staticmethod
    def quote_publishing_fee(story_format, featured):
        return Work("x", "x", config.GENRES[0], story_format, featured).publishing_fee()

    def publish_work(self, author, title, genre, story_format, featured, cash_paid):
        work = Work(author, title, genre, story_format, featured)   # validates the input
        fee = work.publishing_fee()
        self._check_cash(fee, cash_paid)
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
        return work, receipt

    def add_merch(self, author, work_id, merch_name, price, cash_paid):
        work = self._own_work(author, work_id)
        item = MerchItem(merch_name, price)             # validates the minimum price
        self._check_cash(config.MERCH_SETUP_FEE, cash_paid)
        with self.db.transaction() as conn:
            conn.execute("INSERT INTO merch_items (work_id, name, price) VALUES (?, ?, ?)",
                         (work["work_id"], item.name, item.unit_price))
            self._add_revenue(conn, "merch_setup", config.MERCH_SETUP_FEE)
            receipt = Receipt("Merch Set-up Fee", f"{item.name} for Work #{work['work_id']}",
                              config.MERCH_SETUP_FEE, cash_paid)
            self._save_receipt(conn, receipt)
        return receipt

    # ------------------------------------------------------------ BUY
    def buy(self, work_id, product, quantity, cash_paid):
        rows = self.db.query(
            "SELECT w.work_id, w.title, a.author_id FROM works w "
            "JOIN authors a USING (author_id) WHERE w.work_id = ?", (work_id,))
        if not rows:
            raise ValidationError("That work does not exist.")
        work = rows[0]
        order = Order(product, quantity)
        self._check_cash(order.total, cash_paid)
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
        return order, receipt

    # ------------------------------------------------------------ UPDATE
    def update_title(self, author, work_id, new_title):
        work = self._own_work(author, work_id)
        probe = Work(work["author"], new_title, work["genre"], work["format"])  # validates
        with self.db.transaction() as conn:
            conn.execute("UPDATE works SET title = ? WHERE work_id = ?",
                         (probe.title, work["work_id"]))

    def update_genre(self, author, work_id, new_genre):
        work = self._own_work(author, work_id)
        probe = Work(work["author"], work["title"], new_genre, work["format"])  # validates
        with self.db.transaction() as conn:
            conn.execute("UPDATE works SET genre = ? WHERE work_id = ?",
                         (probe.genre, work["work_id"]))

    def update_merch_price(self, author, work_id, merch_id, new_price):
        self._own_work(author, work_id)
        rows = self.db.query("SELECT * FROM merch_items WHERE merch_id = ? AND work_id = ?",
                             (merch_id, work_id))
        if not rows:
            raise ValidationError("That merch item does not belong to this work.")
        item = MerchItem(rows[0]["name"], rows[0]["price"], merch_id, work_id)
        item.set_price(new_price)                       # raises if below the minimum
        with self.db.transaction() as conn:
            conn.execute("UPDATE merch_items SET price = ? WHERE merch_id = ?",
                         (item.unit_price, merch_id))

    # ------------------------------------------------------------ DELETE
    def delete_work(self, author, work_id):
        work = self._own_work(author, work_id)
        with self.db.transaction() as conn:
            # merch rows are removed by ON DELETE CASCADE; fees are not refunded and
            # the author's earnings and old receipts stay as records
            conn.execute("DELETE FROM works WHERE work_id = ?", (work["work_id"],))

    def delete_merch(self, author, work_id, merch_id):
        self._own_work(author, work_id)
        with self.db.transaction() as conn:
            cur = conn.execute("DELETE FROM merch_items WHERE merch_id = ? AND work_id = ?",
                               (merch_id, work_id))
            if cur.rowcount == 0:
                raise ValidationError("That merch item does not belong to this work.")
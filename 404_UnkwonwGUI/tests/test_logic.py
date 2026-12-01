"""Run from the project folder:  python -m unittest discover -v tests"""
import os
import sqlite3
import tempfile
import unittest
from unittest import mock

from database import Database, DatabaseError
from models import DigitalCopy, MerchItem, Order, PrintedCopy, ValidationError, Work
from services import MarketplaceService


class Base(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.s = MarketplaceService(self.db)

    def publish(self, author="Ana", title="Dark Door", featured=True, cash=500):
        return self.s.publish_work(author, title, "Horror", "Short story", featured, cash)

    def count(self, table):
        return self.db.query(f"SELECT COUNT(*) AS n FROM {table}")[0]["n"]


class TestRules(Base):
    def test_T01_discount_boundaries(self):
        rates = [Order(PrintedCopy(), q).discount_rate for q in (4, 5, 9, 10)]
        self.assertEqual(rates, [0.0, 0.10, 0.10, 0.15])

    def test_T02_publish_featured_and_overpay(self):
        work, receipt = self.publish()
        self.assertEqual((work.work_id, receipt.total, receipt.change), (1, 250.0, 250.0))
        self.assertEqual(self.s.revenue_summary()["publishing"], 250.0)

    def test_T03_buy_5_printed_pays_shipping(self):
        self.publish()
        order, receipt = self.s.buy(1, PrintedCopy(), 5, 2000)
        self.assertEqual((order.total, order.commission, order.shipping), (1205.0, 112.5, 80.0))
        self.assertEqual(receipt.change, 795.0)
        self.assertEqual(self.s.author_report("Ana")["earnings"], 1012.5)
        self.assertEqual(self.s.author_report("Ana")["sold"], 5)

    def test_T04_buy_10_printed_free_shipping(self):
        self.publish()
        order, _ = self.s.buy(1, PrintedCopy(), 10, 3000)
        self.assertEqual((order.discount, order.shipping, order.total), (375.0, 0.0, 2125.0))

    def test_T05_digital_never_ships(self):
        order = Order(DigitalCopy(), 1)
        self.assertEqual((order.shipping, order.total), (0.0, 50.0))

    def test_T06_quantity_limits(self):
        for q in (0, 51):
            with self.assertRaises(ValidationError):
                Order(PrintedCopy(), q)

    def test_T07_merch_minimum_price(self):
        with self.assertRaises(ValidationError):
            MerchItem("T-Shirt", 349.99)
        self.assertEqual(MerchItem("T-Shirt", 350).unit_price, 350.0)

    def test_blank_fields_rejected(self):
        with self.assertRaises(ValidationError):
            Work("Ana", "   ", "Horror", "Short story")
        with self.assertRaises(ValidationError):
            Work("", "Title", "Horror", "Short story")


class TestDatabase(Base):
    def test_T08_insufficient_cash_saves_nothing(self):
        with self.assertRaises(ValidationError):
            self.publish(cash=100)
        self.assertEqual((self.count("works"), self.count("receipts")), (0, 0))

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

    def test_T10_ownership_enforced(self):
        self.publish("Ana")
        for call in (lambda: self.s.update_title("Ben", 1, "Hacked"),
                     lambda: self.s.delete_work("Ben", 1),
                     lambda: self.s.add_merch("Ben", 1, "Mug", 300, 300)):
            with self.assertRaises(ValidationError):
                call()
        self.assertEqual(self.s.list_works()[0]["title"], "Dark Door")

    def test_author_name_not_case_sensitive(self):
        self.publish("Ana")
        self.s.update_title("ANA", 1, "New Title")
        self.assertEqual(self.s.author_report("ana")["name"], "Ana")
        self.publish("ANA", "Second", False, 150)           # same author, not a new one
        self.assertEqual(self.count("authors"), 1)

    def test_T11_delete_work_cascades_and_ids_not_reused(self):
        self.publish()
        self.s.add_merch("Ana", 1, "Mug", 250, 300)
        self.s.buy(1, DigitalCopy(), 1, 50)
        self.s.delete_work("Ana", 1)
        self.assertEqual((self.count("works"), self.count("merch_items")), (0, 0))
        self.assertGreater(self.s.author_report("Ana")["earnings"], 0)   # earnings kept
        work, _ = self.publish("Ana", "Third", False, 150)
        self.assertEqual(work.work_id, 2)                                # ID 1 is not reused

    def test_update_merch_price_and_delete_merch(self):
        self.publish()
        self.s.add_merch("Ana", 1, "Mug", 250, 300)
        merch_id = self.s.list_merch(1)[0]["merch_id"]
        with self.assertRaises(ValidationError):
            self.s.update_merch_price("Ana", 1, merch_id, 100)
        self.s.update_merch_price("Ana", 1, merch_id, 300)
        self.assertEqual(self.s.list_merch(1)[0]["price"], 300)
        self.s.delete_merch("Ana", 1, merch_id)
        self.assertEqual(self.count("merch_items"), 0)

    def test_T12_data_persists_after_reopen(self):
        path = os.path.join(tempfile.mkdtemp(), "t.db")
        db = Database(path)
        MarketplaceService(db).publish_work("Ana", "Dark Door", "Horror", "Short story", True, 250)
        db.close()
        again = MarketplaceService(Database(path))
        self.assertEqual(again.list_works()[0]["title"], "Dark Door")

    def test_unknown_author_report(self):
        with self.assertRaises(ValidationError):
            self.s.author_report("Nobody")

    def test_sql_injection_text_is_just_text(self):
        self.publish(title="x'); DROP TABLE works;--")
        self.assertEqual(self.count("works"), 1)


if __name__ == "__main__":
    unittest.main()
"""Headless GUI test (no window is shown):  python -m unittest tests.test_gui_smoke -v
Dialogs are replaced with fake answers so the real slots, service and SQLite run."""
import os
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtWidgets import QApplication, QInputDialog, QMessageBox

import gui
from database import Database
from services import MarketplaceService

app = QApplication.instance() or QApplication([])


class TestGui(unittest.TestCase):
    def setUp(self):
        self.service = MarketplaceService(Database(":memory:"))
        self.win = gui.MainWindow(self.service)
        self.errors, self.receipts = [], []
        for target, value in (("show_error", lambda p, e: self.errors.append(str(e))),
                              ("show_receipt", lambda p, r: self.receipts.append(r))):
            patcher = mock.patch.object(gui, target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def publish(self, author="Ana", title="Dark Door", paid=500.0):
        tab = self.win.pages[0]
        tab.author.setText(author)
        tab.title.setText(title)
        tab.featured.setChecked(True)
        with mock.patch.object(gui, "collect_payment", return_value=paid):
            tab.publish()

    def test_fee_label_updates(self):
        tab = self.win.pages[0]
        self.assertEqual(tab.fee_label.text(), "PHP 150.00")
        tab.featured.setChecked(True)
        self.assertEqual(tab.fee_label.text(), "PHP 250.00")
        tab.format.setCurrentIndex(1)
        self.assertEqual(tab.fee_label.text(), "PHP 400.00")

    def test_publish_updates_other_tabs(self):
        self.publish()
        self.assertEqual(self.receipts[0].change, 250.0)
        self.assertEqual(self.win.pages[2].table.rowCount(), 1)       # catalog
        self.assertEqual(self.win.pages[3].work_box.count(), 1)       # buy tab

    def test_blank_title_shows_error_and_saves_nothing(self):
        self.publish(title="  ")
        self.assertEqual(self.errors, ["Title cannot be blank."])
        self.assertEqual(self.service.list_works(), [])

    def test_cancelled_payment_saves_nothing(self):
        self.publish(paid=None)
        self.assertEqual(self.service.list_works(), [])

    def test_buy_summary_and_purchase(self):
        self.publish()
        buy = self.win.pages[3]
        buy.product_box.setCurrentIndex(1)           # printed copy
        buy.quantity.setValue(5)
        self.assertEqual(buy.total_label.text(), "PHP 1,205.00")
        self.assertIn("Bulk discount (10%)", buy.summary.text())
        with mock.patch.object(gui, "collect_payment", return_value=2000.0):
            buy.buy()
        self.assertEqual(self.receipts[-1].change, 795.0)
        self.assertEqual(self.service.author_report("Ana")["earnings"], 1012.5)

    def test_author_workflow_add_edit_delete(self):
        self.publish()
        mine = self.win.pages[1]
        mine.author_edit.setText("ana")
        mine.load_works()
        self.assertEqual(mine.table.rowCount(), 1)
        mine.table.selectRow(0)
        with mock.patch.object(gui, "collect_payment", return_value=300.0), \
             mock.patch.object(QInputDialog, "getItem", return_value=("Mug (lowest price PHP 250.00)", True)), \
             mock.patch.object(QInputDialog, "getDouble", return_value=(250.0, True)):
            mine.add_merch()
        self.assertEqual(self.service.list_merch(1)[0]["name"], "Mug")
        with mock.patch.object(QInputDialog, "getText", return_value=("New Title", True)):
            mine.edit_title()
        self.assertEqual(mine.table.item(0, 1).text(), "New Title")
        with mock.patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
            mine.delete_work()
        self.assertEqual(self.service.list_works(), [])
        self.assertEqual(mine.table.rowCount(), 0)

    def test_must_select_a_row(self):
        mine = self.win.pages[1]
        mine.author_edit.setText("Nobody")
        mine.load_works()
        mine.edit_title()
        self.assertIn("Select one of your works in the table first.", self.errors)

    def test_author_report_button(self):
        self.publish()
        mine = self.win.pages[1]
        mine.author_edit.setText("ANA")
        with mock.patch.object(QMessageBox, "information") as info:
            mine.show_report()
        self.assertIn("Author: Ana", info.call_args[0][2])


if __name__ == "__main__":
    unittest.main()
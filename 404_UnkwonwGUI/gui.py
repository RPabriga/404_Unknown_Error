"""gui.py - the PyQt6 windows of CreepyPasta Hub (simple version).

Flow of every action:
    user clicks a button -> slot (event handler) in a tab -> MarketplaceService
    (business rules + SQLite) -> message box / table refresh as feedback.

Everything sits in layouts, so the window can be resized or maximized.
"""
import html

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout,
    QHeaderView, QInputDialog, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QSizePolicy, QSpinBox, QTableWidget, QTableWidgetItem, QTabWidget,
    QVBoxLayout, QWidget)

import config
from database import DatabaseError
from models import MerchItem, Order, ValidationError, Work
from services import MarketplaceService


# ------------------------------------------------------------------ helpers
def money(value):
    return f"PHP {value:,.2f}"


def show_error(parent, error):
    QMessageBox.warning(parent, "Cannot continue", str(error))


def show_receipt(parent, receipt):
    box = QMessageBox(parent)
    box.setWindowTitle("Receipt")
    box.setText("<pre>" + html.escape(receipt.format()) + "</pre>")   # <pre> keeps the columns aligned
    box.exec()


def field(widget):
    """Make an input taller and let it use the full width of its row."""
    widget.setMinimumHeight(34)
    widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    return widget


def make_button(text):
    button = QPushButton(text)
    button.setMinimumHeight(38)
    return button


def emphasize(label):
    """Bold and a little bigger, for the fee and the total."""
    font = label.font()
    font.setBold(True)
    font.setPointSize(font.pointSize() + 2)
    label.setFont(font)


def make_form():
    form = QFormLayout()
    form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
    form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    form.setVerticalSpacing(14)
    form.setHorizontalSpacing(16)
    return form


def center(layout, max_width=620):
    """Put a form in the middle of the page and stop it from getting too wide."""
    box = QWidget()
    box.setLayout(layout)
    box.setMaximumWidth(max_width)
    row = QHBoxLayout()
    row.addStretch(1)
    row.addWidget(box, 100)
    row.addStretch(1)
    return row


def make_table(headers, stretch_column):
    """Read-only table. Columns fit their text; `stretch_column` takes the spare width."""
    table = QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(34)
    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    header.setSectionResizeMode(stretch_column, QHeaderView.ResizeMode.Stretch)
    return table


def fill_table(table, rows):
    table.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            table.setItem(r, c, QTableWidgetItem(str(value)))


# ---------------------------------------------------------------- payment
class PaymentDialog(QDialog):
    """Asks for cash, in one or more amounts, until the total is paid."""

    def __init__(self, total, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Payment")
        self.setMinimumWidth(420)
        self.total = round(total, 2)
        self.paid = 0.0
        self.info = QLabel()
        self.cash = field(QLineEdit())
        self.cash.setPlaceholderText("Type the cash amount, for example 500")
        self.message = QLabel()                   # short error text under the box
        add_button = make_button("Add cash")
        cancel_button = make_button("Cancel payment")

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(cancel_button)
        buttons.addWidget(add_button)
        layout = QVBoxLayout(self)
        layout.addWidget(self.info)
        layout.addWidget(self.cash)
        layout.addWidget(self.message)
        layout.addLayout(buttons)

        add_button.clicked.connect(self.add_cash)         # signal -> slot
        self.cash.returnPressed.connect(self.add_cash)    # pressing Enter does the same
        cancel_button.clicked.connect(self.reject)
        self._refresh()

    def _refresh(self):
        self.info.setText(f"Total to pay: {money(self.total)}\n"
                          f"Still to pay: {money(self.total - self.paid)}")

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


def collect_payment(parent, total):
    """Returns the cash paid, or None if the user cancelled."""
    dialog = PaymentDialog(total, parent)
    return dialog.paid if dialog.exec() == QDialog.DialogCode.Accepted else None


# ------------------------------------------------------------------- tabs
class Tab(QWidget):
    """Base class of every tab: two signals and an empty refresh()."""
    data_changed = pyqtSignal()       # tells the other tabs to reload their data
    message = pyqtSignal(str)         # text for the status bar at the bottom

    def __init__(self, service):
        super().__init__()
        self.service = service

    def refresh(self):
        pass


class PublishTab(Tab):
    def __init__(self, service):
        super().__init__(service)
        self.author = field(QLineEdit())
        self.title = field(QLineEdit())
        self.genre = field(QComboBox())
        self.genre.addItems(config.GENRES)
        self.format = field(QComboBox())
        for name, fee in zip(config.STORY_FORMATS, config.PUBLISHING_FEES):
            self.format.addItem(f"{name} - {money(fee)}")
        self.featured = QCheckBox(f"Featured (extra {money(config.FEATURED_FEE)})")
        self.fee_label = QLabel()
        button = make_button("Publish and pay")

        form = make_form()
        form.addRow("Author name:", self.author)
        form.addRow("Title:", self.title)
        form.addRow("Genre:", self.genre)
        form.addRow("Story format:", self.format)
        form.addRow("", self.featured)
        form.addRow("Fee to pay:", self.fee_label)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        page = QVBoxLayout()
        page.setSpacing(14)
        page.addWidget(QLabel("Fill in the form, then click \"Publish and pay\"."))
        page.addLayout(form)
        page.addWidget(button)
        root.addLayout(center(page))
        root.addStretch(1)
        emphasize(self.fee_label)

        self.format.currentIndexChanged.connect(self.update_fee)
        self.featured.toggled.connect(self.update_fee)
        button.clicked.connect(self.publish)
        self.update_fee()

    def _format_name(self):
        return config.STORY_FORMATS[self.format.currentIndex()]

    def update_fee(self):
        fee = self.service.quote_publishing_fee(self._format_name(), self.featured.isChecked())
        self.fee_label.setText(money(fee))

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


class MyWorksTab(Tab):
    """For authors: earnings report, add merch, update and delete. Only the works of
    the typed author are listed, and the service checks ownership again on every change."""

    def __init__(self, service):
        super().__init__(service)
        self.author = ""
        self.author_edit = field(QLineEdit())
        self.author_edit.setPlaceholderText("Type your author name")
        load = make_button("Load my works")
        report = make_button("Earnings report")
        self.table = make_table(["ID", "Title", "Genre", "Format", "Featured", "Sold"], 1)

        top = QHBoxLayout()
        top.addWidget(QLabel("Author name:"))
        top.addWidget(self.author_edit, 1)
        top.addWidget(load)
        top.addWidget(report)
        bottom = QHBoxLayout()
        for text, slot in (("Change title", self.edit_title), ("Change genre", self.edit_genre),
                           ("Delete work", self.delete_work), ("Add merch", self.add_merch),
                           ("Change merch price", self.edit_price),
                           ("Delete merch", self.delete_merch)):
            button = make_button(text)
            button.clicked.connect(slot)
            bottom.addWidget(button)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        steps = QLabel("1. Type your name and click \"Load my works\".   "
                       "2. Click a work in the table.   3. Click a button below.")
        steps.setWordWrap(True)
        root.addWidget(steps)
        root.addLayout(top)
        root.addWidget(self.table, 1)               # the table takes the spare height
        root.addLayout(bottom)

        load.clicked.connect(self.load_works)
        self.author_edit.returnPressed.connect(self.load_works)
        report.clicked.connect(self.show_report)

    def refresh(self):
        if self.author:
            self._show_works()

    def _selected_id(self):
        row = self.table.currentRow()
        return int(self.table.item(row, 0).text()) if row >= 0 else None

    def _show_works(self):
        selected = self._selected_id()               # remember it so the same work stays selected
        rows = self.service.list_works(self.author)
        fill_table(self.table, [(w["work_id"], w["title"], w["genre"], w["format"],
                                 "Yes" if w["featured"] else "No", w["sold"]) for w in rows])
        for r in range(self.table.rowCount()):
            if int(self.table.item(r, 0).text()) == selected:
                self.table.selectRow(r)
        return rows

    def load_works(self):
        name = self.author_edit.text().strip()
        if not name:
            show_error(self, ValidationError("Author name cannot be blank."))
            return
        self.author = name
        try:
            found = self._show_works()
        except DatabaseError as error:
            show_error(self, error)
            return
        self.message.emit(f"Showing the works of {name}." if found
                          else "No works found under that author name.")

    def show_report(self):
        try:
            data = self.service.author_report(self.author_edit.text())
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        lines = [f"Author: {data['name']}",
                 f"Earnings (after platform commission): {money(data['earnings'])}",
                 f"Published works: {len(data['works'])}",
                 f"Copies/items sold: {data['sold']}"]
        lines += [f"   #{w['work_id']} {w['title']} - {w['sold']} sold" for w in data["works"]]
        QMessageBox.information(self, "Author earnings report", "\n".join(lines))

    def _selected_work_id(self):
        work_id = self._selected_id()
        if work_id is None:
            raise ValidationError("Select one of your works in the table first.")
        return work_id

    def _choose_merch(self, work_id, text_label):
        merch = self.service.list_merch(work_id)
        if not merch:
            raise ValidationError("This work has no merch yet.")
        names = [f"{m['name']} - {money(m['price'])}" for m in merch]
        text, ok = QInputDialog.getItem(self, "Merch", text_label, names, 0, False)
        return merch[names.index(text)] if ok else None

    def add_merch(self):
        try:
            work_id = self._selected_work_id()
            labels = [f"{n} (lowest price {money(p)})"
                      for n, p in zip(config.MERCH_NAMES, config.MERCH_MIN_PRICES)]
            text, ok = QInputDialog.getItem(self, "Add merch", "Merch type:", labels, 0, False)
            if not ok:
                return
            index = labels.index(text)
            minimum = config.MERCH_MIN_PRICES[index]
            price, ok = QInputDialog.getDouble(self, "Add merch", "Selling price (PHP):",
                                               minimum, minimum, config.MAX_AMOUNT, 2)
            if not ok:
                return
            MerchItem(config.MERCH_NAMES[index], price)      # check the price before asking for cash
            paid = collect_payment(self, config.MERCH_SETUP_FEE)
            if paid is None:
                self.message.emit("Payment cancelled. No transaction was made.")
                return
            receipt = self.service.add_merch(self.author, work_id,
                                             config.MERCH_NAMES[index], price, paid)
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit(f"Done! {config.MERCH_NAMES[index]} is now on sale for Work #{work_id}.")
        show_receipt(self, receipt)
        self.data_changed.emit()

    def edit_title(self):
        try:
            work_id = self._selected_work_id()
            title, ok = QInputDialog.getText(self, "Change title", "New title:")
            if not ok:
                return
            self.service.update_title(self.author, work_id, title)
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit("Title updated.")
        self.data_changed.emit()

    def edit_genre(self):
        try:
            work_id = self._selected_work_id()
            genre, ok = QInputDialog.getItem(self, "Change genre", "New genre:",
                                             list(config.GENRES), 0, False)
            if not ok:
                return
            self.service.update_genre(self.author, work_id, genre)
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit(f"Genre changed to {genre}.")
        self.data_changed.emit()

    def edit_price(self):
        try:
            work_id = self._selected_work_id()
            item = self._choose_merch(work_id, "Merch to change:")
            if item is None:
                return
            minimum = MerchItem.minimum_price(item["name"])
            price, ok = QInputDialog.getDouble(self, "Change price", "New price (PHP):",
                                               max(item["price"], minimum), minimum,
                                               config.MAX_AMOUNT, 2)
            if not ok:
                return
            self.service.update_merch_price(self.author, work_id, item["merch_id"], price)
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit(f"{item['name']} price is now {money(price)}.")
        self.data_changed.emit()

    def delete_work(self):
        try:
            work_id = self._selected_work_id()
            answer = QMessageBox.question(
                self, "Delete work",
                f"Delete Work #{work_id} and all its merch for good? Fees are not refunded.")
            if answer != QMessageBox.StandardButton.Yes:
                self.message.emit("Cancelled. Nothing was deleted.")
                return
            self.service.delete_work(self.author, work_id)
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit(f"Work #{work_id} and its merch were deleted.")
        self.data_changed.emit()

    def delete_merch(self):
        try:
            work_id = self._selected_work_id()
            item = self._choose_merch(work_id, "Merch to delete:")
            if item is None:
                return
            answer = QMessageBox.question(
                self, "Delete merch",
                f"Delete the {item['name']}? The set-up fee is not refunded.")
            if answer != QMessageBox.StandardButton.Yes:
                self.message.emit("Cancelled. Nothing was deleted.")
                return
            self.service.delete_merch(self.author, work_id, item["merch_id"])
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit(f"{item['name']} was deleted.")
        self.data_changed.emit()


class CatalogTab(Tab):
    def __init__(self, service):
        super().__init__(service)
        self.table = make_table(["ID", "Title", "Author", "Genre", "Format",
                                 "Featured", "Sold", "Merch"], 1)
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.addWidget(QLabel("All published works. To buy one, go to the \"Buy\" tab."))
        root.addWidget(self.table, 1)

    def refresh(self):
        rows = []
        for w in self.service.list_works():
            merch = "; ".join(f"{m['name']} {money(m['price'])}"
                              for m in self.service.list_merch(w["work_id"]))
            rows.append((w["work_id"], w["title"], w["author"], w["genre"], w["format"],
                         "FEATURED" if w["featured"] else "", w["sold"], merch))
        fill_table(self.table, rows)


class BuyTab(Tab):
    def __init__(self, service):
        super().__init__(service)
        self.products = []
        self.work_box = field(QComboBox())
        self.product_box = field(QComboBox())
        self.quantity = field(QSpinBox())
        self.quantity.setRange(1, config.MAX_QUANTITY)
        self.summary = QLabel()
        self.total_label = QLabel()
        self.buy_button = make_button("Buy and pay")

        form = make_form()
        form.addRow("Work:", self.work_box)
        form.addRow("Item:", self.product_box)
        form.addRow("Quantity:", self.quantity)
        form.addRow("Order:", self.summary)
        form.addRow("Total to pay:", self.total_label)

        rules = QLabel("10% off for 5-9 items, 15% off for 10 or more. Printed copies and "
                       f"merch cost {money(config.SHIPPING_FEE)} shipping when the order is "
                       f"under {money(config.FREE_SHIPPING_MIN)}; digital copies have no shipping.")
        rules.setWordWrap(True)
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        page = QVBoxLayout()
        page.setSpacing(14)
        page.addWidget(rules)
        page.addLayout(form)
        page.addWidget(self.buy_button)
        root.addLayout(center(page))
        root.addStretch(1)
        emphasize(self.total_label)

        self.work_box.currentIndexChanged.connect(self.load_products)
        self.product_box.currentIndexChanged.connect(self.update_summary)
        self.quantity.valueChanged.connect(self.update_summary)
        self.buy_button.clicked.connect(self.buy)

    def refresh(self):
        current = self.work_box.currentData()
        self.work_box.blockSignals(True)             # don't react while the list is rebuilt
        self.work_box.clear()
        for w in self.service.list_works():
            self.work_box.addItem(f"#{w['work_id']} {w['title']} by {w['author']}", w["work_id"])
        self.work_box.setCurrentIndex(max(self.work_box.findData(current), 0))
        self.work_box.blockSignals(False)
        self.load_products()

    def load_products(self):
        work_id = self.work_box.currentData()
        self.products = self.service.products_for_work(work_id) if work_id else []
        self.product_box.blockSignals(True)
        self.product_box.clear()
        for p in self.products:
            self.product_box.addItem(f"{p.name} - {money(p.unit_price)}")
        self.product_box.blockSignals(False)
        self.update_summary()

    def _order(self):
        index = self.product_box.currentIndex()
        return Order(self.products[index], self.quantity.value()) if index >= 0 else None

    def update_summary(self):
        order = self._order()
        self.buy_button.setEnabled(order is not None)
        if order is None:
            self.summary.setText("No works to buy yet. Publish one first.")
            self.total_label.setText("")
            return
        lines = [f"{order.quantity} x {order.product.name}: {money(order.subtotal)}"]
        if order.discount > 0:
            lines.append(f"Bulk discount ({order.discount_rate:.0%}): -{money(order.discount)}")
        if order.product.is_physical:
            lines.append("Shipping: " + (money(order.shipping) if order.shipping else "FREE"))
        self.summary.setText("\n".join(lines))
        self.total_label.setText(money(order.total))

    def buy(self):
        try:
            order = self._order()
            if order is None:
                raise ValidationError("There is nothing to buy yet.")
            paid = collect_payment(self, order.total)
            if paid is None:
                self.message.emit("Payment cancelled. No transaction was made.")
                return
            order, receipt = self.service.buy(self.work_box.currentData(), order.product,
                                              order.quantity, paid)
        except (ValidationError, DatabaseError) as error:
            show_error(self, error)
            return
        self.message.emit(f"Thank you! You ordered {order.quantity} x {order.product.name}.")
        show_receipt(self, receipt)
        self.data_changed.emit()


# ------------------------------------------------------------- main window
class MainWindow(QMainWindow):
    def __init__(self, service: MarketplaceService):
        super().__init__()
        self.setWindowTitle("CreepyPasta Hub")
        self.resize(1000, 650)     # no fixed minimum: Qt stops shrinking when the layout needs the space

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.pages = [PublishTab(service), MyWorksTab(service), CatalogTab(service),
                      BuyTab(service)]
        for page, name in zip(self.pages, ["Publish a work", "My works", "Catalog", "Buy"]):
            self.tabs.addTab(page, name)
            page.data_changed.connect(self.refresh_all)           # a change in one tab ...
            page.message.connect(self.statusBar().showMessage)    # ... updates all the others
        self.statusBar().showMessage("Ready.")
        self.refresh_all()

    def refresh_all(self):
        for page in self.pages:
            page.refresh()
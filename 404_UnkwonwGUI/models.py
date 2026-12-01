"""models.py - the classes (OOP part) of CreepyPasta Hub.

Class overview
    ValidationError             custom exception for rule violations
    Product (abstract)          anything a reader can buy
      DigitalCopy               a product with no shipping
      PhysicalProduct           a product that may need shipping
        PrintedCopy
        MerchItem               has its own price and a minimum price per type
    Work                        a published story (encapsulated, validated)
    Order                       computes subtotal, discount, shipping, total, commission
    Receipt                     result of a payment
"""
from abc import ABC, abstractmethod

import config


class ValidationError(Exception):
    """Raised when input or an operation breaks a business rule."""


# ---------------------------------------------------------------- products
class Product(ABC):
    """Base class of everything that can be bought.

    The attributes start with an underscore (encapsulation): other code reads
    them through properties and cannot put a bad value in by accident.
    """

    def __init__(self, name, unit_price):
        self._name = name
        self._unit_price = float(unit_price)

    @property
    def name(self):
        return self._name

    @property
    def unit_price(self):
        return self._unit_price

    @property
    @abstractmethod
    def is_physical(self):
        """True for items that are shipped."""

    @abstractmethod
    def shipping(self, net_amount):
        """Shipping fee for an order whose discounted amount is net_amount."""


class DigitalCopy(Product):
    def __init__(self):
        super().__init__("Digital copy", config.DIGITAL_PRICE)

    @property
    def is_physical(self):
        return False

    def shipping(self, net_amount):          # polymorphism: digital never ships
        return 0.0


class PhysicalProduct(Product):
    """Shared shipping rule of printed copies and merch."""

    @property
    def is_physical(self):
        return True

    def shipping(self, net_amount):          # polymorphism: same method, different rule
        return config.SHIPPING_FEE if net_amount < config.FREE_SHIPPING_MIN else 0.0


class PrintedCopy(PhysicalProduct):
    def __init__(self):
        super().__init__("Printed copy", config.PRINT_PRICE)


class MerchItem(PhysicalProduct):
    def __init__(self, name, price, merch_id=None, work_id=None):
        if name not in config.MERCH_NAMES:
            raise ValidationError(f"Unknown merch type: {name}")
        super().__init__(name, price)
        self.merch_id = merch_id
        self.work_id = work_id
        self.set_price(price)                # validates the minimum price

    @staticmethod
    def minimum_price(name):
        return config.MERCH_MIN_PRICES[config.MERCH_NAMES.index(name)]

    def set_price(self, price):
        """Change the selling price; it cannot be below the minimum of this type."""
        price = round(float(price), 2)
        minimum = self.minimum_price(self._name)
        if not (minimum <= price <= config.MAX_AMOUNT):
            raise ValidationError(f"The {self._name} price must be at least PHP {minimum:,.2f}.")
        self._unit_price = price


# -------------------------------------------------------------------- work
class Work:
    """A published story. Title, genre and format are validated in setters."""

    def __init__(self, author, title, genre, story_format, featured=False,
                 sold=0, work_id=None):
        self.work_id = work_id
        self.author = author
        self.title = title                   # goes through the setter below
        self.genre = genre
        self._format = story_format
        self.featured = bool(featured)
        self.sold = sold
        if story_format not in config.STORY_FORMATS:
            raise ValidationError("Choose a valid story format.")

    @property
    def author(self):
        return self._author

    @author.setter
    def author(self, value):
        value = (value or "").strip()
        if not value:
            raise ValidationError("Author name cannot be blank.")
        self._author = value

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        value = (value or "").strip()
        if not value:
            raise ValidationError("Title cannot be blank.")
        self._title = value

    @property
    def genre(self):
        return self._genre

    @genre.setter
    def genre(self, value):
        if value not in config.GENRES:
            raise ValidationError("Choose a valid genre.")
        self._genre = value

    @property
    def story_format(self):
        return self._format

    def publishing_fee(self):
        fee = config.PUBLISHING_FEES[config.STORY_FORMATS.index(self._format)]
        return fee + (config.FEATURED_FEE if self.featured else 0.0)


# ------------------------------------------------------------------- order
class Order:
    """One purchase. All the money rules of buying are calculated here."""

    def __init__(self, product, quantity):
        if not (1 <= quantity <= config.MAX_QUANTITY):
            raise ValidationError(f"Quantity must be from 1 to {config.MAX_QUANTITY}.")
        self.product = product
        self.quantity = quantity

    @property
    def subtotal(self):
        return round(self.product.unit_price * self.quantity, 2)

    @property
    def discount_rate(self):
        if self.quantity >= 10:
            return 0.15
        if self.quantity >= 5:
            return 0.10
        return 0.0

    @property
    def discount(self):
        return round(self.subtotal * self.discount_rate, 2)

    @property
    def net_amount(self):
        return round(self.subtotal - self.discount, 2)

    @property
    def shipping(self):
        return self.product.shipping(self.net_amount)   # polymorphic call

    @property
    def total(self):
        return round(self.net_amount + self.shipping, 2)

    @property
    def commission(self):                    # taken from the net amount, not from shipping
        return round(self.net_amount * config.COMMISSION_RATE, 2)

    @property
    def author_share(self):
        return round(self.net_amount - self.commission, 2)


# ----------------------------------------------------------------- receipt
class Receipt:
    def __init__(self, receipt_type, description, total, cash_paid,
                 discount=None, discount_rate=0.0, receipt_id=None):
        self.receipt_id = receipt_id
        self.receipt_type = receipt_type
        self.description = description
        self.total = total
        self.cash_paid = cash_paid
        self.change = round(cash_paid - total, 2)
        self.discount = discount
        self.discount_rate = discount_rate

    def format(self):
        lines = [f"Receipt No. : {self.receipt_id}",
                 f"Type        : {self.receipt_type}",
                 f"Details     : {self.description}"]
        if self.discount is not None:
            lines.append("Discount    : " + (f"{self.discount_rate:.0%} -PHP {self.discount:,.2f}"
                                             if self.discount > 0 else "None"))
        lines += [f"Total       : PHP {self.total:,.2f}",
                  f"Cash paid   : PHP {self.cash_paid:,.2f}",
                  f"Change      : PHP {self.change:,.2f}"]
        return "\n".join(lines)
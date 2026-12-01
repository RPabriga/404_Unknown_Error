"""config.py - fixed settings of CreepyPasta Hub (same rules as the console version).

Tuples are kept for the fixed choices because they must not change while the
program runs. Names and prices match by position (GENRES[0] is the first genre).
"""

DB_FILE = "creepypasta.db"

FEATURED_FEE = 100.00          # extra publishing fee for a FEATURED work
MERCH_SETUP_FEE = 300.00       # one-time fee for every merch item
DIGITAL_PRICE = 50.00          # price of one digital copy
PRINT_PRICE = 250.00           # price of one printed copy
SHIPPING_FEE = 80.00           # shipping for physical items below the free-shipping amount
FREE_SHIPPING_MIN = 1500.00    # shipping is free when the discounted amount reaches this
COMMISSION_RATE = 0.10         # platform keeps 10% of the discounted amount
MAX_QUANTITY = 50              # most items in one order
MAX_AMOUNT = 1_000_000         # biggest money amount accepted

GENRES = ("Creepypasta", "Horror", "Paranormal", "Psychological")
STORY_FORMATS = ("Short story", "Multi-chapter story")
PUBLISHING_FEES = (150.00, 300.00)               # same order as STORY_FORMATS
MERCH_NAMES = ("T-Shirt", "Mug", "Poster")
MERCH_MIN_PRICES = (350.00, 250.00, 150.00)      # same order as MERCH_NAMES

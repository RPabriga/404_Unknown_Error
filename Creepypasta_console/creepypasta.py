# creepypasta.py has all the data and functions of CreepyPasta Hub.
# Lists and dictionaries store the records, then they are saved in a
# JSON file so the data is still there when the program is run again.
#
# How the program works:
#   main.py shows the menu -> the choice calls a function here ->
#   the function checks the input -> changes the lists -> prints a receipt
#   if there was payment -> then calls save_data()

import json

# ---------- SETTINGS (these never change while the program runs) ----------
FEATURED_FEE = 100.00          # extra fee if the author wants the work FEATURED
MERCH_SETUP_FEE = 300.00       # one-time fee for every merch item
DIGITAL_PRICE = 50.00          # price of a digital copy for readers
PRINT_PRICE = 250.00           # price of a printed copy for readers
SHIPPING_FEE = 80.00           # shipping fee for physical items
FREE_SHIPPING_MIN = 1500.00    # shipping is free if the total after discount reaches this
COMMISSION_RATE = 0.10         # the platform keeps 10% of the sales
MAX_QUANTITY = 50              # most items a reader can buy in one order
MAX_AMOUNT = 1000000           # biggest money amount the program accepts
MAX_ID = 9999                  # biggest work ID the program will ask for
DATA_FILE = "creepypasta_data.json"

# These tuples are the fixed choices. The names and prices match by
# position, so the first genre in the menu is GENRES[0] and so on.
GENRES = ("Creepypasta", "Horror", "Paranormal", "Psychological")
STORY_FORMATS = ("Short story", "Multi-chapter story")
PUBLISHING_FEES = (150.00, 300.00)           # same order as STORY_FORMATS
MERCH_NAMES = ("T-Shirt", "Mug", "Poster")
MERCH_MIN_PRICES = (350.00, 250.00, 150.00)  # same order as MERCH_NAMES

# ---------- DATA (stored in memory, then saved to the file) ----------
works = []            # every work is one dictionary
merch_items = []      # every merch item is a dictionary, work_id tells which work it belongs to
receipts = []         # description of each receipt printed (the position is the receipt number)
author_earnings = {}  # author name -> money the author earned after commission
revenue = {"publishing": 0.0, "merch_setup": 0.0,
           "commission": 0.0, "shipping": 0.0}   # money the platform collected


# ---------- INPUT HELPERS ----------
# These functions keep asking until the user types a valid input. That way
# the other functions don't need to check for wrong input again.

# asks again and again if the user leaves it blank
def get_text(prompt):
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("  ! Please type something. This cannot be left blank.")


# asks for a whole number that is between low and high
def get_number(prompt, low, high):
    while True:
        try:
            number = int(input(f"{prompt} ({low}-{high}): "))   # change the text to an integer
        except ValueError:                  # user typed letters or just pressed enter
            print("  ! Please type a whole number, for example: 2")
            continue
        if low <= number <= high:
            return number
        print(f"  ! Please choose a number from {low} to {high}.")


# asks for a money amount that is not lower than the minimum
def get_amount(prompt, minimum):
    while True:
        try:
            amount = float(input(prompt))   # change the text to a decimal number
        except ValueError:
            print("  ! Please type numbers only, for example: 350 or 350.50")
            continue
        if minimum <= amount <= MAX_AMOUNT:
            return round(amount, 2)         # keep only 2 decimal places for centavos
        print(f"  ! The amount must be at least PHP {minimum:,.2f}.")


# asks a yes or no question, gives True for yes and False for no
def get_yes_no(prompt):
    while True:
        answer = input(f"{prompt} (y/n): ").strip().lower()
        if answer == "y" or answer == "yes":
            return True
        if answer == "n" or answer == "no":
            return False
        print("  ! Please type y for yes or n for no.")


# ---------- LOOKUP HELPERS ----------
# Works are searched by their ID value and not by their place in the list.
# If a work is deleted, the IDs will skip a number (1, 2, 4...) so
# works[id - 1] would give the wrong work.

# gives back the work with this ID, or None if there is no such work
def find_work(work_id):
    for work in works:
        if work["id"] == work_id:
            return work
    return None


# gives the next ID by adding 1 to the biggest ID. This way an ID is never
# used again even if an older work was deleted.
def next_work_id():
    biggest = 0
    for work in works:
        if work["id"] > biggest:
            biggest = work["id"]
    return biggest + 1


# asks for the author name and Work ID, then gives back that work (or None).
# Add merch, update and delete all use this. It checks if the work exists
# and if it is really owned by that author.
def pick_own_work():
    if len(works) == 0:
        print("  No works have been published yet.")
        return None
    author = get_text("Author name: ")

    found = False                           # show only the works of this author
    for work in works:
        if work["author"].lower() == author.lower():   # lower() so capital letters don't matter
            if not found:
                print("  Your works:")      # print this heading only one time
            print(f"    #{work['id']} - {work['title']}")
            found = True
    if not found:
        print("  No works found under that author name.")
        return None

    work = find_work(get_number("Enter the Work ID shown after the # sign", 1, MAX_ID))
    # the ID can exist but be owned by another author, so check the owner too
    if work is None or work["author"].lower() != author.lower():
        print("  ! You can only choose your own works.")
        return None
    return work


# shows the merch of one work and gives back the one the user chose (or None)
def pick_merch(work):
    own_merch = [item for item in merch_items if item["work_id"] == work["id"]]
    if len(own_merch) == 0:
        print("  This work has no merch yet.")
        return None
    print("\n  Merch for this work:")
    for i in range(len(own_merch)):
        print(f"    {i + 1}. {own_merch[i]['name']} - PHP {own_merch[i]['price']:,.2f}")
    # menu starts at 1 but the list starts at 0 so subtract 1
    return own_merch[get_number("Choose a merch item", 1, len(own_merch)) - 1]


# ---------- COMPUTATION ----------

# discount for bulk buying: 10 or more = 15% off, 5 to 9 = 10% off, less than 5 = none
def get_discount_rate(quantity):
    if quantity >= 10:
        return 0.15
    elif quantity >= 5:
        return 0.10
    return 0.0


# ---------- PAYMENT, RECEIPT, FILE ----------

# asks for cash until the amount is fully paid, then gives back the change.
# If the user cancels it gives back None, and the function that called this
# must stop and save nothing so there is no half-done record.
def collect_payment(amount_due):
    print(f"\n  Total to pay: PHP {amount_due:,.2f}")
    print("  You can pay in one or more amounts, for example: 500")
    paid = 0.0
    # round() is used so a number like 99.99999 is not counted as not yet paid
    while round(paid, 2) < amount_due:
        text = input(f"  Still to pay PHP {amount_due - paid:,.2f} - "
                     f"enter your cash amount (or type c to cancel): ").strip().lower()
        if text == "c":
            print("  Payment cancelled. No transaction was made.")
            return None
        try:
            cash = float(text)
        except ValueError:
            print("  ! Please type numbers only, for example: 500")
            continue
        if 0 < cash <= MAX_AMOUNT:
            paid = paid + cash              # add each payment to the total paid
        else:
            print("  ! The payment must be more than zero.")
    change = round(paid - amount_due, 2)
    print(f"  Payment received. Your change: PHP {change:,.2f}")
    return change


# prints the receipt and saves its description in the receipts list.
# discount is only given for purchases, if it is None no discount line is shown
def print_receipt(receipt_type, description, total, change,
                  discount=None, discount_rate=0.0):
    receipts.append(description)
    print("\n  ------------- RECEIPT -------------")
    print(f"  Receipt No. : {len(receipts)}")   # how many receipts there are so far
    print(f"  Type        : {receipt_type}")
    print(f"  Details     : {description}")
    if discount is not None:
        if discount > 0:
            print(f"  Discount    : {discount_rate:.0%} -PHP {discount:,.2f}")
        else:
            print("  Discount    : None")
    print(f"  Total       : PHP {total:,.2f}")
    print(f"  Cash paid   : PHP {total + change:,.2f}")   # total plus change is the cash given
    print(f"  Change      : PHP {change:,.2f}")
    print("  -----------------------------------")


# saves all the records in the JSON file. It is called after every change.
def save_data():
    data = {"works": works, "merch_items": merch_items, "receipts": receipts,
            "author_earnings": author_earnings, "revenue": revenue}
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
    except OSError:                         # for example the disk is full or not allowed to write
        print("  ! Could not save the data file.")


# loads the records from the JSON file when the program starts. If the file
# is missing or broken, the program starts empty so it does not crash.
def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        saved = [data["works"], data["merch_items"], data["receipts"],
                 data["author_earnings"], data["revenue"]]
    except FileNotFoundError:               # first time running, no file yet
        print("No saved data found. Starting with an empty system.")
        return
    except (json.JSONDecodeError, KeyError):    # the file is broken or has a missing part
        print("! The data file is damaged. Starting with an empty system.")
        return
    # put the saved data inside the lists and dictionaries that were already made
    works.extend(saved[0])
    merch_items.extend(saved[1])
    receipts.extend(saved[2])
    author_earnings.update(saved[3])
    revenue.update(saved[4])
    print(f"Loaded {len(works)} work(s) from {DATA_FILE}.")


# ---------- MENU FEATURES: CREATE ----------

# the author pays a publishing fee to post a work (Create)
def publish_work():
    print("\n--- PUBLISH A WORK ---")
    author = get_text("Author name: ")
    title = get_text("Title of your work: ")

    print("\nGenres:")
    for i in range(len(GENRES)):
        print(f"  {i + 1}. {GENRES[i]}")
    genre = GENRES[get_number("Choose a genre", 1, len(GENRES)) - 1]

    print("\nStory formats (publishing fee):")
    for i in range(len(STORY_FORMATS)):
        print(f"  {i + 1}. {STORY_FORMATS[i]} - PHP {PUBLISHING_FEES[i]:,.2f}")
    format_number = get_number("Choose a story format", 1, len(STORY_FORMATS)) - 1
    fee = PUBLISHING_FEES[format_number]    # the fee depends on the format chosen

    featured = get_yes_no(f"\nMark your work as FEATURED for an extra "
                          f"PHP {FEATURED_FEE:,.2f}?")
    if featured:
        fee = fee + FEATURED_FEE            # add the featured fee to the total

    change = collect_payment(fee)
    if change is None:
        return                              # cancelled so nothing is saved

    # the work is only made after the payment is done
    work = {"id": next_work_id(), "author": author, "title": title,
            "genre": genre, "format": STORY_FORMATS[format_number],
            "featured": featured, "sold": 0}
    works.append(work)
    revenue["publishing"] = revenue["publishing"] + fee
    print(f"  Published! '{title}' is now Work #{work['id']}.")
    print_receipt("Publishing Fee", f"'{title}' (Work #{work['id']})", fee, change)
    save_data()


# the author pays a one-time set-up fee to sell merch for their own work (Create)
def add_merch():
    print("\n--- ADD MERCH TO YOUR WORK ---")
    work = pick_own_work()
    if work is None:
        return

    print("\nMerch you can sell (lowest price you may set):")
    for i in range(len(MERCH_NAMES)):
        print(f"  {i + 1}. {MERCH_NAMES[i]} - PHP {MERCH_MIN_PRICES[i]:,.2f}")
    merch_number = get_number("Choose a merch item", 1, len(MERCH_NAMES)) - 1
    merch_name = MERCH_NAMES[merch_number]
    min_price = MERCH_MIN_PRICES[merch_number]     # every merch has its own lowest price
    price = get_amount(f"Set your selling price in PHP (at least {min_price:,.2f}): ",
                       min_price)

    print("\n  A one-time merch set-up fee is required.")
    change = collect_payment(MERCH_SETUP_FEE)
    if change is None:
        return                              # cancelled so nothing is saved

    # work_id connects the merch to its work
    merch_items.append({"work_id": work["id"], "name": merch_name, "price": price})
    revenue["merch_setup"] = revenue["merch_setup"] + MERCH_SETUP_FEE
    print(f"  Done! {merch_name} is now on sale for Work #{work['id']}.")
    print_receipt("Merch Set-up Fee", f"{merch_name} for Work #{work['id']}",
                  MERCH_SETUP_FEE, change)
    save_data()


# ---------- MENU FEATURES: READ ----------

# shows all the published works and their merch (Read)
def browse_catalog():
    print("\n--- CATALOG ---")
    if len(works) == 0:
        print("  No works published yet.")
        return
    for work in works:
        star = ""
        if work["featured"]:
            star = "  [FEATURED]"
        print(f"\n  #{work['id']} {work['title']} by {work['author']}{star}")
        print(f"     {work['genre']} | {work['format']}")
        for item in merch_items:
            if item["work_id"] == work["id"]:   # show only the merch of this work
                print(f"      Merch: {item['name']} - PHP {item['price']:,.2f}")


# shows the earnings and sales of one author, searched by name (Read)
def author_earnings_report():
    print("\n--- AUTHOR EARNINGS REPORT ---")
    # casefold() so capital letters don't matter ("Jay" and "jay" are the same)
    search_name = get_text("Enter the author's name: ").casefold()
    matching_earnings = [
        (name, amount) for name, amount in author_earnings.items()
        if name.casefold() == search_name
    ]
    author_works = [
        work for work in works
        if work["author"].casefold() == search_name
    ]

    # an author can still have earnings even if all their works were deleted,
    # so the author is found if either list has a match
    if not matching_earnings and not author_works:
        print("  No author found with that name.")
        return

    display_name = author_works[0]["author"] if author_works else matching_earnings[0][0]
    total_earned = sum(amount for _, amount in matching_earnings)
    total_sold = sum(work["sold"] for work in author_works)

    print("\n" + "=" * 34)
    print("AUTHOR EARNINGS REPORT".center(34))
    print("=" * 34)
    print(f"  Author: {display_name}")
    print("  Earnings (after platform commission): "
          f"PHP {total_earned:,.2f}")
    print(f"  Published works: {len(author_works)}")
    print(f"  Copies/items sold: {total_sold}")
    for work in author_works:
        print(f"    #{work['id']} {work['title']} - {work['sold']} sold")
    print("=" * 34)


# ---------- MENU FEATURES: UPDATE AND DELETE ----------

# the author changes the title, genre or merch price of their own work (Update).
# Editing is free because the fees were already paid when the work or merch
# was made. The fees, sales and earnings do not change here.
def update_work():
    print("\n--- UPDATE YOUR WORK ---")
    work = pick_own_work()
    if work is None:
        return

    print("\nWhat would you like to change?")
    print("  1. Title")
    print("  2. Genre")
    print("  3. Merch price")
    choice = get_number("Choose an option", 1, 3)

    if choice == 1:
        old_title = work["title"]           # save the old title so it can be shown in the message
        work["title"] = get_text("New title: ")
        print(f"  Title changed from '{old_title}' to '{work['title']}'.")
    elif choice == 2:
        for i in range(len(GENRES)):
            print(f"  {i + 1}. {GENRES[i]}")
        work["genre"] = GENRES[get_number("Choose a new genre", 1, len(GENRES)) - 1]
        print(f"  Genre changed to {work['genre']}.")
    else:
        item = pick_merch(work)
        if item is None:
            return
        # the lowest price depends on the merch type, same rule as when it was added
        min_price = MERCH_MIN_PRICES[MERCH_NAMES.index(item["name"])]
        item["price"] = get_amount(f"New price in PHP (at least {min_price:,.2f}): ",
                                   min_price)
        print(f"  {item['name']} price is now PHP {item['price']:,.2f}.")
    save_data()


# the author deletes one of their own works, or only one merch item (Delete).
# If a work is deleted, its merch is deleted too so no merch is left without
# a work. The fees are NOT refunded, and the old receipts and author
# earnings are kept as records.
def delete_work():
    print("\n--- DELETE FROM YOUR WORK ---")
    work = pick_own_work()
    if work is None:
        return

    print("\nWhat would you like to delete?")
    print("  1. The whole work (and all its merch)")
    print("  2. One merch item")
    choice = get_number("Choose an option", 1, 2)

    if choice == 1:
        # ask first because deleting cannot be undone
        if not get_yes_no(f"Delete '{work['title']}' for good? Fees are not refunded."):
            print("  Cancelled. Nothing was deleted.")
            return
        works.remove(work)
        # make the merch list again without the merch of this work
        merch_items[:] = [item for item in merch_items if item["work_id"] != work["id"]]
        print(f"  '{work['title']}' and its merch were deleted.")
    else:
        item = pick_merch(work)
        if item is None:
            return
        if not get_yes_no(f"Delete the {item['name']}? The set-up fee is not refunded."):
            print("  Cancelled. Nothing was deleted.")
            return
        merch_items.remove(item)
        print(f"  {item['name']} was deleted.")
    save_data()


# ---------- MENU FEATURES: BUY ----------

# the reader buys a digital copy, a printed copy, or merch
def buy_item():
    print("\n--- BUY ---")
    if len(works) == 0:
        print("  No works available to buy yet.")
        return
    browse_catalog()
    work = find_work(get_number("\nEnter the Work ID you want to buy from", 1, MAX_ID))
    if work is None:
        print("  ! That Work ID does not exist.")
        return
    work_id = work["id"]

    # make the list of things the reader can buy. Digital and printed copy
    # are always there, then the merch of this work is added after them.
    # Choice 1 is digital, all the other choices are physical items.
    names = ["Digital copy", "Printed copy"]
    prices = [DIGITAL_PRICE, PRINT_PRICE]
    for item in merch_items:
        if item["work_id"] == work_id:
            names.append(item["name"])
            prices.append(item["price"])

    print(f"\n  Available for '{work['title']}':")
    for i in range(len(names)):
        print(f"    {i + 1}. {names[i]} - PHP {prices[i]:,.2f}")
    choice = get_number("What would you like to buy", 1, len(names))
    item_name = names[choice - 1]
    is_physical = choice > 1                # only physical items have shipping
    quantity = get_number("How many do you want", 1, MAX_QUANTITY)

    # compute the order step by step: subtotal -> discount -> shipping -> total
    subtotal = prices[choice - 1] * quantity
    discount_rate = get_discount_rate(quantity)
    discount = round(subtotal * discount_rate, 2)
    net_amount = subtotal - discount        # the price after the bulk discount
    shipping = 0.0
    # free shipping depends on the amount after discount, not the first subtotal
    if is_physical and net_amount < FREE_SHIPPING_MIN:
        shipping = SHIPPING_FEE
    total = round(net_amount + shipping, 2)

    print("\n  ORDER SUMMARY")
    print(f"    {quantity} x {item_name} .... PHP {subtotal:,.2f}")
    if discount > 0:
        print(f"    Bulk discount ({int(discount_rate * 100)}%) ... -PHP {discount:,.2f}")
    if is_physical and shipping > 0:
        print(f"    Shipping ............ PHP {shipping:,.2f}")
    elif is_physical:
        print("    Shipping ............ FREE")
    print(f"    TOTAL ............... PHP {total:,.2f}")

    change = collect_payment(total)
    if change is None:
        return                              # cancelled so nothing is saved

    # the money is only recorded after the payment is done. The commission is
    # taken from the price after discount (not from shipping). The author gets
    # the rest, and the platform keeps all of the shipping fee.
    commission = round(net_amount * COMMISSION_RATE, 2)
    revenue["commission"] = revenue["commission"] + commission
    revenue["shipping"] = revenue["shipping"] + shipping
    author = work["author"]
    author_earnings[author] = author_earnings.get(author, 0.0) + net_amount - commission
    work["sold"] = work["sold"] + quantity

    print(f"  Thank you! You ordered {quantity} x {item_name}.")
    print_receipt("Purchase", f"{quantity} x {item_name} - '{work['title']}'",
                  total, change, discount, discount_rate)
    save_data()

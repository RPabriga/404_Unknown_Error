# **CS 26 – Software Development Fundamentals**

## **Exam 2: Python Program Technical Documentation (Weeks 4–5)**

**Assessment type:** Documentation

**Course coverage:** Weeks 4–5 Python concepts

**Program type:** Console-based Horror Publishing and Merchandise Transaction System

## **1\. Program Overview**

404: Unknown is a Python console program that stimulates a small online marketplace for horror writing (creepypasta, horror, paranormal and psychological stories). It has two kinds of users: authors, who want to publish their works, add merchandise to their work, and can update or delete their own works and merchandise, and readers, who buy digital or printed copies of the author’s work and also the merchandise if available.

Additionally, the program keeps all data in a JSON file so they remain after the program is closed. It computes publishing fees, discounts, shipping, and change. It also demonstrates Python lists, dictionaries, tuples, functions, modules, file handling and exception handling. Finally, to note that all prices are in Philippine pesos(PHP).

The program supports the four basic CRUD operations:

| CRUD operation | Menu option                                       |
| :------------- | :------------------------------------------------ |
| Create         | 1\. Publish a work, 2\. Add merch to my work      |
| Read           | 3\. Browse catalog                                |
| Update         | 4\. Update my work (title, genre, or merch price) |
| Delete         | 5\. Delete my work or merch                       |

Option 4 (Buy a copy or merch) is the reader's purchase transaction, and option 0 exits the program. 

## **2\. Problem Description**

Independent horror authors often post stories for free and have no simple way to earn from them or sell related items such as shirts and posters. A platform owner also needs to know how much money comes from publishing fees, merch-set up fees, commissions and shipping. By calculating these usage, manual computation alone takes longer and is prone to error, especially with discounts and free shipping rules, and even paper records might get lost.

**Input:** Menu choice, author name, title, genre, story format, featured option, merch type and price, work ID, quantity, cash amounts, update choice and new values, delete choice and yes/no confirmation

**Processing:** Validate input, compute fees, discount, shipping, total, change, commission, and author earnings; it also updates or delete records; look up on author’s earnings and sales; add platform income (fees, commission, shipping) to the revenue dictionary; save everything to a file

**Output:** Catalog listing, order summary, receipt, author earnings report, confirmation messages, and the data file creepypasta\_data.json.

## **3\. Objectives**

1. Let an author publish a work by choosing a genre and story format and calculate the publishing fee with an optional “featured” add-on.  
2. Let an author merchandise only to their own works, enforcing a minimum selling price for each merch type.  
3. Let a reader buy a digital copy, printed copy, or merch item, applying a bulk discount (5–9 items: 10%, 10 or more: 15%) and a shipping fee that is free from PHP 1,500, then split each sale into platform commission and author earnings.  
4. Let authors update title, genre or merch price of their own work, delete a whole work or a single merch after a confirmation, and let a user view an author’s earnings report.  
5. Save records to 404Unknown.json after each transaction, update and delete, and  load them at the start-up, handling a missing or damaged file without crashing.

## **4\. Program Requirements and Features**

**Implemented:** The program supports publishing a work, adding merch to my work, browsing the catalog, buying a copy or merch, viewing an author earnings report, updating my work, deleting my work or merch, payment, and saving and loading data.

**Assumptions and limitations:**

1. Payment is simulated, like the user types cash amounts and the program computes the change.  
2. There is no login. An author is identified only by the name typed (case-insensitive), so anyone who types an author’s name can update or delete that author’s works or view that author’s earnings.  
3. Update can change only the title, genre and merch price. The author name, story format and featured status cannot be changed.  
4. Delete cannot be undone, and fees already paid are not refunded.  
5. Printed copies and merch have no stock count, so they never sell out.  
6. load\_data() checks only the file is valid JSON with the five expected sections, not the fields inside each work.  
7. Typing ‘c’ to cancel works only at the payment step.  
8. In the earnings report, the earnings total keeps money from deleted works, but the “copies/item sold” figures count only works that still exists.  
9. Platform revenue (the revenue dictionary) is saved in the data file, but no menu option displays it.  
10.  The author earnings report and the final 0-7 menu were added after the tests in section 10 were run, so they are not covered by that table.

**Planned enhancement(Not implemented)**

1. Stock tracking for printed copies and merch.  
2. Checking each loaded record for the required fields..  
3. Password protection for the revenue report.  
4. Author login so only the real author can change a work or view its earnings.	

## **5\. Program Structure**

404Unknown\_hub/ 

├── main.py		          \# starting point: the menu loop 
├── creepypasta.py        \# data, input checks, calculations, features, file saving/loading 
└── creepypasta\_data.json    \# created when records are saved

Note: The file name was supposed to be 404:unknown which corresponds to our title, since Python doesn't allow int numbers as for the starting name, we decided to use alternative names.

* main.py \-  shows the banner and the menu, reads the user's choice, and calls the matching function.  
* creepypasta.py \- holds the settings(fees and prices), the records, the input-validation functions, the look up helpers, the calculations, payment,  receipt, and the CRUD features.  
* creepypasta\_data.json \- stores records between program runs.

**Example import**

```py
# line 5, top of the file
import creepypasta

def main():
    ...
    creepypasta.load_data()                 # line 13, runs once before the loop

    while True:
        ...                                 # lines 18-29, the menu printing
        choice = creepypasta.get_number("Choose an option", 0, 7)   # line 30

        if choice == 1:                     # line 32
            creepypasta.publish_work()      # line 33, Create

```

Import creepypasta makes the functions in creepypasta.py available to main.py through the creepypasta. prefix. load\_data() runs once before the menu so records from earlier runs are loaded. Inside the while True: loop the menu is printed, get\_number() keeps asking until the user types a whole number from 0 to 7, and the if/elif chain calls one function for each choice. Options 2 to 7 follow the same pattern, and choice 0 reaches else: break, which ends the loop. 

**Program flow:** main.py shows the menu → a menu choice calls one function in creepypasta.py → the function validates input, changes the records, prints a receipt if money moved, then calls save\_data() when records changed. Browsing and the earnings report only read records, so they do not save. 

## **6\. Data Structures Used**

### **List**

Lists store the works, merch items and receipts because items are added one at a time and works and merch can be removed when an author deletes them. 

```py

works = []
merch_items = []
receipts = []
```

### **Dictionary**

Each work is a dictionary whose keys identify the fields. This is how `publish_work()` builds one: 

```py
work = {"id": next_work_id(), "author": author, "title":            title,"genre": genre, "format": STORY_FORMATS[format_number], "featured": featured, "sold": 0}

```

A dictionary makes work\["title"\] clearer than an unexplained list position. A merch item is also a dictionary and points to its work through work\_id. Two more dictionaries hold money, and author\_earnings uses the author's name as the key so earnings can be looked up and added directly: 

### 

### 

### 

### **Tuple**

Tuples fit, it's because the genres, formats, and prices should not change while the program runs, and tuples cannot be modified. Names and prices match by position, so STORY\_FORMATS\[1\] and PUBLISHING\_FEES\[1\] belong together.

```py
GENRES = ("Creepypasta", "Horror", "Paranormal", "Psychological")
STORY_FORMATS = ("Short story", "Multi-chapter story")
PUBLISHING_FEES = (150.00, 300.00)

```

A tuple is appropriate because the genres, formats and fees should not change while the program runs. The merch names and minimum prices (MERCH\_NAMES, MERCH\_MIN\_PRICES) are stored the same way. 

## **7\. Functions and Responsibilities**

| Function                 | Parameters                                                                   | Returns       | Responsibility                                                                                                              |
| :----------------------- | :--------------------------------------------------------------------------- | :------------ | :-------------------------------------------------------------------------------------------------------------------------- |
| get\_text                | prompt                                                                       | str           | Repeat until non-empty text is entered.                                                                                     |
| get\_number              | prompt, low, high                                                            | int           | Repeats until a whole number within the given range is entered.                                                             |
| get\_amount              | prompt, minimum                                                              | float         | Repeats until an amount from minimum to MAX\_AMOUNT is entered; rounds it to 2 decimal places.                              |
| get\_yes\_no             | prompt                                                                       | bool          | Returns True for y/yes and False for n/no.                                                                                  |
| find\_work               | work\_id                                                                     | dict or None  | Looks up a work by its ID, not by its list position.                                                                        |
| next\_work\_id           | None                                                                         | int           | Returns one more than the biggest existing work ID.                                                                         |
| pick\_own\_work          | None                                                                         | dict or None  | Asks for the author's name and Work ID; returns the work only if it exists and belongs to that author.                      |
| pick\_merch              | work                                                                         | dict or None  | Lists the merchandise of a work and returns the selected item.                                                              |
| get\_discount\_rate      | quantity                                                                     | float         | Returns 0.15 for 10 or more, 0.10 for 5–9, and 0.0 otherwise.                                                               |
| collect\_payment         | amount\_due                                                                  | float or None | Collects cash until the amount is paid; returns the change or None if cancelled.                                            |
| print\_receipt           | receipt\_type, description, total, change, discount=None, discount\_rate=0.0 | None          | Prints a receipt and stores its description in receipts.                                                                    |
| save\_data               | None                                                                         | None          | Writes all records to the JSON file.                                                                                        |
| load\_data               | None                                                                         | None          | Reads saved records from the JSON file at start-up.                                                                         |
| publish\_work            | None                                                                         | None          | Menu option 1 (Create): allows an author to publish a work after payment.                                                   |
| add\_merch               | None                                                                         | None          | Menu option 2 (Create): allows an author to add merchandise to their work.                                                  |
| browse\_catalog          | None                                                                         | None          | Menu option 3 (Read): displays published works and their merchandise.                                                       |
| buy\_item                | None                                                                         | None          | Menu option 4: allows readers to purchase copies or merchandise.                                                            |
| author\_earnings\_report | None                                                                         | None          | Menu option 5 (Read): displays an author's earnings, published works, and copies/items sold.                                |
| update\_work             | None                                                                         | None          | Menu option 6 (Update): allows an author to change a title, genre, or merchandise price.                                    |
| delete\_work             | None                                                                         | None          | Menu option 7 (Delete): allows an author to delete a work and its merchandise, or one merchandise item, after confirmation. |
| main (in main.py)        | None                                                                         | None          | Loads saved data, displays the menu, handles user choices, and repeats until the user exits.                                |

## **Example 1: Bulk discount and shipping in buy\_item()**

```py

subtotal = prices[choice - 1] * quantity
discount_rate = get_discount_rate(quantity)
discount = round(subtotal * discount_rate, 2)
net_amount = subtotal - discount
shipping = 0.0
if is_physical and net_amount < FREE_SHIPPING_MIN:
    shipping = SHIPPING_FEE
total = round(net_amount + shipping, 2)
```

The order is worked out step by step. The discount is taken from the subtotal first, and free shipping is decided on the amount after the discount. For example, 5 printed copies cost 1,250, minus 125 discount gives 1,125, which is below 1,500, so PHP 80 shipping is added.

**Example 2: Payment in one or more amounts**

```py

paid = 0.0
while round(paid, 2) < amount_due:
    text = input(f"  Still to pay PHP {amount_due - paid:,.2f} - "
                 f"enter your cash amount (or type c to cancel): ").strip().lower()
    if text == "c":
        print("  Payment cancelled. No transaction was made.")
        return None
    ...
change = round(paid - amount_due, 2)
return change
```

The loop keeps adding cash until the total is covered. Returning None on cancel lets the calling function stop before changing any record:

```py
change = collect_payment(fee)

if change is None:
    return                         # cancelled: nothing is   saved
```

Because the work is appended to works only after payment succeeds, a cancelled payment leaves no partial record.

**Example 3: finding a work by ID and checking ownership** 

```py
def find_work(work_id):
    """Return the work dictionary with this ID, or None if it does not exist."""
    for work in works:
        if work["id"] == work_id:
            return work
    return None

```

```py
work = find_work(get_number("Enter the Work ID shown after the # sign", 1, MAX_ID)) if work is None or work["author"].lower() != author.lower(): print(" ! You can only choose your own works.") return None return work 
```

find\_work() searches by the ID stored in each dictionary, not by list position. pick\_own\_work() then rejects a missing ID or a work that belongs to another author. It is shared by add\_merch(), update\_work() and delete\_work(), so all three apply the same "own works only" rule. 

**Example 4: author earnings report** 

```py
    search_name = get_text("Enter the author's name: ").casefold()
    matching_earnings = [
        (name, amount) for name, amount in author_earnings.items()
        if name.casefold() == search_name
    ]
    author_works = [
        work for work in works
        if work["author"].casefold() == search_name
    ]

    if not matching_earnings and not author_works:
        print("  No author found with that name.")
        return

```

The typed name is compared with casefold(), so "ana", "Ana" and "ANA" find the same author. The function looks in two places: author\_earnings for the money earned, and works for the published works and their sold counts. An author is found if either place has a match, so an author who deleted all their works still sees the earnings they made. The report only reads records, so it does not call save\_data(). This function was added after the tests in Section 10 were run, so no test in that table covers it. 

## **8\. File Handling Procedures**

The program uses json from Python's standard library to save dictionaries and lists in a readable text format.

| Item            | Detail                                                                                |
| :-------------- | :------------------------------------------------------------------------------------ |
| **File name**   | 404Unknown.json (constant DATA\_FILE)                                                 |
| **Format**      | JSON text, using Python's standard json module                                        |
| **Contents**    | works, merch\_items, receipts, author\_earnings, revenue                              |
| **Persistence** | Records are saved after each completed transaction and loaded when the program starts |

**Write mode:**

```py

def save_data():
    data = {"works": works, "merch_items": merch_items, "receipts": receipts,
            "author_earnings": author_earnings, "revenue": revenue}
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
    except OSError:
        print("  ! Could not save the data file.")
```

Mode "w" creates the file or replaces the old file with the current records. The 'with' statement closes the file automatically, even if an error occurs. OSError covers problems such as a read-only folder.

**Read mode:**

```py

def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        saved = [data["works"], data["merch_items"], data["receipts"],
                 data["author_earnings"], data["revenue"]]
    except FileNotFoundError:
        print("No saved data found. Starting with an empty system.")
        return
    except (json.JSONDecodeError, KeyError):
        print("! The data file is damaged. Starting with an empty system.")
        return
    works.extend(saved[0])
    ...
```

Mode "r" reads the existing file.

* Absent file: FileNotFoundError is caught, a message is going to be shown, and the program starts empty (the first run).  
* Malformed file: json.JSONDecodeError (invalid JSON) or KeyError (a required section is missing) is caught, and the program starts empty. Limit: the loader checks only the five top-level sections, not the fields inside each work.  
* Additionally, data is copied into the existing lists with extend() and update() so the module-level variables stay the same objects.

## **9\. Error Handling**

**Input-validation errors (expected errors)** These come from what the user types. Each input helper repeats its question until the answer is valid, so a bad entry never crashes the program.

```py

def get_number(prompt, low, high):
    while True:
        try:
            number = int(input(f"{prompt} ({low}-{high}): "))
        except ValueError:                  # letters or nothing were typed
            print("  ! Please type a whole number, for example: 2")
            continue
        if low <= number <= high:
            return number
        print(f"  ! Please choose a number from {low} to {high}.")
```

To define, int("abc") raises ValueError, which is caught and reported. The range is then checked with a normal if. get\_amount() and collect\_payment() use the same pattern with float(). Their range checks also reject nan and inf because comparisons such as 0 \< nan are false.

* **File errors (expected):** FileNotFoundError, json.JSONDecodeError, KeyError (loading), and OSError (saving) are caught as described in Section H.  
* **Business-rule checks (plain if, not exceptions):** Example: no works published yet, no works under that author name, adding merch to another author's work, and cancelled payment.  
* **Unexpected programming errors:** There is no bare except:, so unexpected errors are not hidden. For instance, a record missing the "format" key raises a KeyError during browse\_catalog() and stops the program with a traceback (see T20). The menu loop in main.py also does not handle KeyboardInterrupt (Ctrl+C) or EOFError.

## **10\. Testing, Debugging, and Results**

The tests were run on both VSCode and Pycharm by importing **404Unknown.py** and calling its functions from a short Python script. Keyboard input was simulated by replacing input() with a function returning prepared answers, so the real **publish\_work(), buy\_item(), add\_merch(), and file functions** were executed. The data file was created in a separate test folder. The menu loop in main.py itself was not run by this script.

### 

| Test ID | Scenario                                                                            | Input                                                              | Expected result                                                          | Actual result                                                                                                    | Status                      |
| :------ | :---------------------------------------------------------------------------------- | :----------------------------------------------------------------- | :----------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------- | :-------------------------- |
| T01     | Boundary: discount rate at 4, 5, 9, 10 items                                        | `get_discount_rate` with 4, 5, 9, 10                               | 0.0, 0.10, 0.10, 0.15                                                    | \[0.0, 0.1, 0.1, 0.15\]                                                                                          | Pass                        |
| T02     | Invalid number: text, then below and above range                                    | `get_number("G", 1, 4)` with abc, 0, 9, 3                          | Three error messages, returns 3                                          | One "whole number" message, then two "choose a number from 1 to 4"; returned 3                                   | Pass                        |
| T03     | Normal: publish a Featured short story and overpay                                  | `publish_work` with Ana, Dark Door, genre 2, format 1, y, cash 500 | Fee 250, Work \#1 saved, change 250, file created                        | Fee 250.0; Work \#1 (Horror, featured); change 250.00; file created                                              | Pass                        |
| T04     | Reload saved data                                                                   | `load_data()` after clearing memory (following T03)                | 1 work and publishing revenue 250.0                                      | "Loaded 1 work(s) from creepypasta\_data.json."; 1 work; revenue 250.0                                           | Pass                        |
| T05     | Failure: data file missing                                                          | `load_data()` with no file                                         | "No saved data found" message, no crash                                  | Message shown, no crash                                                                                          | Pass                        |
| T06     | Failure: malformed JSON                                                             | File contains `{not json`                                          | "data file is damaged" message, no crash                                 | Message shown, no crash                                                                                          | Pass                        |
| T07     | Boundary: buy 5 printed copies (discount, shipping charged)                         | Work 1, item 2, quantity 5, cash 2000                              | Total 1,205.00; commission 112.50; shipping 80.00; author earns 1,012.50 | Total 1,205.00; commission 112.5; shipping 80.0; author 1012.5; sold 5                                           | Pass                        |
| T08     | IDs after a delete                                                                  | Works 1, 2, 3; delete \#2; publish a new work; buy from Work \#3   | New work gets \#4; buying Work \#3 shows "Third" and only \#3 is sold    | IDs are \[1, 3, 4\]; "Available for 'Third'"; only Work \#3 sold                                                 | Pass                        |
| T09     | Browse catalog after loading a file where two works store the format under `"type"` | `load_data()` then `browse_catalog()`                              | Lists all 3 works                                                        | `load_data()` printed "Loaded 3 work(s)"; `browse_catalog()` raised `KeyError('format')` after printing work \#1 | **Fail** (known limitation) |

### **Debugging example (illustrative)**

8 of the 9 tests passed. T09 failed and is explained in the debugging example below; the failure was observed and has not been fixed in the code. The earnings report (option 5\) and the 0–7 menu are not covered by this table. 

This debugging example covers the one failed test, T09.

**Potential defect:** When creepypasta\_data.json contains works saved by an earlier version of the code, the file loads without any message, but option 3 (Browse catalog) then crashes with KeyError: 'format'. Option 4 (Buy) crashes the same way because it shows the catalog first. This was reproduced with a test file in which Works \#1 and \#2 store the story format under the key "type" and Work \#3 uses "format". load\_data() printed "Loaded 3 work(s)", and browse\_catalog() raised the error after printing work \#1.

 **Why was it wrong:** browse\_catalog() reads work\['format'\], and load\_data() checks only the five top-level sections, so the old records are accepted and the missing key is found only when the catalog is printed.

 **Correction:** Two options. (1) Delete the old creepypasta\_data.json so the program starts with an empty system, the same path T05 tested. (2) In load\_data(), check that each work has all required keys, or read the value with work.get("format", "Unknown"). Neither correction has been applied to the code.

 **Verification:** The defect was reproduced on the current code (T09). The code fix (option 2\) has not been applied or re-tested, and option 1 relies on the result of T05.

## **11\. Conclusion**

To conclude, 404: Unknown (CreepyPasta Hub) shows how lists, dictionaries, tuples, functions, two modules, file handling and exception handling work together in a small console application. Authors can create works and merch, readers can browse and buy, and authors can update, delete and review the earnings of their listings. In the tests we ran, the fee, discount, shipping and commission rules gave correct results, invalid input was rejected, and the program recovered from a missing or damaged data file.

**Limitations:** no login, no stock limits, simulated payment, cancel only at the payment step, no menu view of the platform revenue, earnings-report sales counts that leave out deleted works, and a loader that does not check the fields inside each record.

**Possible improvements:** 

1. validate each loaded record in `load_data()` so old or damaged records cannot crash the catalog.  
2. add author login and stock tracking.  
   

### 

### **L. References**

* Python Software Foundation. Python 3 documentation. https\://docs.python.org/3/ (json module, open(), exceptions)


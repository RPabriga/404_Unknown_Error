# main.py is where the program starts (CreepyPasta Hub).
# Run this file to show the menu. Each option calls one function in
# creepypasta.py, which does the real work and saves the data.

import creepypasta


def main():
    border = "=" * 34
    print(border)
    print("404:Unknown".center(34))
    print(border)
    creepypasta.load_data()                 # get the saved records first before showing the menu

    # the menu keeps showing until the user picks 0. get_number() keeps asking
    # until the choice is valid, so the choices below are safe to use.
    while True:
        print("\n" + border)
        print("MAIN MENU".center(34))
        print(border)
        print("1. Publish a work (author)")
        print("2. Add merch to my work (author)")
        print("3. Browse catalog")
        print("4. Buy a copy or merch (reader)")
        print("5. View author earnings report")
        print("6. Update my work (author)")
        print("7. Delete my work or merch (author)")
        print("0. Exit")
        print(border)
        choice = creepypasta.get_number("Choose an option", 0, 7)

        # each choice calls one function, the labels show Create, Read, Update, Delete
        if choice == 1:
            creepypasta.publish_work()      # Create
        elif choice == 2:
            creepypasta.add_merch()         # Create
        elif choice == 3:
            creepypasta.browse_catalog()    # Read
        elif choice == 4:
            creepypasta.buy_item()          # reader buys, sales and earnings go up
        elif choice == 5:
            creepypasta.author_earnings_report()    # Read
        elif choice == 6:
            creepypasta.update_work()       # Update
        elif choice == 7:
            creepypasta.delete_work()       # Delete
        else:
            break                           # choice 0 stops the loop

    print("\nThanks for visiting CreepyPasta Hub. Stay spooky!")


main()

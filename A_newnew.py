# EventPro - Event Management using classes
from datetime import date  # tool for working with dates


class Event:  # blueprint for one event
    def __init__(self, event_id):  # runs when an event is created
        self.event_id = event_id  # store the ID
        self.ask_details()  # read the other details

    def ask_details(self):  # read or re-read the details
        self.name = ask_text("Event Name: ")  # event name, not blank
        self.date = ask_date()  # checked date
        self.venue = ask_text("Venue: ")  # place of the event, not blank
        self.category = ask_text("Category: ")  # type of event, not blank
        self.capacity = ask_capacity()  # checked capacity

    def show(self):  # print this event
        print(self.event_id, self.name, self.date, self.venue,  # values to print
              self.category, self.capacity, sep=" | ")  # separate with |


class EventPro:  # manages all the events
    def __init__(self):  # runs when the system starts
        self.events = {}  # Event ID -> Event object

    def add(self):  # add a new event
        event_id = ask_text("Event ID: ")  # read the ID, not blank
        if event_id in self.events:  # already used?
            print("Event ID already exists.")  # block the duplicate
        else:  # the ID is new
            self.events[event_id] = Event(event_id)  # create and store it
            print("Event added.")  # confirm

    def display(self):  # show every event
        for event in self.events.values():  # go through all events
            event.show()  # print each one

    def search(self):  # find an event by ID or name
        text = ask_text("Enter Event ID or name: ").lower()  # read in lowercase
        for event in self.events.values():  # check each event
            if text in (event.event_id.lower(), event.name.lower()):  # match?
                event.show()  # print it
                return  # stop searching
        print("Event not found.")  # nothing matched

    def find(self):  # ask for an ID and return its event
        event = self.events.get(ask_text("Event ID: "))  # None if missing
        if event is None:  # no such ID
            print("Event not found.")  # show an error
        return event  # send back the result

    def update(self):  # change an event
        event = self.find()  # locate it
        if event:  # only if found
            event.ask_details()  # read new details
            print("Event updated.")  # confirm

    def delete(self):  # remove an event
        event = self.find()  # locate it
        if event:  # only if found
            del self.events[event.event_id]  # remove it
            print("Event deleted.")  # confirm

    def upcoming(self):  # events from today onwards
        for event in self.events.values():  # check each event
            if event.date >= date.today():  # today or later?
                event.show()  # print it


def ask_text(label):  # ask until something is typed
    while True:  # repeat until we return
        text = input(label).strip()  # read and remove outer spaces
        if text:  # not empty?
            return text  # send it back
        print("This field cannot be blank.")  # ask again


def ask_date():  # ask until the date is valid
    while True:  # repeat until we return
        try:  # attempt the conversion
            return date.fromisoformat(input("Date (YYYY-MM-DD): "))  # text to date
        except ValueError:  # not a valid date
            print("Invalid date.")  # ask again


def ask_capacity():  # ask until the capacity is valid
    while True:  # repeat until we return
        text = input("Maximum Capacity: ")  # read input
        if text.isdecimal() and int(text) > 0:  # a number above 0?
            return int(text)  # send it back
        print("Enter a number above 0.")  # ask again


if __name__ == "__main__":  # run the menu only when this file is run directly
    system = EventPro()  # create the system
    actions = {"1": system.add, "2": system.display, "3": system.search,  # choice -> method
               "4": system.update, "5": system.delete, "6": system.upcoming}  # rest of the choices

    while True:  # keep showing the menu
        print("\n1.Add  2.Display  3.Search  4.Update  5.Delete  6.Upcoming  0.Exit")  # menu
        choice = input("Choice: ")  # read the choice
        if choice == "0":  # exit chosen
            break  # leave the loop
        if choice in actions:  # valid option?
            actions[choice]()  # run the matching method
        else:  # anything else
            print("Invalid choice.")  # show an error
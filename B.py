# Part B: Participant Registration

from A import EventPro

# Registration fee (in rupees) for each event category
CATEGORY_FEES = {
    "technical": 200,
    "cultural": 150,
    "sports": 100,
}
DEFAULT_FEE = 100  # used when the category is not listed above


class Participant(EventPro):
    """Handles participants and their event registrations.

    The events and their maximum capacity come from the parent class.
    """

    def __init__(self):
        super().__init__()  # sets up self.events from the parent class

        # nested dictionary - key: participant ID -> value: {"name": ..., "contact": ...}
        self.participants = {}

        # participant ID -> list of event IDs they registered for
        self.registrations = {}

    # 1. Register a participant with ID, name and contact number
    # This only saves the person's details. They are not in any event yet.
    def add_participant(self, participant_id, name, contact):
        # Each participant ID must be unique
        if participant_id in self.participants:
            print("Participant ID already exists.")
            return False

        # Contact number must be exactly 10 digits
        if not contact.isdigit() or len(contact) != 10:
            print("Contact number must have 10 digits.")
            return False

        self.participants[participant_id] = {"name": name, "contact": contact}
        self.registrations[participant_id] = []  # no events yet
        print(f"Participant {name} added.")
        return True

    # 2. Register a participant for an event
    # This books a seat in one event for a person who was already added above.
    def register_for_event(self, participant_id, event_id):
        # The participant must be added first
        if participant_id not in self.participants:
            print("Participant not found. First add the participant before registering for an event.")
            return False

        # The event must exist in the parent class
        if event_id not in self.events:
            print("Event not found.")
            return False

        # 4. Prevent duplicate registrations
        if event_id in self.registrations[participant_id]:
            print("Already registered for this event.")
            return False

        # Registration is only possible if a seat is available
        if not self.has_seats(event_id):
            print("Sorry, this event is full.")
            return False

        # All checks passed, so save the registration (this takes one seat)
        self.registrations[participant_id].append(event_id)
        print(f"Registration successful. Fee: Rs. {self.get_event_fee(event_id)}")
        return True

    # 3. Verify seat availability, using the capacity from the parent class
    def get_available_seats(self, event_id):
        """Return the seats left: maximum capacity minus seats taken."""
        seats_taken = 0
        for event_ids in self.registrations.values():
            if event_id in event_ids:
                seats_taken += 1
        return self.events[event_id].capacity - seats_taken

    def has_seats(self, event_id):
        return self.get_available_seats(event_id) > 0

    # 5. Calculate registration fees
    def get_event_fee(self, event_id):
        """Return the fee for one event, based on its category."""
        category = self.events[event_id].category.lower()
        return CATEGORY_FEES.get(category, DEFAULT_FEE)

    def calculate_total_fee(self, participant_id):
        """Return the total fee for all events a participant registered for."""
        total = 0
        for event_id in self.registrations.get(participant_id, []):
            if event_id in self.events:  # skip events that were deleted
                total += self.get_event_fee(event_id)
        return total

    # 6. Cancel a registration and free the seat
    def cancel_registration(self, participant_id, event_id):
        # Can only cancel a registration that exists
        if event_id not in self.registrations.get(participant_id, []):
            print("Registration not found.")
            return False

        # Removing the registration also frees the seat
        self.registrations[participant_id].remove(event_id)
        print("Registration cancelled.")
        return True

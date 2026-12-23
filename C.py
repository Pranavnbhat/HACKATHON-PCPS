# Part C: Event Analytics

from B import Participant

# An event has low registration if less than this % of its seats are filled
LOW_PERCENT = 25


class Analytics(Participant):
    """Shows statistics about the events and their registrations.

    The events come from Part A and the registrations come from Part B.
    """

    def count_registrations(self, event_id):
        """Return how many participants registered for one event."""
        return self.events[event_id].capacity - self.get_available_seats(event_id)

    def show_count(self, event_id):
        """Print one event with its number of registrations."""
        event = self.events[event_id]
        count = self.count_registrations(event_id)
        print(f"{event_id} | {event.name} | {count}/{event.capacity} registered")

    # 1. Display the top 3 most popular events
    def show_top_events(self):
        # Sort the event IDs by registrations, highest first
        ranked = sorted(self.events, key=self.count_registrations, reverse=True)
        for event_id in ranked[:3]:
            self.show_count(event_id)

    # 2. Calculate total registration revenue
    def calculate_revenue(self):
        """Return the total fees from all participants."""
        total = 0
        for participant_id in self.participants:
            total += self.calculate_total_fee(participant_id)  # method from Part B
        return total

    # 3. Identify events with maximum participation
    def show_max_participation(self):
        # Find the highest count (0 if there are no events)
        highest = max(map(self.count_registrations, self.events), default=0)
        if highest == 0:
            print("No registrations yet.")
            return

        # More than one event can have the highest count
        for event_id in self.events:
            if self.count_registrations(event_id) == highest:
                self.show_count(event_id)

    # 4. Calculate average registrations per event
    def calculate_average(self):
        """Return the average number of registrations per event."""
        if not self.events:  # avoid dividing by zero
            return 0

        total = 0
        for event_id in self.events:
            total += self.count_registrations(event_id)
        return total / len(self.events)

    # 5. Display category-wise participation
    def show_category_participation(self):
        totals = {}  # category -> number of registrations
        for event_id, event in self.events.items():
            category = event.category.title()  # "tech" and "Tech" count as the same
            totals[category] = totals.get(category, 0) + self.count_registrations(event_id)

        for category, count in totals.items():
            print(f"{category}: {count}")

    # 6. Identify events with low registration
    def show_low_registration(self):
        for event_id, event in self.events.items():
            percent_filled = self.count_registrations(event_id) / event.capacity * 100
            if percent_filled < LOW_PERCENT:
                self.show_count(event_id)

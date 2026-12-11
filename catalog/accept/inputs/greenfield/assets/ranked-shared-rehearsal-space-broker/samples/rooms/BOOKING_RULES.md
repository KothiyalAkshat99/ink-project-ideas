# Room rules the booking system does not know (Tomasz, from the coordinators)

1. Rooms need their reset time after every booking before the next one starts (`reset_minutes` in rooms.toml);
   the Recital Hall needs 45 minutes after anything.
2. A booking is *loud* if its CATEGORIES contain one of `loud_categories`. A loud booking may not overlap in time
   with any booking in a room that shares a wall with its room.
3. A request fits a room when the room has every equipment kind asked for and enough capacity for the group.
4. When several rooms fit, take the smallest room (capacity) that fits; if equal, the lowest room id.
5. TENTATIVE events are holds: they block the room like bookings but count separately. CANCELLED events block nothing.
6. Times in the exports are Europe/London unless they end in Z (UTC).

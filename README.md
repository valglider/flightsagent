# Flights Agent - Gmail Label Configuration

## Gmail Label Naming Issue

Gmail reserves certain label names as system labels. When trying to create a label with a reserved name like "travel", you'll receive the error:

> Sorry, you can't create a label named "travel" (it's a reserved system label). Please try another name.

### Solution

Use alternative label names that are not reserved:

| Intended Purpose | Reserved Name | Use Instead |
|-----------------|---------------|-------------|
| Travel emails | `travel` | `Travel-Bookings` |
| Receipts | - | `Receipts` |

### Reserved Gmail System Labels

The following label names cannot be used:
- travel, important, starred, sent, inbox, trash, spam
- drafts, unread, chat, forums, updates, promotions
- social, personal, purchases, finance

### Configuration

Label mappings are defined in `config/gmail-labels.json`.

When labeling emails:
- For flight bookings, hotel reservations, and travel itineraries: use `Travel-Bookings`
- For receipts and invoices: use `Receipts`

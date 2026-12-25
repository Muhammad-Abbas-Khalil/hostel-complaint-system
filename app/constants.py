"""Fixed values used across the app."""

CATEGORIES = ["Electricity", "Water", "Internet", "Furniture", "Cleaning"]
PRIORITIES = ["Low", "Medium", "High"]
STATUSES = ["Pending", "In Progress", "Resolved"]

# A complaint can only move forward, one step at a time.
NEXT_STATUS = {"Pending": "In Progress", "In Progress": "Resolved"}

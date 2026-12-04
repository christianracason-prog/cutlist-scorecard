"""The ten Cut List standards, from the playbook. Shared by every step."""
STANDARDS = [
    ("Show up in the window", "Window", "Arrive within the promised time, or update the customer before you're late"),
    ("Confirm before you start", "Check-in", "Check in through the app so the customer knows you're there"),
    ("Do the full scope", "Scope", "Every requested area, every time, nothing skipped"),
    ("Meet the spec", "Spec", "Mowed at the agreed height, clean edges, trimmed around obstacles, no scalping"),
    ("Leave it clean", "Clean", "Clippings off walkways, driveways and patios"),
    ("Do no harm", "No harm", "No ruts, scalping or damage; report damage already there"),
    ("Photo proof", "Photos", "Before-and-after photos on every job"),
    ("Respect the property", "Property", "Close gates, keep pets safe, leave no trash"),
    ("Communicate problems", "Comms", "Tell the customer and the platform about any issue before leaving"),
    ("Close it out", "Close-out", "Mark the job complete the same day"),
]
MARKETS = ["Austin", "Dallas", "Atlanta", "Orlando", "Charlotte"]
GOLD, GREEN, MIN_JOBS = 95, 88, 10      # tier cutoffs and minimum scored jobs (assumptions)
REPEAT_VALUE = 480                       # assumed repeat business per customer who rebooks (assumption)

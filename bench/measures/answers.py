"""How many answers the row is made of."""

HEADER = "answers"
ORDER = 10


def column(group):
    return str(len(group["rows"]))

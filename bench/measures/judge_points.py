"""Share of blind pairs won, ties count half."""

HEADER = "judge points"
ORDER = 60


def column(group):
    points = group["points"]
    return "-" if points is None else f"{points:.0%}"

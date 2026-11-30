"""
Personal Carbon Footprint Tracker
Course: Computational Thinking and Programming (2026CSAE100)

A menu driven program that records daily activities (travel, electricity,
food, waste), converts them into kg of CO2 using emission factors, and
analyses the results month by month.

Files used:
    emission_factors.csv  - kg CO2 per unit for every activity item
    activity_log.csv      - the user's saved activities
"""

import csv
import os
from datetime import datetime

try:
    import matplotlib
    matplotlib.use("Agg")          # save the chart as a picture, no window needed
    import matplotlib.pyplot as plt
    HAS_CHART = True
except ImportError:
    HAS_CHART = False              # program still works without matplotlib

# Files are always read/written in the same folder as this program
BASE = os.path.dirname(os.path.abspath(__file__))
FACTORS_FILE = os.path.join(BASE, "emission_factors.csv")
LOG_FILE = os.path.join(BASE, "activity_log.csv")
CHART_FILE = os.path.join(BASE, "footprint_chart.png")
REPORT_FILE = os.path.join(BASE, "carbon_report.txt")

# Used to re-create emission_factors.csv if the file is missing
DEFAULT_FACTORS = """category,item,unit,factor
Transport,Petrol car,km,0.17
Transport,Petrol two-wheeler,km,0.07
Transport,City bus,km,0.09
Transport,Metro,km,0.03
Transport,Auto rickshaw,km,0.10
Transport,Train,km,0.04
Transport,Flight,km,0.15
Electricity,Home electricity,kWh,0.71
Electricity,LPG cooking,kg,2.98
Food,Vegetarian meal,meal,0.60
Food,Egg meal,meal,1.00
Food,Chicken meal,meal,1.80
Food,Mutton meal,meal,5.50
Waste,Plastic waste,kg,2.50
Waste,Food waste,kg,0.70
"""
MONTHLY_TARGET = 200.0         # kg CO2 per month (assumed personal target)
CATEGORIES = ["Transport", "Electricity", "Food", "Waste"]


# ----------------------------------------------------------------------
# Classes (Object Modeling - EL Activity 6)
# ----------------------------------------------------------------------
class Activity:
    """Base class: one activity done by the user."""

    category = "General"

    def __init__(self, date, item, quantity, factor):
        self.date = date
        self.item = item
        self.quantity = quantity
        self.__factor = factor          # private attribute (encapsulation)

    def get_factor(self):
        return self.__factor

    def calculate_emission(self):
        return round(self.quantity * self.__factor, 2)

    def to_row(self):
        return [self.date, self.category, self.item, self.quantity,
                self.calculate_emission()]


class TransportActivity(Activity):
    category = "Transport"


class ElectricityActivity(Activity):
    category = "Electricity"


class FoodActivity(Activity):
    category = "Food"


class WasteActivity(Activity):
    category = "Waste"


def make_activity(category, date, item, quantity, factor):
    """Create the correct kind of Activity object for a category."""
    if category == "Transport":
        return TransportActivity(date, item, quantity, factor)
    elif category == "Electricity":
        return ElectricityActivity(date, item, quantity, factor)
    elif category == "Food":
        return FoodActivity(date, item, quantity, factor)
    else:
        return WasteActivity(date, item, quantity, factor)


# ----------------------------------------------------------------------
# File handling functions
# ----------------------------------------------------------------------
def load_factors():
    """Read emission_factors.csv and return a list of dictionaries."""
    factors = []
    if not os.path.exists(FACTORS_FILE):
        with open(FACTORS_FILE, "w", newline="") as f:
            f.write(DEFAULT_FACTORS)
        print("emission_factors.csv was missing, so it was created again.")
    try:
        with open(FACTORS_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row["factor"] = float(row["factor"])
                factors.append(row)
    except (ValueError, KeyError):
        print("Error: emission_factors.csv is not in the correct format.")
        return []
    return factors


def load_log():
    """Read activity_log.csv and return a list of dictionaries."""
    log = []
    if not os.path.exists(LOG_FILE):
        return log
    with open(LOG_FILE, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["quantity"] = float(row["quantity"])
            row["emission_kg"] = float(row["emission_kg"])
            log.append(row)
    return log


def save_activity(activity):
    """Append one activity to activity_log.csv (creates header if new)."""
    new_file = not os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["date", "category", "item", "quantity", "emission_kg"])
        writer.writerow(activity.to_row())


# ----------------------------------------------------------------------
# Input validation functions
# ----------------------------------------------------------------------
def get_number(message):
    """Keep asking until the user types a positive number."""
    while True:
        text = input(message).strip()
        try:
            value = float(text)
            if value <= 0:
                print("  Please enter a number greater than 0.")
            else:
                return value
        except ValueError:
            print("  Invalid input. Please type a number like 12 or 3.5")


def get_date(message):
    """Ask for a date in YYYY-MM-DD format; blank means today."""
    while True:
        text = input(message).strip()
        if text == "":
            return datetime.now().strftime("%Y-%m-%d")
        try:
            datetime.strptime(text, "%Y-%m-%d")
            return text
        except ValueError:
            print("  Invalid date. Use the format YYYY-MM-DD, e.g. 2026-11-05")


def get_choice(message, low, high):
    """Ask for a whole number between low and high."""
    while True:
        text = input(message).strip()
        if text.isdigit() and low <= int(text) <= high:
            return int(text)
        print("  Please enter a number between", low, "and", high)


# ----------------------------------------------------------------------
# Feature 1: add activity
# ----------------------------------------------------------------------
def add_activity(factors):
    print("\n--- Add a New Activity ---")
    for i in range(len(CATEGORIES)):
        print(" ", i + 1, CATEGORIES[i])
    category = CATEGORIES[get_choice("Choose category: ", 1, len(CATEGORIES)) - 1]

    options = [row for row in factors if row["category"] == category]
    for i in range(len(options)):
        print(" ", i + 1, options[i]["item"], "(" + options[i]["unit"] + ")")
    chosen = options[get_choice("Choose item: ", 1, len(options)) - 1]

    quantity = get_number("Enter quantity in " + chosen["unit"] + ": ")
    date = get_date("Enter date (YYYY-MM-DD) or press Enter for today: ")

    activity = make_activity(category, date, chosen["item"], quantity, chosen["factor"])
    save_activity(activity)
    print("Saved! This activity produced", activity.calculate_emission(), "kg CO2.")


# ----------------------------------------------------------------------
# Feature 2: view all
# ----------------------------------------------------------------------
def view_all(log):
    print("\n--- All Activities ---")
    if len(log) == 0:
        print("No activities recorded yet.")
        return
    print("%-12s %-12s %-20s %9s %10s" % ("Date", "Category", "Item", "Quantity", "CO2 (kg)"))
    print("-" * 68)
    for row in log:
        print("%-12s %-12s %-20s %9.1f %10.2f" % (row["date"], row["category"],
              row["item"], row["quantity"], row["emission_kg"]))
    print("-" * 68)
    print("Total entries:", len(log))


# ----------------------------------------------------------------------
# Computational features
# ----------------------------------------------------------------------
def filter_by_month(log, month):
    """Return only the rows whose date starts with the month (YYYY-MM)."""
    return [row for row in log if row["date"].startswith(month)]


def category_totals(rows):
    """Add up emissions for each category and return a dictionary."""
    totals = {}
    for c in CATEGORIES:
        totals[c] = 0.0
    for row in rows:
        totals[row["category"]] += row["emission_kg"]
    return totals


def get_months(log):
    """Return the sorted list of different months present in the log."""
    months = set()
    for row in log:
        months.add(row["date"][:7])
    return sorted(months)


def choose_month(log):
    """Show available months and let the user pick one."""
    months = get_months(log)
    if len(months) == 0:
        print("No data available. Add some activities first.")
        return None
    print("Available months:")
    for i in range(len(months)):
        print(" ", i + 1, months[i])
    return months[get_choice("Choose month: ", 1, len(months)) - 1]


def monthly_summary(log):
    print("\n--- Monthly Summary ---")
    month = choose_month(log)
    if month is None:
        return
    rows = filter_by_month(log, month)
    totals = category_totals(rows)
    total = sum(totals.values())
    print("\nMonth:", month, "| Activities:", len(rows))
    print("%-12s %10s %8s" % ("Category", "CO2 (kg)", "Share"))
    for c in CATEGORIES:
        share = (totals[c] / total * 100) if total > 0 else 0
        print("%-12s %10.2f %7.1f%%" % (c, totals[c], share))
    print("%-12s %10.2f" % ("TOTAL", total))

    top = max(totals, key=totals.get)
    print("Highest emitting category:", top, "(" + str(round(totals[top], 2)) + " kg)")


def rank_items(rows):
    """Return (item, total_kg) pairs sorted from highest to lowest."""
    item_totals = {}
    for row in rows:
        item_totals[row["item"]] = item_totals.get(row["item"], 0) + row["emission_kg"]
    ranking = list(item_totals.items())
    ranking.sort(key=lambda pair: pair[1], reverse=True)
    return ranking


def show_top_items(log):
    print("\n--- Top Emitting Activities ---")
    month = choose_month(log)
    if month is None:
        return
    ranking = rank_items(filter_by_month(log, month))
    for i in range(min(5, len(ranking))):
        print(" ", i + 1, ranking[i][0], "-", round(ranking[i][1], 2), "kg CO2")


def get_rating(total):
    """Rule based rating of the monthly footprint (decision tree)."""
    if total <= MONTHLY_TARGET * 0.75:
        return "LOW - Excellent! You are well below the target."
    elif total <= MONTHLY_TARGET:
        return "MODERATE - Within the target, but keep watching it."
    elif total <= MONTHLY_TARGET * 1.5:
        return "HIGH - Above the target. Try to reduce."
    else:
        return "VERY HIGH - Far above the target. Action needed."


def get_suggestions(totals, rows):
    """Rule based suggestions using nested conditions."""
    suggestions = []
    total = sum(totals.values())
    if total == 0:
        return ["No data for this month."]

    top = max(totals, key=totals.get)
    if top == "Transport":
        car_km = sum(r["quantity"] for r in rows if r["item"] == "Petrol car")
        if car_km > 50:
            suggestions.append("You drove %.0f km by car. Use metro/bus for some trips." % car_km)
        else:
            suggestions.append("Transport is your top source. Try cycling or walking for short trips.")
    elif top == "Electricity":
        suggestions.append("Switch off idle devices and use LED bulbs / 5-star appliances.")
    elif top == "Food":
        meat = sum(r["emission_kg"] for r in rows if r["item"] in ("Chicken meal", "Mutton meal"))
        if meat > 0.5 * totals["Food"]:
            suggestions.append("Meat meals are most of your food emissions. Try more vegetarian meals.")
        else:
            suggestions.append("Reduce food wastage and prefer local seasonal food.")
    else:
        suggestions.append("Reduce plastic use and segregate waste for recycling.")

    if totals["Waste"] > 0.15 * total:
        suggestions.append("Waste is over 15% of your footprint. Carry a cloth bag and bottle.")
    if totals["Transport"] > 0.4 * total and top != "Transport":
        suggestions.append("Transport is over 40% of your footprint. Consider sharing rides.")
    return suggestions


def compare_with_target(log):
    print("\n--- Target Comparison and Suggestions ---")
    month = choose_month(log)
    if month is None:
        return
    rows = filter_by_month(log, month)
    totals = category_totals(rows)
    total = sum(totals.values())
    difference = total - MONTHLY_TARGET

    print("\nMonth:", month)
    print("Your total   :", round(total, 2), "kg CO2")
    print("Target       :", MONTHLY_TARGET, "kg CO2")
    if difference > 0:
        print("Result       : You are", round(difference, 2), "kg ABOVE the target.")
    else:
        print("Result       : You are", round(-difference, 2), "kg BELOW the target.")
    print("Rating       :", get_rating(total))
    print("Suggestions:")
    for s in get_suggestions(totals, rows):
        print("  *", s)


def compare_months(log):
    """Compare each month with the previous month to see the trend."""
    print("\n--- Month-to-Month Trend ---")
    months = get_months(log)
    if len(months) < 2:
        print("Need data from at least 2 months to compare.")
        return
    previous = None
    for m in months:
        total = sum(r["emission_kg"] for r in filter_by_month(log, m))
        if previous is None:
            print(m, ":", round(total, 2), "kg")
        else:
            change = (total - previous) / previous * 100
            word = "increase" if change > 0 else "decrease"
            print(m, ":", round(total, 2), "kg (", round(abs(change), 1), "% ", word, ")")
        previous = total


# ----------------------------------------------------------------------
# Visualisation and report
# ----------------------------------------------------------------------
def show_chart(log):
    print("\n--- Category Bar Chart ---")
    months = get_months(log)
    if len(months) == 0:
        print("No data available.")
        return
    if not HAS_CHART:
        print("matplotlib is not installed, so the picture chart is not possible.")
        print("Showing a text chart instead (each * = 5 kg CO2):")
        for m in months:
            totals = category_totals(filter_by_month(log, m))
            print(m)
            for c in CATEGORIES:
                print("  %-12s %s %.1f" % (c, "*" * int(totals[c] / 5), totals[c]))
        return
    width = 0.8 / len(months)
    for j in range(len(months)):
        totals = category_totals(filter_by_month(log, months[j]))
        positions = [i + j * width for i in range(len(CATEGORIES))]
        plt.bar(positions, [totals[c] for c in CATEGORIES], width=width, label=months[j])
    plt.xticks([i + 0.4 - width / 2 for i in range(len(CATEGORIES))], CATEGORIES)
    plt.ylabel("kg CO2")
    plt.title("Carbon Footprint by Category")
    plt.legend()
    plt.savefig(CHART_FILE, dpi=150, bbox_inches="tight")
    plt.close()
    print("Chart saved as footprint_chart.png in the project folder.")


def generate_report(log):
    print("\n--- Generate Text Report ---")
    months = get_months(log)
    if len(months) == 0:
        print("No data available.")
        return
    with open(REPORT_FILE, "w") as f:
        f.write("CARBON FOOTPRINT REPORT\n")
        f.write("=" * 40 + "\n")
        f.write("Generated on: " + datetime.now().strftime("%Y-%m-%d") + "\n\n")
        for m in months:
            rows = filter_by_month(log, m)
            totals = category_totals(rows)
            total = sum(totals.values())
            f.write("Month: " + m + "\n")
            for c in CATEGORIES:
                f.write("  %-12s %8.2f kg\n" % (c, totals[c]))
            f.write("  %-12s %8.2f kg\n" % ("TOTAL", total))
            f.write("  Rating: " + get_rating(total) + "\n\n")
    print("Report saved as carbon_report.txt")


# ----------------------------------------------------------------------
# Main menu
# ----------------------------------------------------------------------
def show_menu():
    print("\n========= CARBON FOOTPRINT TRACKER =========")
    print(" 1. Add activity")
    print(" 2. View all activities")
    print(" 3. Monthly summary")
    print(" 4. Top emitting activities")
    print(" 5. Compare with target + suggestions")
    print(" 6. Month-to-month trend")
    print(" 7. Show bar chart")
    print(" 8. Generate text report")
    print(" 9. Exit")


def main():
    factors = load_factors()
    if len(factors) == 0:
        return
    while True:
        show_menu()
        choice = get_choice("Enter your choice (1-9): ", 1, 9)
        log = load_log()           # reload so new entries are included
        if choice == 1:
            add_activity(factors)
        elif choice == 2:
            view_all(log)
        elif choice == 3:
            monthly_summary(log)
        elif choice == 4:
            show_top_items(log)
        elif choice == 5:
            compare_with_target(log)
        elif choice == 6:
            compare_months(log)
        elif choice == 7:
            show_chart(log)
        elif choice == 8:
            generate_report(log)
        else:
            print("Thank you for using the Carbon Footprint Tracker. Bye!")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed. Bye!")

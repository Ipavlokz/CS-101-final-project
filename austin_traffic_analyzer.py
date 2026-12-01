"""
Austin, TX, road accidents data analyzer.

By:
- Pablo Chávez Korkowski A01649720
- Diego Emmanuel Magallón Páramo A01986170
- Diego Alejandro Chávez García A01985335
"""

# ------- SETUP --------------------------------------------------------------
# Note: Requires Matplotlib.
# - VS Code: Run `pip install matplotlib` in the terminal.
# - Thonny: Go to Tools > Manage packages and install matplotlib.

import csv
from datetime import datetime
import matplotlib.pyplot as plt

dataset = "accidents_dataset.csv"


# ------- READ DATASET -------------------------------------------------------

def read_dataset(dataset):
    """TURN the data set into a matrix with headers and rows"""
    matrix = []

    with open(dataset, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader)

        for row in reader:
            matrix.append(row)

    return headers, matrix


# ------- FUNCTION 1: ACCIDENTS BY HOUR AND DAY -------------------------------

def counts_hour_wkly(headers, matrix):
    """Counts and shows accidents by hour and weekday

    Then return lists of hourly and weekday counts
    """
    date_column = headers.index("crash_timestamp_ct")

    hours = []
    days = []

    for i in range(24):
        hours.append(0)

    for i in range(7):
        days.append(0)

    day_names = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    for row in matrix:
        date = row[date_column].strip()

        if date != "":
            time = date.replace("T", " ").split()[1]
            hour = int(time.split(":")[0])
            hours[hour] += 1

            # The first 10 characters contain the date: YYYY-MM-DD.
            day = datetime.strptime(date[:10], "%Y-%m-%d").weekday()
            days[day] += 1

    print("\n---- ACCIDENTS BY HOUR ----\n")

    for i in range(24):
        print(f"{i:02d}:00 - {hours[i]} accident(s)")

    max_hour = hours.index(max(hours))
    min_hour = hours.index(min(hours))

    print(f"\nHour with most accidents: {max_hour:02d}:00")
    print(f"Number of accidents: {max(hours)}")

    print(f"\nHour with fewest accidents: {min_hour:02d}:00")
    print(f"Number of accidents: {min(hours)}")

    print("\n---- ACCIDENTS BY DAY OF THE WEEK ----\n")

    for i in range(7):
        print(f"{day_names[i]} - {days[i]} accident(s)")

    max_day = days.index(max(days))
    min_day = days.index(min(days))

    print(f"\nDay with most accidents: {day_names[max_day]}")
    print(f"Number of accidents: {max(days)}")

    print(f"\nDay with fewest accidents: {day_names[min_day]}")
    print(f"Number of accidents: {min(days)}")

    print("\nIf counts are tied, the first hour or day is shown.")

    return hours, days


# ------- FUNCTION 2: STREETS WITH THE MOST ACCIDENTS -------------------------

def counts_streets(headers, matrix):
    """Count accidents by street and display the top five streets.

    Return a dictionary with the counts for all reported streets.
    """
    street_column = headers.index("rpt_street_name")
    street_counts = {}

    for row in matrix:
        street = row[street_column].strip()

        if street != "" and street.upper() != "NOT REPORTED":
            if street in street_counts:
                street_counts[street] += 1
            else:
                street_counts[street] = 1

    top_5 = sorted(
        street_counts.items(),
        key=lambda item: item[1],
        reverse=True
    )[:5]

    print("\n---- TOP 5 STREETS WITH THE MOST ACCIDENTS ----\n")

    for street, count in top_5:
        print(f"{street}: {count} accident(s)")

    return street_counts


# ------- FUNCTION 3: ACCIDENTS BY VEHICLE TYPE -------------------------------

def counts_vehicle_types(headers, matrix):
    """Count accidents involving each vehicle type

    Count each type only once per accident.
    """
    vehicle_column = headers.index("units_involved")
    vehicle_counts = {}

    for row in matrix:
        units = row[vehicle_column].strip()

        if units != "" and units.upper() != "NOT REPORTED":
            vehicle_types = units.split(" & ")

            # Start a new list of counted types for each accident.
            counted_types = []

            for vehicle in vehicle_types:
                vehicle = vehicle.strip()

                if (
                    vehicle != ""
                    and vehicle.upper() != "NOT REPORTED"
                    and vehicle not in counted_types
                ):
                    counted_types.append(vehicle)

                    if vehicle in vehicle_counts:
                        vehicle_counts[vehicle] += 1
                    else:
                        vehicle_counts[vehicle] = 1

    ordered = sorted(
        vehicle_counts.items(),
        key=lambda item: item[1],
        reverse=True
    )

    print("\n---- ACCIDENTS INVOLVING EACH VEHICLE TYPE ----\n")

    for vehicle, count in ordered:
        print(f"{vehicle}: {count} accident(s)")

    print("\nEach type is counted only once per accident.")
    print("One accident may involve more than one type.")

    return vehicle_counts


# ------- FUNCTION 4: SEVERITY BY SPEED LIMIT --------------------------------

def counts_severity_by_speed(headers, matrix):
    """Group accidents by speed limit and show their severity percentages

    Return total and severe accident counts for each valid speed limit.
    A severe accident has at least one death or suspected serious injury.
    """
    speed_column = headers.index("crash_speed_limit")
    death_column = headers.index("death_cnt")
    injury_column = headers.index("sus_serious_injry_cnt")

    results = {}

    for row in matrix:
        speed_text = row[speed_column].strip()

        # Skip missing speed limits and nonpositive values.
        if speed_text == "":
            continue

        speed = int(speed_text)

        if speed <= 0:
            continue

        deaths = int(row[death_column].strip() or 0)
        serious_injuries = int(row[injury_column].strip() or 0)

        if speed not in results:
            results[speed] = {"total": 0, "severe": 0}

        results[speed]["total"] += 1

        if deaths > 0 or serious_injuries > 0:
            results[speed]["severe"] += 1

    print("\n---- ACCIDENT SEVERITY BY SPEED LIMIT ----\n")
    print("Severe: at least one death or suspected serious injury.\n")

    for speed in sorted(results):
        total = results[speed]["total"]
        severe = results[speed]["severe"]
        percentage = severe / total * 100

        print(
            f"{speed} mph: {total} accident(s), "
            f"{severe} severe ({percentage:.1f}%)"
        )

    print("\nSpeed limits are not the actual speeds of the vehicles.")

    return results


# ------- FUNCTION 5: GENERATE GRAPHS ----------------------------------------

def generate_graphs(headers, matrix):
    """Display and save two bar charts of accident counts as PNG files

    Generates one chart by hour and another by weekday :)
    """
    date_column = headers.index("crash_timestamp_ct")

    hours = []
    days = []

    for i in range(24):
        hours.append(0)

    for i in range(7):
        days.append(0)

    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    for row in matrix:
        date = row[date_column].strip()

        if date != "":
            time = date.replace("T", " ").split()[1]
            hour = int(time.split(":")[0])
            day = datetime.strptime(date[:10], "%Y-%m-%d").weekday()

            hours[hour] += 1
            days[day] += 1

    print("\nClose the first graph to view the second one.")
    print("Close the second graph and return to the menu.")

    # Each bar represents the number of accidents during one hour.
    plt.figure(figsize=(10, 5))
    plt.bar(range(24), hours)
    plt.xticks(range(24))
    plt.xlabel("Hour of the day")
    plt.ylabel("Number of accidents")
    plt.title("Accidents by hour")
    plt.tight_layout()
    plt.savefig("accidents_by_hour.png")
    plt.show()

    # Each bar represents the number of accidents on one weekday.
    plt.figure(figsize=(8, 5))
    plt.bar(day_names, days)
    plt.xlabel("Day of the week")
    plt.ylabel("Number of accidents")
    plt.title("Accidents by day of the week")
    plt.tight_layout()
    plt.savefig("accidents_by_day.png")
    plt.show()

    print("\nGraphs saved as:")
    print("- accidents_by_hour.png")
    print("- accidents_by_day.png")


# ------- FUNCTION 6: EXPORT ANALYSIS ----------------------------------------

def export_analysis(headers, matrix):
    """Run analyses 1 through 4 and write their results to a text file

    It replaces accident_report.txt with the new results each time.
    """
    hours, days = counts_hour_wkly(headers, matrix)
    streets = counts_streets(headers, matrix)
    vehicles = counts_vehicle_types(headers, matrix)
    speeds = counts_severity_by_speed(headers, matrix)

    day_names = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    top_streets = sorted(
        streets.items(),
        key=lambda item: item[1],
        reverse=True
    )[:5]

    ordered_vehicles = sorted(
        vehicles.items(),
        key=lambda item: item[1],
        reverse=True
    )

    with open("accident_report.txt", "w", encoding="utf-8") as file:
        file.write("AUSTIN TRAFFIC ACCIDENT ANALYSIS\n")
        file.write(f"Dataset: {dataset}\n")
        file.write(f"Total records: {len(matrix)}\n")

        file.write("\n---- ACCIDENTS BY HOUR ----\n")

        for i in range(24):
            file.write(f"{i:02d}:00 - {hours[i]} accident(s)\n")

        file.write("\n---- ACCIDENTS BY DAY OF THE WEEK ----\n")

        for i in range(7):
            file.write(f"{day_names[i]} - {days[i]} accident(s)\n")

        file.write("\n---- TOP 5 STREETS WITH THE MOST ACCIDENTS ----\n")

        for street, count in top_streets:
            file.write(f"{street}: {count} accident(s)\n")

        file.write("\n---- ACCIDENTS INVOLVING EACH VEHICLE TYPE ----\n")

        for vehicle, count in ordered_vehicles:
            file.write(f"{vehicle}: {count} accident(s)\n")

        file.write("\nEach type is counted only once per accident.\n")
        file.write("One accident may involve more than one type.\n")

        file.write("\n----  ACCIDENT SEVERITY BY SPEED LIMIT ----\n")
        file.write(
            "Severe: at least one death or suspected serious injury.\n\n"
        )

        for speed in sorted(speeds):
            total = speeds[speed]["total"]
            severe = speeds[speed]["severe"]
            percentage = severe / total * 100

            file.write(
                f"{speed} mph: {total} accident(s), "
                f"{severe} severe ({percentage:.1f}%)\n"
            )

        file.write(
            "\nSpeed limits are not the actual speeds of the vehicles.\n"
        )

    print("\nReport saved as accident_report.txt")
    print("Any previous report with this name has been replaced.")


# ------- MENU --------------------------------------------------------------

def menu():
    """This are the avaible options for the user to choose from"""
    option = int(input("""
    AUSTIN TRAFFIC ACCIDENT ANALYZER

    1) Accidents by hour and day
    2) Streets with the most accidents
    3) Accidents involving each vehicle type
    4) Accident severity by speed limit
    5) Generate and save graphs
    6) Export analysis to a text file
    7) Exit

    Enter an option number (1-7): """))

    return option


# ------- MAIN PROGRAM ------------------------------------------------------

def main():
    """Analyze Austin traffic accidents through an interactive menu

    The menu is displayed 
    until the user chooses to exit
    """
    headers, matrix = read_dataset(dataset)

    print(f"\nDataset loaded: {len(matrix)} records.")

    answer = menu()

    while answer != 7:
        match answer:
            case 1:
                counts_hour_wkly(headers, matrix)
            case 2:
                counts_streets(headers, matrix)
            case 3:
                counts_vehicle_types(headers, matrix)
            case 4:
                counts_severity_by_speed(headers, matrix)
            case 5:
                generate_graphs(headers, matrix)
            case 6:
                export_analysis(headers, matrix)
            case _:
                print(f"\n{answer} is not a valid option :( Enter a number from 1 to 7.")

        answer = menu()

    print("\nProgram finished. Arigato :3")


main()

from pathlib import Path
import csv
from datetime import datetime

import matplotlib.pyplot as plt

path = Path('weather_data/death_valley_2021_simple.csv')
lines = path.read_text(encoding='utf-8').splitlines()


reader = csv.reader(lines)
header_row = next(reader)




# Extract dates and high and low temperatures.
dates, highs, lows = [], [], []
for row in reader:
        current_date = datetime.strptime(row[2], '%m/%d/%Y')
        try:
            high = int(row[3])
        except ValueError:
            print(f"Error parsing high temperature for {current_date}")
            continue
        try:
            low = int(row[4])
        except ValueError:
            print(f"Error parsing low temperature for {current_date}")
            continue

        dates.append(current_date)
        highs.append(high)
        lows.append(low)


# Plot the high and low temperatures.
plt.style.use('seaborn-v0_8')
fig, ax = plt.subplots(figsize=(14, 8))
ax.plot(dates, highs, linewidth=3, color='red', alpha=0.5)
ax.plot(dates, lows, linewidth=3, color='blue', alpha=0.5)
ax.fill_between(dates, highs, lows, facecolor='blue', alpha=0.1)


# Format the plot.
title = "Daily High and Low Temperatures, 2021\nDeath Valley, CA"
ax.set_title(title, fontsize=20)
ax.set_xlabel('', fontsize=16)
ax.set_ylabel("Temperature (F)", fontsize=16)
ax.tick_params(axis='both', which='major', labelsize=16)

plt.show()

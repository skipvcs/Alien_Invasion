import plotly.express as px


from die import Die
import die


# Create two D6 dice.
die_1 = Die()
die_2 = Die()


# Make some rolls, and store results in a list.
results = []
for roll_num in range(1000):
    result = die_1.roll() + die_2.roll()
    results.append(result)


# Analyze the results.
frequencies = []
max_result = die_1.num_sides + die_2.num_sides
for value in range(2, max_result + 1):
    frequency = results.count(value)
    frequencies.append(frequency)



# Visualize the results.
title = "Results of Rolling Two D6 1000 Times"
labels = {'x': 'Result', 'y': 'Frequency of Result'}
possible_values = list(range(2, max_result + 1))
fig = px.bar(x=possible_values, y=frequencies, title=title, labels=labels)


# Customize the appearance of the chart.
fig.update_layout(xaxis_dtick=1)



fig.show()



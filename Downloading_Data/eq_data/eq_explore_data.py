from pathlib import Path
import json



# Read data as a string and convert to Python object.
path = Path('eq_data/eq_data_1_day_m1.geojson')
contents = path.read_text(encoding='utf-8')
all_eq_data = json.loads(contents)



# Examine all earthquakes in the dataset.
all_eq_dicts = all_eq_data['features']

mags, lons, lats = [], [], []
for eq in all_eq_dicts:
    mag = eq['properties']['mag']
    mags.append(mag)
    lon = eq['geometry']['coordinates'][0]
    lons.append(lon)
    lat = eq['geometry']['coordinates'][1]
    lats.append(lat)

print(mags[:10])
print(lons[:5])
print(lats[:5])



# Create a more readable version of the earthquake data.
path = Path('eq_data/readable_eq_data.geojson')
readable_contents = json.dumps(all_eq_data, indent=4)
path.write_text(readable_contents, encoding='utf-8')



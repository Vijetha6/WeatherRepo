import os
os.environ['API_KEY']='c80e213b2807190025be63729d4f37c5'
from main import fetch_weather_data,get_coords
print(fetch_weather_data(get_coords('London')))

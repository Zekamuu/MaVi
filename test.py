import requests

url = 'https://api.polygon.io/v2/aggs/ticker/GOOG/range/1/day/1682223351000/1713672951000?adjusted=true&sort=asc&limit=50000&apiKey=XXX'

response = requests.get(url)
data = response.json()

print(data)
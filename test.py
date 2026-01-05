import requests

url = 'http://localhost:8080/2015-03-31/functions/function/invocations'

request = {
    "url": "https://raw.githubusercontent.com/AlbertPKW/Vehicle-Damage-Identification/refs/heads/main/1482.jpg"
}

result = requests.post(url, json=request).json()
print(result)
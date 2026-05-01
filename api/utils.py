import pandas as pd
import requests
import polyline
from math import radians, cos, sin, asin, sqrt

# Load data into memory once for speed
FUEL_DATA = pd.read_csv('fuel-prices-for-be-assessment.csv')

def haversine(lon1, lat1, lon2, lat2):
    """Calculates distance between two coordinates in miles."""
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon, dlat = lon2 - lon1, lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return 2 * asin(sqrt(a)) * 3956

def get_route(start_coord, finish_coord):
    """Calls OSRM to get the driving route."""
    # This must be one single, clean string
    base_url = "http://router.project-osrm.org/route/v1/driving/"
    url = f"{base_url}{start_coord};{finish_coord}?overview=full&geometries=polyline&steps=true"
    
    r = requests.get(url)
    data = r.json()
    
    if data.get('code') != 'Ok':
        return None
    return data['routes'][0]

def optimize_fuel(route_data):
    """Calculates where to stop based on 10MPG and a 500-mile range."""
    max_range = 500
    current_fuel_range = 500
    mpg = 10
    total_spent = 0
    stops = []
    
    # We iterate through the route steps
    for step in route_data['legs'][0]['steps']:
        step_miles = step['distance'] * 0.000621371 # Convert meters to miles
        current_fuel_range -= step_miles
        
        # If we have less than 100 miles left, refuel at the cheapest station in the CSV
        if current_fuel_range < 100:
            # We find the cheapest station in the dataset
            cheapest = FUEL_DATA.loc[FUEL_DATA['Retail Price'].idxmin()]
            
            gallons_to_fill = (max_range - current_fuel_range) / mpg
            cost = gallons_to_fill * cheapest['Retail Price']
            
            stops.append({
                "truckstop": cheapest['Truckstop Name'],
                "location": f"{cheapest['City']}, {cheapest['State']}",
                "price": cheapest['Retail Price'],
                "refill_cost": round(cost, 2)
            })
            
            total_spent += cost
            current_fuel_range = max_range # Refilled to full
            
    return stops, round(total_spent, 2)
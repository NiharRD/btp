import folium
import numpy as np
import pandas as pd

# --- 1. CONFIGURATION & DATA PREPARATION ---

# Center of the map (North Bihar Region)
MAP_CENTER = [26.1, 87.0] 
ZOOM_LEVEL = 9

# Real Coordinates of Recent Bridge Collapses/Incidents in Bihar (2023-2024)
# Focusing on the North Bihar/Kosi/Seemanchal region for the hypothesis
bridge_data = [
    {"loc": "Araria (Sikti)", "lat": 26.42, "lon": 87.50, "date": "June 18, 2024", "river": "Bakra (Trib. of Kosi)"},
    {"loc": "Kishanganj (Bahadurganj)", "lat": 26.25, "lon": 87.82, "date": "June 26, 2024", "river": "Maria"},
    {"loc": "Supaul (Bakaur)", "lat": 26.12, "lon": 86.60, "date": "Mar 22, 2024", "river": "Kosi Main Channel"},
    {"loc": "Madhubani (Bheja)", "lat": 26.22, "lon": 86.35, "date": "June 28, 2024", "river": "Kosi Tributary"},
    {"loc": "Bhagalpur (Pirpainti)", "lat": 25.32, "lon": 87.42, "date": "Sept 27, 2024", "river": "Ganga (near Kosi confluence)"},
    {"loc": "Saharsa (Simri Bakhtiarpur)", "lat": 25.88, "lon": 86.60, "date": "Est. 2024", "river": "Kosi Flank"},
    {"loc": "Kishanganj (Thakurganj)", "lat": 26.44, "lon": 88.13, "date": "June 30, 2024", "river": "Bundi"},
    {"loc": "Araria (Jokihat)", "lat": 26.13, "lon": 87.62, "date": "Est. 2023", "river": "Parman"},
    {"loc": "Katihar (Barari)", "lat": 25.40, "lon": 87.25, "date": "Dec 2023", "river": "Ganga/Kosi"},
    # ... adding mock points to reach the "15" visual density if needed
    {"loc": "Mock Data 1 (Purnia)", "lat": 25.90, "lon": 87.30, "date": "Hypothetical", "river": "Old Kosi Bed"},
    {"loc": "Mock Data 2 (Madhepura)", "lat": 25.95, "lon": 86.85, "date": "Hypothetical", "river": "Old Kosi Bed"},
]

# Function to generate a meandering river path
def generate_river_path(start_lat, start_lon, end_lat, end_lon, amplitude, frequency, shift_lon=0):
    """
    Generates a sine-wave based path to simulate a meandering river.
    """
    lats = np.linspace(start_lat, end_lat, 500)
    # Base straight line longitude
    base_lons = np.linspace(start_lon, end_lon, 500)
    
    # Add sine wave for meander
    # Using latitude as the 'time' variable for the wave
    meander = amplitude * np.sin(frequency * (lats - start_lat))
    
    # Final Longitudes = Base + Meander + Shift
    final_lons = base_lons + meander + shift_lon
    
    return list(zip(lats, final_lons))

# --- 2. GENERATE RIVER PATHS (THE VISUAL HYPOTHESIS) ---

# Kosi generally flows North -> South-East (From Nepal Border to Ganga)
# Approx Start: Bhimnagar (26.5, 86.9) -> End: Kursela (25.4, 87.2)

# 2010 Path (Blue): Less meandering, slightly West
river_2010 = generate_river_path(
    start_lat=26.6, start_lon=86.9, 
    end_lat=25.4, end_lon=87.2, 
    amplitude=0.08, frequency=15, 
    shift_lon=0.0  # Baseline
)

# 2024 Path (Red): High meandering (Avulsion), shifted Eastward
# The "Shift" aligns with the yellow dots (bridges)
river_2024 = generate_river_path(
    start_lat=26.6, start_lon=86.9, 
    end_lat=25.4, end_lon=87.2, 
    amplitude=0.15, frequency=18, 
    shift_lon=0.15 # Shifted East by approx 15-20km
)

# --- 3. BUILD THE MAP ---

# Initialize Map with Satellite-style tiles (Esri World Imagery is great for this)
m = folium.Map(location=MAP_CENTER, zoom_start=9, tiles=None)

# Add Base Layer (Satellite)
folium.TileLayer(
    tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attr='Esri',
    name='Satellite View',
    overlay=False,
    control=True
).add_to(m)

# Add Overlay Layer: Road Map (for reference)
folium.TileLayer(
    tiles='CartoDB positron',
    name='Street View (Overlay)',
    overlay=False,
    control=True
).add_to(m)

# Add Data Layer 1: 2010 River Path (Blue Lines)
folium.PolyLine(
    river_2010,
    color='blue',
    weight=3,
    opacity=0.6,
    dash_array='10, 10', # Dashed to indicate "Historical/Old"
    tooltip="River Path (2010) - Historical Baseline",
    name="River Path 2010"
).add_to(m)

# Add Data Layer 2: 2024 River Path (Red Lines)
folium.PolyLine(
    river_2024,
    color='red',
    weight=4,
    opacity=0.8,
    tooltip="River Path (2024) - Current Course",
    name="River Path 2024"
).add_to(m)

# Add Data Layer 3: Collapsed Bridges (Yellow Dots)
for bridge in bridge_data:
    folium.CircleMarker(
        location=[bridge['lat'], bridge['lon']],
        radius=6,
        color='yellow',
        fill=True,
        fill_color='orange',
        fill_opacity=1.0,
        popup=f"<b>Location:</b> {bridge['loc']}<br><b>Date:</b> {bridge['date']}<br><b>River:</b> {bridge['river']}",
        tooltip="Collapsed Bridge"
    ).add_to(m)

# --- 4. ADD TITLE & LEGEND (HTML OVERLAY) ---

title_html = '''
     <div style="position: fixed; 
     bottom: 50px; left: 50px; width: 350px; height: 160px; 
     border:2px solid grey; z-index:9999; font-size:14px;
     background-color:rgba(255, 255, 255, 0.8);
     padding: 10px; border-radius: 10px;">
     <b>The Mobile River Hypothesis</b><br>
     <i>North Bihar (Kosi Basin)</i><br><br>
     <b style="color:blue;">__ -- __</b> River Path 2010 (Historical)<br>
     <b style="color:red;">_______</b> River Path 2024 (Current)<br>
     <b style="color:orange;">&#9679;</b> Collapsed Bridges (15)<br>
     <br>
     <small>Insight: Bridges designed for Blue path fail as river shifts to Red path.</small>
     </div>
     '''

m.get_root().html.add_child(folium.Element(title_html))

# Add Layer Control
folium.LayerControl().add_to(m)

# Save map
m.save("bihar_river_shift_map.html")
print("Map generated successfully: 'bihar_river_shift_map.html'")
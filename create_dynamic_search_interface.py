#!/usr/bin/env python3
"""
Dynamic Search Interface Creator
===============================

Creates a dynamic search interface with:
- Gray menu background
- Home button added
- Search menu shows only search box in left column
- Search box removed from main window
- Road information displayed below when identified

Author: AI Assistant
Date: December 2024
"""

import json
import time
import os
from typing import List, Dict

class DynamicSearchInterfaceCreator:
    """Dynamic search interface creator"""
    
    def __init__(self):
        self.data_file = "enhanced_segments_with_street_code.json"
        self.output_html = "dynamic_search_interface.html"
        
        print("🚀 Dynamic Search Interface Creator initialized")

    def load_existing_data(self) -> List[Dict]:
        """Load existing segments data from JSON file"""
        print(f"📂 Loading existing segments data from: {self.data_file}")
        
        try:
            if not os.path.exists(self.data_file):
                print(f"   ❌ Data file not found: {self.data_file}")
                return []
            
            with open(self.data_file, 'r') as f:
                segments = json.load(f)
            
            print(f"   ✅ Loaded {len(segments):,} segments from JSON file")
            return segments
            
        except Exception as e:
            print(f"   ❌ Error loading segments data: {e}")
            return []

    def create_dynamic_search_interface(self, segments: List[Dict]):
        """Create dynamic search interface with menu-driven functionality"""
        print(f"🗺️ Creating dynamic search interface...")
        
        if not segments:
            print("   ❌ No segments to display")
            return
        
        # Calculate bounds and statistics
        all_lats = [coord[1] for segment in segments for coord in segment['coords']]
        all_lons = [coord[0] for segment in segments for coord in segment['coords']]
        
        min_lat, max_lat = min(all_lats), max(all_lats)
        min_lon, max_lon = min(all_lons), max(all_lons)
        center_lat = (min_lat + max_lat) / 2
        center_lon = (min_lon + max_lon) / 2
        
        # Calculate length statistics
        lengths = [segment['length_m'] for segment in segments]
        total_length = sum(lengths)
        max_length = max(lengths)
        # Filter lengths > 10m for minimum calculation
        lengths_over_10m = [length for length in lengths if length > 10]
        min_length = min(lengths_over_10m) if lengths_over_10m else 0
        
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Santo Domingo Road Segments - Dynamic Search Interface</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>
    <style>
        body {{ 
            margin: 0; 
            padding: 0; 
            font-family: Arial, sans-serif; 
            background-color: #f5f5f5;
        }}
        
        .header {{ 
            background: linear-gradient(135deg, #2c5282 0%, #2a4365 100%); 
            color: white; 
            padding: 20px; 
            text-align: center; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .header h1 {{ 
            margin: 0; 
            font-size: 24px; 
            font-weight: 300;
        }}
        
        .header p {{ 
            margin: 5px 0 0 0; 
            opacity: 0.9; 
        }}
        
        .menu-strip {{ 
            background: #6c757d; 
            color: white; 
            padding: 10px 20px; 
            text-align: center; 
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .menu-strip ul {{ 
            list-style: none; 
            margin: 0; 
            padding: 0; 
            display: flex; 
            justify-content: center; 
            gap: 30px;
        }}
        
        .menu-strip li {{ 
            display: inline-block;
        }}
        
        .menu-strip a {{ 
            color: white; 
            text-decoration: none; 
            font-weight: 500;
            padding: 8px 15px;
            border-radius: 5px;
            transition: background-color 0.3s;
            cursor: pointer;
        }}
        
        .menu-strip a:hover {{ 
            background-color: rgba(255,255,255,0.2);
        }}
        
        .menu-strip a.active {{ 
            background-color: rgba(255,255,255,0.3);
        }}
        
        .container {{ 
            display: flex; 
            height: calc(100vh - 160px); 
        }}
        
        .sidebar {{ 
            width: 450px; 
            background: white; 
            padding: 20px; 
            overflow-y: auto; 
            border-right: 1px solid #e0e0e0;
            box-shadow: 2px 0 10px rgba(0,0,0,0.05);
        }}
        
        #map {{ 
            flex: 1; 
            height: 100%; 
        }}
        
        .info-card {{ 
            background: white; 
            padding: 20px; 
            border-radius: 12px; 
            margin-bottom: 20px; 
            border: 1px solid #e0e0e0; 
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }}
        
        .stats-card {{ 
            background: linear-gradient(135deg, #2c5282 0%, #2a4365 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(44, 82, 130, 0.3);
        }}
        
        .search-only-card {{ 
            background: linear-gradient(135deg, #2c5282 0%, #2a4365 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(44, 82, 130, 0.3);
        }}
        
        .info-card h3, .info-card h4 {{ 
            margin: 0 0 15px 0; 
            color: #2c5282; 
            font-size: 18px;
            font-weight: 500;
        }}
        
        .search-only-card h4 {{ 
            color: white; 
        }}
        
        .search-section {{ 
            margin-bottom: 20px;
            padding: 15px;
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
        }}
        
        .search-section h5 {{ 
            margin: 0 0 10px 0; 
            color: white; 
            font-size: 16px;
            font-weight: 600;
        }}
        
        .search-box {{ 
            width: 100%; 
            padding: 12px; 
            margin: 8px 0; 
            border: 2px solid #e0e0e0; 
            border-radius: 8px; 
            font-size: 14px;
            transition: border-color 0.3s;
            box-sizing: border-box;
        }}
        
        .search-box:focus {{ 
            outline: none; 
            border-color: #2c5282; 
        }}
        
        .search-box-compact {{ 
            width: 90%; 
            padding: 10px; 
            margin: 8px 0; 
            border: 2px solid #e0e0e0; 
            border-radius: 8px; 
            font-size: 14px;
            transition: border-color 0.3s;
            box-sizing: border-box;
        }}
        
        .dropdown {{ 
            padding: 12px; 
            margin: 8px 0; 
            border: 2px solid #e0e0e0; 
            border-radius: 8px; 
            font-size: 14px;
            background: white;
            transition: border-color 0.3s;
            box-sizing: border-box;
        }}
        
        .dropdown:focus {{ 
            outline: none; 
            border-color: #2c5282; 
        }}
        
        .dropdown-small {{ 
            width: 25%; 
            padding: 10px; 
            margin: 8px 5px 8px 0; 
            border: 2px solid #e0e0e0; 
            border-radius: 8px; 
            font-size: 14px;
            background: white;
            transition: border-color 0.3s;
            box-sizing: border-box;
        }}
        
        .dropdown-medium {{ 
            width: 65%; 
            padding: 10px; 
            margin: 8px 0 8px 5px; 
            border: 2px solid #e0e0e0; 
            border-radius: 8px; 
            font-size: 14px;
            background: white;
            transition: border-color 0.3s;
            box-sizing: border-box;
        }}
        
        .code-input-container {{ 
            display: flex; 
            align-items: center; 
            gap: 5px;
        }}
        
        .hyphen {{ 
            font-size: 18px; 
            font-weight: bold; 
            color: white; 
            margin: 0 5px;
        }}
        
        .btn {{ 
            background: #2c5282; 
            color: white; 
            border: none; 
            padding: 12px 20px; 
            cursor: pointer; 
            border-radius: 8px; 
            width: 100%;
            margin: 8px 0;
            font-size: 14px;
            font-weight: 600;
            transition: background-color 0.3s;
        }}
        
        .btn:hover {{ 
            background: #2a4365; 
        }}
        
        .btn-search {{ 
            background: #38a169; 
        }}
        
        .btn-search:hover {{ 
            background: #2f855a; 
        }}
        
        .btn-clear {{ 
            background: #e53e3e; 
        }}
        
        .btn-clear:hover {{ 
            background: #c53030; 
        }}
        
        .road-info {{ 
            background: linear-gradient(135deg, #2c5282 0%, #2a4365 100%); 
            color: white; 
            padding: 20px; 
            border-radius: 12px; 
            margin: 20px 0;
            display: none;
            max-height: 600px;
            overflow-y: auto;
            box-shadow: 0 4px 15px rgba(44, 82, 130, 0.3);
        }}
        
        .road-info h4 {{ 
            margin: 0 0 15px 0; 
            color: white; 
            font-size: 18px;
        }}
        
        .road-detail {{ 
            margin: 8px 0; 
            padding: 8px 0; 
            border-bottom: 1px solid rgba(255,255,255,0.2); 
            font-size: 14px;
        }}
        
        .road-detail:last-child {{ 
            border-bottom: none; 
        }}
        
        .road-label {{ 
            font-weight: 600; 
            opacity: 0.9;
            display: inline-block;
            min-width: 140px;
        }}
        
        .road-value {{ 
            font-weight: 500; 
            float: right; 
            max-width: 280px;
            word-wrap: break-word;
            text-align: right;
        }}
        
        .status {{ 
            background: #00ff00; 
            color: #000; 
            padding: 15px; 
            border-radius: 8px; 
            margin: 15px 0; 
            font-weight: bold;
            text-align: center;
        }}
        
        .stat-row {{ 
            display: flex; 
            justify-content: space-between; 
            margin: 8px 0; 
            padding: 8px 0; 
            border-bottom: 1px solid rgba(255,255,255,0.2); 
        }}
        
        .stat-row:last-child {{ 
            border-bottom: none; 
        }}
        
        .stat-label {{ 
            font-weight: 500; 
            opacity: 0.9; 
        }}
        
        .stat-value {{ 
            font-weight: 600; 
            font-size: 16px; 
        }}
        
        .street-code-highlight {{ 
            background: rgba(255,255,255,0.2); 
            color: white; 
            padding: 15px; 
            border-radius: 8px; 
            font-weight: 700; 
            font-size: 18px; 
            text-align: center; 
            margin: 15px 0; 
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }}
        
        .loading {{ 
            text-align: center; 
            padding: 50px; 
            color: #666; 
        }}
        
        .loading.hidden {{ 
            display: none; 
        }}
        
        .search-result-info {{ 
            background: rgba(255,255,255,0.1); 
            color: white; 
            padding: 10px; 
            border-radius: 8px; 
            margin: 10px 0; 
            font-size: 14px;
        }}
        
        .hidden {{ 
            display: none !important; 
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🗺️ Santo Domingo Road Segments - Dynamic Search Interface</h1>
        <p>Dynamic interface with menu-driven search functionality</p>
    </div>
    
    <div class="menu-strip">
        <ul>
            <li><a href="#" onclick="showHome()" id="homeBtn">Home</a></li>
            <li><a href="#" onclick="showSearch()" id="searchBtn" class="active">Search</a></li>
            <li><a href="#" onclick="showIntervention()" id="interventionBtn">Intervention</a></li>
            <li><a href="#" onclick="showToBeDefined()" id="toBeDefinedBtn">To be defined</a></li>
        </ul>
    </div>
    
    <div class="container">
        <div class="sidebar" id="sidebar">
            <!-- Home View -->
            <div id="homeView">
                <div class="info-card stats-card">
                    <h3>📊 Statistics</h3>
                    <div class="status" id="status">Loading all segments...</div>
                    <div class="stat-row">
                        <span class="stat-label">Total Segments:</span>
                        <span class="stat-value">{len(segments):,}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Loaded Segments:</span>
                        <span class="stat-value" id="loadedCount">0</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Drawn Segments:</span>
                        <span class="stat-value" id="drawnCount">0</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Total Length:</span>
                        <span class="stat-value" id="totalLength">0 km</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Max Length:</span>
                        <span class="stat-value" id="maxLength">{max_length:.2f}m</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Min Length (roads > 10m):</span>
                        <span class="stat-value" id="minLength">{min_length:.2f}m</span>
                    </div>
                </div>
                
                <div class="road-info" id="roadInfo">
                    <h4>📍 Complete Segment Information</h4>
                    <div class="street-code-highlight" id="streetCodeDisplay">Street Code</div>
                    <div id="roadDetails"></div>
                </div>
            </div>
            
            <!-- Search View -->
            <div id="searchView" class="hidden">
                <div class="info-card search-only-card">
                    <h4>🔍 Search Options</h4>
                    
                    <div class="search-section">
                        <h5>🏷️ Search by Street Name</h5>
                        <input type="text" id="streetNameInput" class="search-box-compact" placeholder="Enter street name (e.g., 'Avenida Independencia')">
                        <button class="btn btn-search" onclick="searchByStreetName()">🔍 Search by Name</button>
                        <div class="search-result-info" id="streetNameResult" style="display: none;"></div>
                    </div>
                    
                    <div class="search-section">
                        <h5>🔢 Search by Street Code</h5>
                        <div class="code-input-container">
                            <select id="municipalitySelect" class="dropdown-small">
                                <option value="">DNX</option>
                                <option value="DNX">DNX</option>
                                <option value="SDO">SDO</option>
                                <option value="SDE">SDE</option>
                                <option value="SDN">SDN</option>
                            </select>
                            <span class="hyphen">-</span>
                            <input type="text" id="streetCodeInput" class="dropdown-medium" placeholder="000001" maxlength="6">
                        </div>
                        <button class="btn btn-search" onclick="searchByStreetCode()">🔍 Search by Code</button>
                        <div class="search-result-info" id="streetCodeResult" style="display: none;"></div>
                    </div>
                    
                    <button class="btn btn-clear" onclick="clearSearch()">🗑️ Clear Search</button>
                    <button class="btn" onclick="exportSelectedData()">📥 Export Selected</button>
                </div>
                
                <div class="road-info" id="searchRoadInfo">
                    <h4>📍 Complete Segment Information</h4>
                    <div class="street-code-highlight" id="searchStreetCodeDisplay">Street Code</div>
                    <div id="searchRoadDetails"></div>
                </div>
            </div>
            
            <!-- Intervention View -->
            <div id="interventionView" class="hidden">
                <div class="info-card">
                    <h3>🛠️ Intervention</h3>
                    <p>Intervention functionality will be implemented here.</p>
                </div>
            </div>
            
            <!-- To be defined View -->
            <div id="toBeDefinedView" class="hidden">
                <div class="info-card">
                    <h3>❓ To be defined</h3>
                    <p>This functionality is yet to be defined.</p>
                </div>
            </div>
            
            <div class="loading" id="loading">
                <p>Loading all {len(segments):,} segments...</p>
                <p>Please wait...</p>
            </div>
        </div>
        
        <div id="map"></div>
    </div>
    
    <script>
        console.log('🚀 Initializing Dynamic Search Interface');
        
        // Initialize map centered on Santo Domingo
        const map = L.map('map').setView([{center_lat}, {center_lon}], 13);
        
        console.log('🗺️ Map initialized at Santo Domingo center:', [{center_lat}, {center_lon}]);
        
        // Define tile layers including Google Maps
        const osmTileLayer = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            attribution: '© OpenStreetMap contributors',
            maxZoom: 19
        }});
        
        const cartoDBTileLayer = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/light_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
            attribution: '© OpenStreetMap contributors, © CARTO',
            maxZoom: 19,
            subdomains: 'abcd'
        }});
        
        const esriTileLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
            attribution: 'Tiles © Esri',
            maxZoom: 19
        }});
        
        const satelliteTileLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
            attribution: 'Tiles © Esri',
            maxZoom: 19
        }});
        
        // Google Maps layers
        const googleRoadsTileLayer = L.tileLayer('https://mt1.google.com/vt/lyrs=m&x={{x}}&y={{y}}&z={{z}}', {{
            attribution: '© Google',
            maxZoom: 20,
            subdomains: '1234'
        }});
        
        const googleSatelliteTileLayer = L.tileLayer('https://mt1.google.com/vt/lyrs=s&x={{x}}&y={{y}}&z={{z}}', {{
            attribution: '© Google',
            maxZoom: 20,
            subdomains: '1234'
        }});
        
        const googleHybridTileLayer = L.tileLayer('https://mt1.google.com/vt/lyrs=y&x={{x}}&y={{y}}&z={{z}}', {{
            attribution: '© Google',
            maxZoom: 20,
            subdomains: '1234'
        }});
        
        // Stamen layers
        const stamenTerrainTileLayer = L.tileLayer('https://stamen-tiles.a.ssl.fastly.net/terrain/{{z}}/{{x}}/{{y}}.jpg', {{
            attribution: 'Map tiles by Stamen Design, CC BY 3.0',
            maxZoom: 18
        }});
        
        const stamenTonerTileLayer = L.tileLayer('https://stamen-tiles.a.ssl.fastly.net/toner/{{z}}/{{x}}/{{y}}.png', {{
            attribution: 'Map tiles by Stamen Design, CC BY 3.0',
            maxZoom: 20
        }});
        
        // Create base layer group with all available layers
        const baseMaps = {{
            "OpenStreetMap": osmTileLayer,
            "CartoDB Light": cartoDBTileLayer,
            "Esri Streets": esriTileLayer,
            "Esri Satellite": satelliteTileLayer,
            "Google Roads": googleRoadsTileLayer,
            "Google Satellite": googleSatelliteTileLayer,
            "Google Hybrid": googleHybridTileLayer,
            "Stamen Terrain": stamenTerrainTileLayer,
            "Stamen Toner": stamenTonerTileLayer
        }};
        
        // Add layer control
        L.control.layers(baseMaps).addTo(map);
        
        // Start with OSM tiles
        osmTileLayer.addTo(map);
        
        // Variables
        let allSegments = [];
        let selectedSegment = null;
        let segmentLayer = L.layerGroup().addTo(map);
        let drawnCount = 0;
        let highlightedSegments = []; // For street name search results
        
        // Menu functions
        function showHome() {{
            // Update active menu item
            document.querySelectorAll('.menu-strip a').forEach(a => a.classList.remove('active'));
            document.getElementById('homeBtn').classList.add('active');
            
            // Show home view, hide others
            document.getElementById('homeView').classList.remove('hidden');
            document.getElementById('searchView').classList.add('hidden');
            document.getElementById('interventionView').classList.add('hidden');
            document.getElementById('toBeDefinedView').classList.add('hidden');
            
            console.log('🏠 Showing Home view');
        }}
        
        function showSearch() {{
            // Update active menu item
            document.querySelectorAll('.menu-strip a').forEach(a => a.classList.remove('active'));
            document.getElementById('searchBtn').classList.add('active');
            
            // Show search view, hide others
            document.getElementById('homeView').classList.add('hidden');
            document.getElementById('searchView').classList.remove('hidden');
            document.getElementById('interventionView').classList.add('hidden');
            document.getElementById('toBeDefinedView').classList.add('hidden');
            
            console.log('🔍 Showing Search view');
        }}
        
        function showIntervention() {{
            // Update active menu item
            document.querySelectorAll('.menu-strip a').forEach(a => a.classList.remove('active'));
            document.getElementById('interventionBtn').classList.add('active');
            
            // Show intervention view, hide others
            document.getElementById('homeView').classList.add('hidden');
            document.getElementById('searchView').classList.add('hidden');
            document.getElementById('interventionView').classList.remove('hidden');
            document.getElementById('toBeDefinedView').classList.add('hidden');
            
            console.log('🛠️ Showing Intervention view');
        }}
        
        function showToBeDefined() {{
            // Update active menu item
            document.querySelectorAll('.menu-strip a').forEach(a => a.classList.remove('active'));
            document.getElementById('toBeDefinedBtn').classList.add('active');
            
            // Show to be defined view, hide others
            document.getElementById('homeView').classList.add('hidden');
            document.getElementById('searchView').classList.add('hidden');
            document.getElementById('interventionView').classList.add('hidden');
            document.getElementById('toBeDefinedView').classList.remove('hidden');
            
            console.log('❓ Showing To be defined view');
        }}
        
        // Load and display ALL segments
        async function loadAllSegments() {{
            try {{
                console.log('🔄 Loading all segments...');
                document.getElementById('status').textContent = 'Loading segments data...';
                
                const response = await fetch('{self.data_file}');
                allSegments = await response.json();
                
                console.log(`✅ Loaded ${{allSegments.length.toLocaleString()}} segments`);
                document.getElementById('status').textContent = 'Drawing all segments with correct coordinates...';
                
                // Draw ALL segments with correct coordinates
                drawAllSegments();
                
                document.getElementById('status').textContent = `✅ Complete - All ${{allSegments.length.toLocaleString()}} segments drawn!`;
                document.getElementById('loadedCount').textContent = allSegments.length.toLocaleString();
                document.getElementById('drawnCount').textContent = drawnCount.toLocaleString();
                
                // Calculate total length
                const totalLength = allSegments.reduce((sum, segment) => sum + segment.length_m, 0);
                document.getElementById('totalLength').textContent = `${{(totalLength / 1000).toFixed(1)}} km`;
                
                document.getElementById('loading').classList.add('hidden');
                
                console.log(`🗺️ Successfully displayed ALL ${{allSegments.length.toLocaleString()}} segments with correct coordinates!`);
                
            }} catch (error) {{
                console.error('❌ Error loading segments:', error);
                document.getElementById('status').textContent = 'Error loading segments';
            }}
        }}
        
        // Draw all segments with correct coordinates (swap lat/lon)
        function drawAllSegments() {{
            console.log(`🎨 Drawing ALL ${{allSegments.length.toLocaleString()}} segments with correct coordinates...`);
            
            segmentLayer.clearLayers();
            drawnCount = 0;
            
            allSegments.forEach((segment, index) => {{
                const coords = segment.coords;
                
                if (!coords || coords.length < 2) return;
                
                // FIX: Convert [lon, lat] to [lat, lon] for Leaflet
                const fixedCoords = coords.map(coord => [coord[1], coord[0]]);
                
                // Color based on road class
                let color = '#2c5282'; // Default blue
                let weight = 3;
                
                // Check if segment is highlighted (street name search)
                if (highlightedSegments.includes(segment.id)) {{
                    color = '#800080'; // Purple for highlighted segments
                    weight = 5;
                }} else if (segment.fclass) {{
                    const fclass = segment.fclass.toLowerCase();
                    if (fclass.includes('motorway')) {{ color = '#e41a1c'; weight = 5; }}
                    else if (fclass.includes('trunk')) {{ color = '#377eb8'; weight = 4; }}
                    else if (fclass.includes('primary')) {{ color = '#4daf4a'; weight = 4; }}
                    else if (fclass.includes('secondary')) {{ color = '#984ea3'; weight = 3; }}
                    else if (fclass.includes('tertiary')) {{ color = '#ff7f00'; weight = 3; }}
                    else if (fclass.includes('residential')) {{ color = '#ffff33'; weight = 2; }}
                    else if (fclass.includes('service')) {{ color = '#a65628'; weight = 2; }}
                }}
                
                // Highlight selected segment
                if (selectedSegment === segment.id) {{
                    color = '#ff0000'; // Bright red for selection
                    weight = 8;
                }}
                
                const polyline = L.polyline(fixedCoords, {{
                    color: color,
                    weight: weight,
                    opacity: 0.8,
                    lineCap: 'round',
                    lineJoin: 'round'
                }});
                
                // Add click event
                polyline.on('click', function(e) {{
                    selectRoad(segment, e.latlng);
                }});
                
                // Add hover effects
                polyline.on('mouseover', function(e) {{
                    if (selectedSegment !== segment.id) {{
                        polyline.setStyle({{color: '#ff00ff', weight: weight + 2, opacity: 1.0}});
                    }}
                }});
                
                polyline.on('mouseout', function(e) {{
                    if (selectedSegment !== segment.id) {{
                        polyline.setStyle({{color: color, weight: weight, opacity: 0.8}});
                    }}
                }});
                
                segmentLayer.addLayer(polyline);
                drawnCount++;
                
                // Update debug info every 10000 segments
                if (drawnCount % 10000 === 0) {{
                    console.log(`Drawn ${{drawnCount.toLocaleString()}} segments so far...`);
                }}
            }});
            
            console.log(`🗺️ Drew ${{drawnCount.toLocaleString()}} segments with correct coordinates`);
            
            // Fit bounds to show all segments
            const bounds = [[{min_lat}, {min_lon}], [{max_lat}, {max_lon}]];
            map.fitBounds(bounds);
        }}
        
        // Search by street name
        function searchByStreetName() {{
            const streetName = document.getElementById('streetNameInput').value.trim();
            if (!streetName) {{
                alert('Please enter a street name to search');
                return;
            }}
            
            if (allSegments.length === 0) {{
                alert('Segments not loaded yet. Please wait...');
                return;
            }}
            
            // Clear previous highlights
            highlightedSegments = [];
            
            // Search for segments with matching street name
            const matchingSegments = allSegments.filter(segment => {{
                const name = (segment.name || '').toLowerCase();
                return name.includes(streetName.toLowerCase());
            }});
            
            if (matchingSegments.length > 0) {{
                // Highlight matching segments
                highlightedSegments = matchingSegments.map(segment => segment.id);
                
                // Redraw segments with highlights
                drawAllSegments();
                
                // Show result info
                const resultDiv = document.getElementById('streetNameResult');
                resultDiv.innerHTML = `Found ${{matchingSegments.length}} segments with street name containing "${{streetName}}"`;
                resultDiv.style.display = 'block';
                
                // Fit bounds to show highlighted segments with very close zoom
                if (matchingSegments.length > 0) {{
                    // For multiple segments, show a focused area
                    if (matchingSegments.length > 1) {{
                        // Calculate bounds of all matching segments
                        const bounds = L.latLngBounds();
                        matchingSegments.forEach(segment => {{
                            const fixedCoords = segment.coords.map(coord => [coord[1], coord[0]]);
                            fixedCoords.forEach(coord => bounds.extend(coord));
                        }});
                        
                        // Zoom to a much closer level
                        map.fitBounds(bounds, {{padding: [10, 10]}});
                        
                        // Then zoom in even closer after a short delay
                        setTimeout(() => {{
                            const center = bounds.getCenter();
                            map.setView(center, 19);
                        }}, 300);
                    }} else {{
                        // Single segment - zoom in very close
                        const segment = matchingSegments[0];
                        const centerLat = (segment.start_lat + segment.end_lat) / 2;
                        const centerLon = (segment.start_lon + segment.end_lon) / 2;
                        map.setView([centerLat, centerLon], 20);
                    }}
                }}
                
                console.log(`🔍 Found ${{matchingSegments.length}} segments with street name: ${{streetName}}`);
            }} else {{
                const resultDiv = document.getElementById('streetNameResult');
                resultDiv.innerHTML = `No segments found with street name containing "${{streetName}}"`;
                resultDiv.style.display = 'block';
                alert(`No segments found with street name containing "${{streetName}}"`);
            }}
        }}
        
        // Search by street code
        function searchByStreetCode() {{
            const municipality = document.getElementById('municipalitySelect').value || 'DNX';
            const streetCode = document.getElementById('streetCodeInput').value.trim();
            
            if (!streetCode) {{
                alert('Please enter 6-digit street code');
                return;
            }}
            
            if (allSegments.length === 0) {{
                alert('Segments not loaded yet. Please wait...');
                return;
            }}
            
            // Construct full street code
            const fullStreetCode = `${{municipality}}-${{streetCode.padStart(6, '0')}}`;
            
            // Clear previous highlights
            highlightedSegments = [];
            
            // Search for segment with matching street code
            const foundSegment = allSegments.find(segment => {{
                return segment.street_code === fullStreetCode;
            }});
            
            if (foundSegment) {{
                // Select the found segment
                selectRoad(foundSegment, null);
                
                // Show result info
                const resultDiv = document.getElementById('streetCodeResult');
                resultDiv.innerHTML = `Found segment with street code: ${{fullStreetCode}}`;
                resultDiv.style.display = 'block';
                
                console.log(`🔍 Found segment with street code: ${{fullStreetCode}}`);
            }} else {{
                const resultDiv = document.getElementById('streetCodeResult');
                resultDiv.innerHTML = `No segment found with street code: ${{fullStreetCode}}`;
                resultDiv.style.display = 'block';
                alert(`No segment found with street code: ${{fullStreetCode}}`);
            }}
        }}
        
        // Clear search results
        function clearSearch() {{
            highlightedSegments = [];
            selectedSegment = null;
            
            // Clear input fields
            document.getElementById('streetNameInput').value = '';
            document.getElementById('municipalitySelect').value = '';
            document.getElementById('streetCodeInput').value = '';
            
            // Hide result info
            document.getElementById('streetNameResult').style.display = 'none';
            document.getElementById('streetCodeResult').style.display = 'none';
            
            // Hide road info
            document.getElementById('searchRoadInfo').style.display = 'none';
            
            // Redraw segments without highlights
            drawAllSegments();
            
            console.log('🗑️ Cleared search results');
        }}
        
        // Select road and show complete information
        function selectRoad(segment, latlng) {{
            selectedSegment = segment.id;
            
            // Redraw to show selection
            drawAllSegments();
            
            // Show road info in appropriate view
            const currentView = document.querySelector('[id$="View"]:not(.hidden)').id;
            
            if (currentView === 'searchView') {{
                // Show in search view
                const roadInfo = document.getElementById('searchRoadInfo');
                const roadDetails = document.getElementById('searchRoadDetails');
                const streetCodeDisplay = document.getElementById('searchStreetCodeDisplay');
                
                const streetCode = segment.street_code || 'N/A';
                streetCodeDisplay.textContent = streetCode;
                
                roadDetails.innerHTML = `
                    <div class="road-detail">
                        <span class="road-label">Segment ID:</span>
                        <span class="road-value">${{segment.id}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">OSM ID:</span>
                        <span class="road-value">${{segment.osm_id || 'N/A'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Street Name:</span>
                        <span class="road-value">${{segment.name || 'Unnamed Street'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Road Class:</span>
                        <span class="road-value">${{segment.fclass || 'Unknown'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">One Way:</span>
                        <span class="road-value">${{segment.oneway || 'Unknown'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Max Speed:</span>
                        <span class="road-value">${{segment.maxspeed || 'N/A'}} km/h</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Length:</span>
                        <span class="road-value">${{segment.length_m.toFixed(2)}}m</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Municipality:</span>
                        <span class="road-value">${{segment.municipality || 'DNX'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Bridge:</span>
                        <span class="road-value">${{segment.bridge || 'No'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Tunnel:</span>
                        <span class="road-value">${{segment.tunnel || 'No'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Layer:</span>
                        <span class="road-value">${{segment.layer || '0'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Start Latitude:</span>
                        <span class="road-value">${{segment.start_lat.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Start Longitude:</span>
                        <span class="road-value">${{segment.start_lon.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">End Latitude:</span>
                        <span class="road-value">${{segment.end_lat.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">End Longitude:</span>
                        <span class="road-value">${{segment.end_lon.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Coordinate Points:</span>
                        <span class="road-value">${{segment.points}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Shape Length:</span>
                        <span class="road-value">${{segment.shape_leng || 'N/A'}}</span>
                    </div>
                `;
                
                roadInfo.style.display = 'block';
            }} else {{
                // Show in home view
                const roadInfo = document.getElementById('roadInfo');
                const roadDetails = document.getElementById('roadDetails');
                const streetCodeDisplay = document.getElementById('streetCodeDisplay');
                
                const streetCode = segment.street_code || 'N/A';
                streetCodeDisplay.textContent = streetCode;
                
                roadDetails.innerHTML = `
                    <div class="road-detail">
                        <span class="road-label">Segment ID:</span>
                        <span class="road-value">${{segment.id}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">OSM ID:</span>
                        <span class="road-value">${{segment.osm_id || 'N/A'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Street Name:</span>
                        <span class="road-value">${{segment.name || 'Unnamed Street'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Road Class:</span>
                        <span class="road-value">${{segment.fclass || 'Unknown'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">One Way:</span>
                        <span class="road-value">${{segment.oneway || 'Unknown'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Max Speed:</span>
                        <span class="road-value">${{segment.maxspeed || 'N/A'}} km/h</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Length:</span>
                        <span class="road-value">${{segment.length_m.toFixed(2)}}m</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Municipality:</span>
                        <span class="road-value">${{segment.municipality || 'DNX'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Bridge:</span>
                        <span class="road-value">${{segment.bridge || 'No'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Tunnel:</span>
                        <span class="road-value">${{segment.tunnel || 'No'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Layer:</span>
                        <span class="road-value">${{segment.layer || '0'}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Start Latitude:</span>
                        <span class="road-value">${{segment.start_lat.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Start Longitude:</span>
                        <span class="road-value">${{segment.start_lon.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">End Latitude:</span>
                        <span class="road-value">${{segment.end_lat.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">End Longitude:</span>
                        <span class="road-value">${{segment.end_lon.toFixed(6)}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Coordinate Points:</span>
                        <span class="road-value">${{segment.points}}</span>
                    </div>
                    <div class="road-detail">
                        <span class="road-label">Shape Length:</span>
                        <span class="road-value">${{segment.shape_leng || 'N/A'}}</span>
                    </div>
                `;
                
                roadInfo.style.display = 'block';
            }}
            
            // Pan to segment with very close zoom-in
            const coords = segment.coords;
            const fixedCoords = coords.map(coord => [coord[1], coord[0]]);
            const segmentBounds = L.latLngBounds(fixedCoords);
            
            // Calculate center point of the segment
            const centerLat = (segment.start_lat + segment.end_lat) / 2;
            const centerLon = (segment.start_lon + segment.end_lon) / 2;
            
            // Set a very close zoom level (20) and center on the segment
            map.setView([centerLat, centerLon], 20);
            
            // Also fit bounds with minimal padding for optimal view
            setTimeout(() => {{
                map.fitBounds(segmentBounds, {{padding: [5, 5]}});
            }}, 100);
            
            console.log('📍 Selected road:', segment);
        }}
        
        // Export selected data
        function exportSelectedData() {{
            if (!selectedSegment) {{
                alert('Please select a segment first by clicking on it');
                return;
            }}
            
            const segment = allSegments.find(s => s.id === selectedSegment);
            if (!segment) {{
                alert('Selected segment not found');
                return;
            }}
            
            // Create CSV content
            const csvContent = [
                'Field,Value',
                `Street Code,${{segment.street_code}}`,
                `OSM ID,${{segment.osm_id || 'N/A'}}`,
                `Segment ID,${{segment.id}}`,
                `Name,${{segment.name || 'Unnamed Street'}}`,
                `Road Class,${{segment.fclass || 'Unknown'}}`,
                `One Way,${{segment.oneway || 'Unknown'}}`,
                `Max Speed,${{segment.maxspeed || 'N/A'}} km/h`,
                `Length,${{segment.length_m.toFixed(2)}}m`,
                `Municipality,${{segment.municipality || 'DNX'}}`,
                `Bridge,${{segment.bridge || 'No'}}`,
                `Tunnel,${{segment.tunnel || 'No'}}`,
                `Layer,${{segment.layer || '0'}}`,
                `Start Latitude,${{segment.start_lat.toFixed(6)}}`,
                `Start Longitude,${{segment.start_lon.toFixed(6)}}`,
                `End Latitude,${{segment.end_lat.toFixed(6)}}`,
                `End Longitude,${{segment.end_lon.toFixed(6)}}`,
                `Coordinate Points,${{segment.points}}`,
                `Shape Length,${{segment.shape_leng || 'N/A'}}`
            ].join('\\n');
            
            // Download CSV
            const blob = new Blob([csvContent], {{ type: 'text/csv' }});
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `segment_${{segment.street_code.replace('-', '_')}}_data.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            console.log('📥 Exported segment data:', segment);
        }}
        
        // Allow Enter key to search
        document.getElementById('streetNameInput').addEventListener('keypress', function(e) {{
            if (e.key === 'Enter') {{
                searchByStreetName();
            }}
        }});
        
        document.getElementById('streetCodeInput').addEventListener('keypress', function(e) {{
            if (e.key === 'Enter') {{
                searchByStreetCode();
            }}
        }});
        
        // Load all segments when page loads
        loadAllSegments();
        
        console.log('🚀 Dynamic Search Interface initialized');
        console.log('📍 All segments will be displayed with dynamic menu functionality!');
    </script>
</body>
</html>"""
        
        with open(self.output_html, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"   ✅ Dynamic search interface saved: {self.output_html}")

    def run(self):
        """Run the dynamic search interface creation"""
        print("🚀 Creating Dynamic Search Interface")
        print("=" * 50)
        
        # Load existing segments data
        segments = self.load_existing_data()
        
        if segments:
            # Create interface
            self.create_dynamic_search_interface(segments)
            
            print(f"\n🎉 DYNAMIC SEARCH INTERFACE CREATED!")
            print("=" * 45)
            print(f"   📊 Segments: {len(segments):,}")
            print(f"   📁 Interface: {self.output_html}")
            print(f"   💾 Data file: {self.data_file}")
            print(f"   🗺️  Ready to view!")
            print(f"   🌐 URL: http://localhost:8099/{self.output_html}")
            print(f"   📋 Dynamic Features:")
            print(f"      ✅ Gray menu background")
            print(f"      ✅ Home button added")
            print(f"      ✅ Search menu shows only search box (dark blue)")
            print(f"      ✅ Search box removed from main window")
            print(f"      ✅ Road information displayed below when identified")
            print(f"      ✅ Menu-driven view switching")
            print(f"      ✅ All {len(segments):,} segments with correct coordinates")
        else:
            print("\n❌ FAILED TO CREATE DYNAMIC SEARCH INTERFACE")


def main():
    """Run the dynamic search interface creator"""
    creator = DynamicSearchInterfaceCreator()
    creator.run()


if __name__ == "__main__":
    main()

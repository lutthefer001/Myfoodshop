// Map Initialization
let map = L.map('map', {
    zoomControl: false, // Custom position below
    attributionControl: false
}).setView([41.2995, 69.2401], 13); // Center of Tashkent

// Dark Mode Map Layer (using Stadia Maps or CartoDB Dark Matter)
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    maxZoom: 19
}).addTo(map);

L.control.zoom({ position: 'bottomright' }).addTo(map);

let busMarkers = {};
let currentPath = null;

// Function to update bus markers
async function updateBuses() {
    try {
        const response = await fetch('/api/buses');
        const buses = await response.json();

        buses.forEach(bus => {
            const busId = bus.plate_number;
            const pos = [bus.lat, bus.lng];

            if (busMarkers[busId]) {
                // Update position with a smooth move
                busMarkers[busId].setLatLng(pos);
            } else {
                // Create new marker
                const icon = L.divIcon({
                    className: 'bus-marker-container',
                    html: `<div class="bus-marker"><i class="fas fa-bus"></i></div>`,
                    iconSize: [36, 36],
                    iconAnchor: [18, 18]
                });

                const marker = L.marker(pos, { icon: icon }).addTo(map);
                marker.bindPopup(`<b>Avtobus: ${bus.bus_number}</b><br>Plate: ${bus.plate_number}<br>Route: ${bus.route_number}`);
                busMarkers[busId] = marker;
            }
        });
    } catch (error) {
        console.error("Xatolik: Avtobuslar yuklanmadi", error);
    }
}

// Function to highlight a route
async function showRoute(routeId) {
    try {
        const response = await fetch(`/api/route/${routeId}`);
        const data = await response.json();

        if (currentPath) map.removeLayer(currentPath);

        const stopsPos = data.stops.map(s => [s.lat, s.lng]);
        currentPath = L.polyline(stopsPos, {
            color: '#FDBB2D',
            weight: 5,
            opacity: 0.8,
            dashArray: '10, 10',
            lineJoin: 'round'
        }).addTo(map);

        map.fitBounds(currentPath.getBounds(), { padding: [50, 50] });

        // Add markers for stops
        data.stops.forEach(stop => {
            L.circleMarker([stop.lat, stop.lng], {
                radius: 6,
                fillColor: "#fff",
                color: "#FDBB2D",
                weight: 2,
                opacity: 1,
                fillOpacity: 1
            }).addTo(map).bindPopup(stop.name);
        });

    } catch (error) {
        console.error("Xatolik: Yo'nalish yuklanmadi", error);
    }
}

// Initial fetch and set interval
updateBuses();
setInterval(updateBuses, 3000); // 3 seconds live update

// Export for window
window.showRoute = showRoute;

// nearby_jobs.js
// Get user's location, reverse-geocode to a city using Nominatim (OpenStreetMap),
// then highlight job cards whose `data-location` contains the city name.

document.addEventListener('DOMContentLoaded', () => {
  if (!('geolocation' in navigator)) return;

  // Try to get permission non-interruptively
  navigator.geolocation.getCurrentPosition(async (pos) => {
    try {
      const lat = pos.coords.latitude;
      const lon = pos.coords.longitude;

      // Reverse geocode using Nominatim (no API key). Note: observe usage limits.
      const url = `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}`;
      const res = await fetch(url, { headers: { 'Accept': 'application/json' } });
      if (!res.ok) return;
      const data = await res.json();

      // Nominatim returns address with city/town/village/state etc.
      const address = data.address || {};
      const city = (address.city || address.town || address.village || address.county || '').toLowerCase();
      if (!city) return;

      // Find job cards and highlight those that mention the city in data-location
      const cards = document.querySelectorAll('.job-card[data-location]');
      let matched = 0;
      cards.forEach(card => {
        const loc = (card.getAttribute('data-location') || '').toLowerCase();
        if (loc.includes(city)) {
          card.classList.add('nearby-job');
          matched += 1;
        }
      });

      // If matches found, optionally scroll the first into view and add a small notice
      if (matched > 0) {
        const info = document.createElement('div');
        info.className = 'alert alert-info mt-3';
        info.textContent = `Showing ${matched} job(s) near ${city.replace(/\b\w/g, c => c.toUpperCase())}.`;
        const container = document.querySelector('.container');
        if (container) container.insertBefore(info, container.firstChild.nextSibling);
      }
    } catch (err) {
      // fail silently
      console.warn('Nearby jobs: reverse geocode failed', err);
    }
  }, (err) => {
    // user denied or error — do nothing
    // console.log('Geolocation error', err);
  }, { maximumAge: 60 * 1000, timeout: 5000 });
});

// Handle Nearby button: redirect to server with lat/lon to enable server-side filtering
document.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('nearby-btn');
  if (!btn || !('geolocation' in navigator)) return;
  btn.addEventListener('click', () => {
    btn.disabled = true;
    btn.textContent = 'Locating...';
    navigator.geolocation.getCurrentPosition((pos) => {
      const lat = pos.coords.latitude;
      const lon = pos.coords.longitude;
      const radius = 50; // default km
      const params = new URLSearchParams(window.location.search);
      params.set('nearby', '1');
      params.set('lat', lat);
      params.set('lon', lon);
      params.set('radius', radius);
      // preserve pagination reset
      params.delete('page');
      window.location.search = params.toString();
    }, (err) => {
      btn.disabled = false;
      btn.textContent = 'Nearby';
      alert('Unable to get your location');
    }, { timeout: 8000 });
  });
});

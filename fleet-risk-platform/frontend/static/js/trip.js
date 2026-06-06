let tripStarted = false;
let riskData = [];
let baselineData = []; // To show the "Driver vs Self" AI logic
let labels = [];

// 1. Initialize the Live Risk Chart
const ctx = document.getElementById('liveRiskChart').getContext('2d');
const chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: labels,
        datasets: [
            {
                label: 'Current Trip Risk (%)',
                data: riskData,
                borderColor: '#e74c3c',
                backgroundColor: 'rgba(231, 76, 60, 0.2)',
                fill: true,
                tension: 0.3
            },
            {
                label: 'Driver Baseline (Personal Avg)',
                data: baselineData,
                borderColor: '#3498db',
                borderDash: [5, 5], // Dotted line for baseline
                fill: false,
                pointRadius: 0
            }
        ]
    },
    options: {
        responsive: true,
        scales: { y: { beginAtZero: true, max: 100 } },
        animation: { duration: 500 }
    }
});

// 2. Motion Sensor Permission & Logic (For Shaking Phone)
function startSensing() {
    if (window.DeviceMotionEvent && typeof DeviceMotionEvent.requestPermission === 'function') {
        DeviceMotionEvent.requestPermission().then(state => {
            if (state === 'granted') window.addEventListener('devicemotion', handleMotion);
        });
    } else {
        window.addEventListener('devicemotion', handleMotion);
    }
}

function handleMotion(event) {
    const acc = event.accelerationIncludingGravity;
    const force = Math.sqrt(acc.x**2 + acc.y**2 + acc.z**2);
    if (force > 25) logEventToServer("Motion Sensor"); // Threshold for violent shake
}

// 3. Game Controls: Manual Sudden Brake/Accel
document.getElementById('accelBtn').onclick = () => logEventToServer("Sudden Acceleration");
document.getElementById('brakeBtn').onclick = () => logEventToServer("Sudden Braking");

async function logEventToServer(type) {
    if (!tripStarted) return;
    const response = await fetch('/api/log_event', { method: 'POST' });
    const data = await response.json();
    document.getElementById('harshEvents').innerText = `Harsh Events: ${data.events}`;
}

// 4. Polling for Live AI Assessment
setInterval(async () => {
    if (tripStarted) {
        const response = await fetch('/api/get_live_risk');
        const data = await response.json();

        // Update UI Text
        document.getElementById('simulatedHours').innerText = `Simulated Hours: ${data.hours}`;
        
        // Update Chart
        const now = new Date().toLocaleTimeString();
        labels.push(now);
        riskData.push(data.current_risk);
        baselineData.push(data.baseline_risk);

        // Keep only last 15 points to keep graph clean
        if (labels.length > 15) {
            labels.shift();
            riskData.shift();
            baselineData.shift();
        }
        chart.update();
    }
}, 2000); // Check every 2 seconds

// 5. Start Trip Logic
document.getElementById('startTripBtn').onclick = async () => {
    const response = await fetch('/api/start_trip', { method: 'POST' });
    if (response.ok) {
        tripStarted = true;
        startSensing();
        document.getElementById('tripStatus').innerText = "Trip Active!";
        document.getElementById('tripStatus').style.backgroundColor = "#d4edda";
    }
};document.getElementById('stopTripBtn').onclick = async () => {
    const response = await fetch('/api/stop_trip', { method: 'POST' });
    if (response.ok) {
        alert("Trip ended normally. Data synced.");
        location.reload(); // Returns to idle state
    }
};

document.getElementById('triggerAccidentBtn').onclick = async () => {
    const response = await fetch('/api/accident', { method: 'POST' });
    const result = await response.json();
    alert("Emergency metadata transmitted to Insurance partners.");
    location.reload(); // Driver is done; they don't see the forensic report
};
// Heart Rate Chart
let heartRateChart = null;
function updateHeartRateChart(workouts) {
    const ctx = document.getElementById('heartRateChart').getContext('2d');

    const labels = workouts.map((w, i) => `Session ${i + 1}`);
    const data = workouts.map(w => w.avg_hr || 0);

    // Color code points based on heart rate zones
    const colors = data.map(hr => {
        if (hr === 0) return 'rgba(100, 116, 139, 0.6)'; // No data - Gray
        if (hr < 100) return 'rgba(16, 185, 129, 0.8)'; // Resting - Green
        if (hr < 140) return 'rgba(245, 158, 11, 0.8)'; // Moderate - Yellow
        return 'rgba(239, 68, 68, 0.8)'; // Intense - Red
    });

    if (heartRateChart) {
        heartRateChart.destroy();
    }

    heartRateChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Heart Rate (BPM)',
                data: data,
                borderColor: 'rgb(239, 68, 68)',
                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                tension: 0.4,
                fill: true,
                pointRadius: 6,
                pointHoverRadius: 8,
                pointBackgroundColor: colors,
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1,
                    callbacks: {
                        label: function (context) {
                            const hr = context.parsed.y;
                            if (hr === 0) return 'No data';
                            let zone = '';
                            if (hr < 100) zone = '🟢 Resting';
                            else if (hr < 140) zone = '🟡 Moderate';
                            else zone = '🔴 Intense';
                            return `${hr} BPM (${zone})`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 180,
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    ticks: {
                        color: '#b4b4c6',
                        callback: (value) => value + ' BPM'
                    }
                },
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#b4b4c6' }
                }
            }
        }
    });
}

// SpO2 Chart
let spo2Chart = null;
function updateSpO2Chart(workouts) {
    const ctx = document.getElementById('spo2Chart').getContext('2d');

    const labels = workouts.map((w, i) => `Session ${i + 1}`);
    const data = workouts.map(w => w.avg_spo2 || 0);

    // Color code points based on SpO2 zones
    const colors = data.map(spo2 => {
        if (spo2 === 0) return 'rgba(100, 116, 139, 0.6)'; // No data - Gray
        if (spo2 >= 98) return 'rgba(16, 185, 129, 0.8)'; // Excellent - Green
        if (spo2 >= 95) return 'rgba(245, 158, 11, 0.8)'; // Good - Yellow
        return 'rgba(239, 68, 68, 0.8)'; // Low - Red
    });

    if (spo2Chart) {
        spo2Chart.destroy();
    }

    spo2Chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'SpO2 (%)',
                data: data,
                borderColor: 'rgb(56, 189, 248)',
                backgroundColor: 'rgba(56, 189, 248, 0.1)',
                tension: 0.4,
                fill: true,
                pointRadius: 6,
                pointHoverRadius: 8,
                pointBackgroundColor: colors,
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1,
                    callbacks: {
                        label: function (context) {
                            const spo2 = context.parsed.y;
                            if (spo2 === 0) return 'No data';
                            let zone = '';
                            if (spo2 >= 98) zone = '🟢 Excellent';
                            else if (spo2 >= 95) zone = '🟡 Good';
                            else zone = '🔴 Low';
                            return `${spo2}% (${zone})`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    min: 85,
                    max: 100,
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    ticks: {
                        color: '#b4b4c6',
                        callback: (value) => value + '%'
                    }
                },
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#b4b4c6' }
                }
            }
        }
    });
}

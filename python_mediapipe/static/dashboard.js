// Dashboard JavaScript - Real-time Firebase Sync & Charts with Pagination

let db = null;
let unsubscribe = null;
let workoutHistoryChart = null;
let exerciseDistChart = null;

// Pagination state
let allWorkouts = [];  // Store all workouts
let currentPage = 1;
const itemsPerPage = 10;

// Initialize Dashboard
document.addEventListener('DOMContentLoaded', async () => {
    console.log('🚀 Dashboard initializing...');

    // Update connection status
    updateStatus('connecting', 'Connecting...');

    try {
        // Fetch Firebase config from server
        const configResponse = await fetch('/api/firebase_config');
        if (!configResponse.ok) {
            throw new Error('Failed to fetch Firebase config');
        }

        const firebaseConfig = await configResponse.json();
        console.log('✅ Firebase config loaded');

        // Check if config has real values (not dummy)
        if (firebaseConfig.apiKey === 'AIzaSyDummy' || firebaseConfig.error) {
            throw new Error('Firebase web config not set up - using REST API mode');
        }

        // Initialize Firebase
        firebase.initializeApp(firebaseConfig);
        db = firebase.firestore();
        console.log('✅ Firebase initialized');

        updateStatus('connected', 'Firebase Connected');

        // Set up real-time listener
        setupRealtimeListener();

        // Load initial data
        loadDashboardData();

    } catch (error) {
        console.error('⚠️ Firebase not available:', error.message);
        updateStatus('polling', 'Auto-Refresh Mode');

        // Fallback: Load data from REST API
        loadDataFromAPI();

        // Set up polling to auto-refresh every 3 seconds
        setInterval(() => {
            console.log('🔄 Refreshing data...');
            loadDataFromAPI();
        }, 3000);
    }
});

// Update connection status indicator
function updateStatus(status, text) {
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');

    statusDot.className = `status-dot ${status}`;
    statusText.textContent = text;
}

// Setup real-time Firestore listener
function setupRealtimeListener() {
    if (!db) return;

    console.log('📡 Setting up real-time listener...');

    // Listen to workout_history collection
    unsubscribe = db.collection('workout_history')
        .orderBy('timestamp', 'desc')
        .limit(100)  // Increased limit for pagination
        .onSnapshot((snapshot) => {
            console.log('🔄 Data updated from Firestore');

            const workouts = [];
            snapshot.forEach((doc) => {
                const data = doc.data();
                workouts.push({
                    id: doc.id,
                    ...data,
                    date: formatTimestamp(data.timestamp)
                });
            });

            updateDashboard(workouts);
        }, (error) => {
            console.error('❌ Firestore listener error:', error);
            updateStatus('disconnected', 'Connection Lost');
        });
}

// Format Firestore timestamp to DD/MM/YYYY, HH:MM:SS format
function formatTimestamp(timestamp) {
    if (!timestamp) return new Date().toLocaleString();

    let date;
    if (timestamp.toDate) {
        // Firestore Timestamp object
        date = timestamp.toDate();
    } else if (timestamp.seconds) {
        // Timestamp object with seconds
        date = new Date(timestamp.seconds * 1000);
    } else {
        // String or Date
        date = new Date(timestamp);
    }

    // Format as DD/MM/YYYY, HH:MM:SS
    const day = String(date.getDate()).padStart(2, '0');
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const year = date.getFullYear();
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    const seconds = String(date.getSeconds()).padStart(2, '0');

    return `${day}/${month}/${year}, ${hours}:${minutes}:${seconds}`;
}

// Load dashboard data from Firestore
async function loadDashboardData() {
    if (!db) return;

    try {
        const snapshot = await db.collection('workout_history')
            .orderBy('timestamp', 'desc')
            .limit(100)
            .get();

        const workouts = [];
        snapshot.forEach((doc) => {
            const data = doc.data();
            workouts.push({
                id: doc.id,
                ...data,
                date: formatTimestamp(data.timestamp)
            });
        });

        console.log(`✅ Loaded ${workouts.length} workouts from Firestore`);
        updateDashboard(workouts);

    } catch (error) {
        console.error('❌ Error loading data:', error);
        loadDataFromAPI();
    }
}

// Fallback: Load data from REST API
async function loadDataFromAPI() {
    try {
        const response = await fetch('/history');
        const workouts = await response.json();
        console.log(`✅ Loaded ${workouts.length} workouts from API`);
        updateDashboard(workouts);
    } catch (error) {
        console.error('❌ API error:', error);
        document.getElementById('historyTableBody').innerHTML =
            '<tr><td colspan="7" class="loading-cell">Failed to load data</td></tr>';
    }
}

// Update entire dashboard with new data
function updateDashboard(workouts) {
    allWorkouts = workouts;  // Store all workouts
    console.log('=== UPDATE DASHBOARD ===');
    console.log('Total workouts:', workouts.length);
    console.log('First 3 workouts:', workouts.slice(0, 3));
    console.log('Last 10 workouts for charts:', workouts.slice(0, 10));
    updateStats(workouts);
    updateCharts(workouts);
    renderPage();  // Use pagination
}

// Update statistics cards
function updateStats(workouts) {
    const totalWorkouts = workouts.length;
    const totalReps = workouts.reduce((sum, w) => sum + (w.total_reps || 0), 0);

    document.getElementById('totalWorkouts').textContent = totalWorkouts;
    document.getElementById('totalReps').textContent = totalReps.toLocaleString();
}

// Calculate average for a field
function calculateAverage(workouts, field) {
    const values = workouts.map(w => w[field] || 0).filter(v => v > 0);
    if (values.length === 0) return 0;
    return Math.round(values.reduce((sum, v) => sum + v, 0) / values.length);
}

// Format exercise name
function formatExerciseName(exercise) {
    if (!exercise) return 'Unknown';
    return exercise.split('_').map(word =>
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

// Update charts
function updateCharts(workouts) {
    updateWorkoutHistoryChart(workouts.slice(0, 10).reverse());
    updateExerciseDistChart(workouts);
    updateHeartRateChart(workouts.slice(0, 10).reverse());
    updateSpO2Chart(workouts.slice(0, 10).reverse());
}

// Update workout history line chart
function updateWorkoutHistoryChart(workouts) {
    const ctx = document.getElementById('workoutHistoryChart').getContext('2d');

    const labels = workouts.map((w, i) => `Session ${i + 1}`);
    const data = workouts.map(w => w.total_reps || 0);

    if (workoutHistoryChart) {
        workoutHistoryChart.destroy();
    }

    workoutHistoryChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Total Reps',
                data: data,
                borderColor: 'rgb(168, 85, 247)',
                backgroundColor: 'rgba(168, 85, 247, 0.1)',
                tension: 0.4,
                fill: true,
                pointRadius: 5,
                pointHoverRadius: 7,
                pointBackgroundColor: 'rgb(168, 85, 247)',
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: '#b4b4c6'
                    }
                },
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        color: '#b4b4c6'
                    }
                }
            }
        }
    });
}

// Update exercise distribution pie chart
function updateExerciseDistChart(workouts) {
    const ctx = document.getElementById('exerciseDistChart').getContext('2d');

    // Count exercises
    const exerciseCounts = {};
    workouts.forEach(w => {
        const exercise = formatExerciseName(w.exercise);
        exerciseCounts[exercise] = (exerciseCounts[exercise] || 0) + 1;
    });

    const labels = Object.keys(exerciseCounts);
    const data = Object.values(exerciseCounts);

    const colors = [
        'rgba(168, 85, 247, 0.8)',
        'rgba(110, 122, 139, 0.8)',
        'rgba(16, 185, 129, 0.8)',
        'rgba(245, 158, 11, 0.8)',
        'rgba(239, 68, 68, 0.8)'
    ];

    if (exerciseDistChart) {
        exerciseDistChart.destroy();
    }

    exerciseDistChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderColor: '#1a1a2e',
                borderWidth: 3,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#b4b4c6',
                        padding: 15,
                        font: {
                            size: 12,
                            weight: '500'
                        }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1
                }
            }
        }
    });
}

// Update Heart Rate trend chart
let heartRateChart = null;
function updateHeartRateChart(workouts) {
    const ctx = document.getElementById('heartRateChart');
    if (!ctx) return; // Chart element not found

    const labels = workouts.map((w, i) => `Session ${i + 1}`);
    const data = workouts.map(w => w.avg_hr || 0);

    // Color code points based on heart rate zones
    const colors = data.map(hr => {
        if (hr === 0) return 'rgba(100, 116, 139, 0.6)';
        if (hr < 100) return 'rgba(16, 185, 129, 0.8)';
        if (hr < 140) return 'rgba(245, 158, 11, 0.8)';
        return 'rgba(239, 68, 68, 0.8)';
    });

    if (heartRateChart) heartRateChart.destroy();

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
                    callbacks: {
                        label: (context) => {
                            const hr = context.parsed.y;
                            if (hr === 0) return 'No data';
                            const zone = hr < 100 ? '🟢 Resting' : hr < 140 ? '🟡 Moderate' : '🔴 Intense';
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
                    ticks: { color: '#b4b4c6', callback: (v) => v + ' BPM' }
                },
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#b4b4c6' }
                }
            }
        }
    });
}

// Update SpO2 trend chart
let spo2Chart = null;
function updateSpO2Chart(workouts) {
    const ctx = document.getElementById('spo2Chart');
    if (!ctx) return; // Chart element not found

    const labels = workouts.map((w, i) => `Session ${i + 1}`);
    const data = workouts.map(w => w.avg_spo2 || 0);

    // Color code points based on SpO2 zones
    const colors = data.map(spo2 => {
        if (spo2 === 0) return 'rgba(100, 116, 139, 0.6)';
        if (spo2 >= 98) return 'rgba(16, 185, 129, 0.8)';
        if (spo2 >= 95) return 'rgba(245, 158, 11, 0.8)';
        return 'rgba(239, 68, 68, 0.8)';
    });

    if (spo2Chart) spo2Chart.destroy();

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
                    callbacks: {
                        label: (context) => {
                            const spo2 = context.parsed.y;
                            if (spo2 === 0) return 'No data';
                            const zone = spo2 >= 98 ? '🟢 Excellent' : spo2 >= 95 ? '🟡 Good' : '🔴 Low';
                            return `${spo2}% (${zone})`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    ticks: { color: '#b4b4c6', callback: (v) => v + '%' }
                },
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#b4b4c6' }
                }
            }
        }
    });
}

// Pagination Functions
function renderPage() {
    const totalPages = Math.ceil(allWorkouts.length / itemsPerPage);
    const startIndex = (currentPage - 1) * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    const pageWorkouts = allWorkouts.slice(startIndex, endIndex);

    updateHistoryTable(pageWorkouts);
    updatePaginationControls(totalPages);
}

function changePage(direction) {
    const totalPages = Math.ceil(allWorkouts.length / itemsPerPage);
    currentPage += direction;

    // Clamp to valid range
    if (currentPage < 1) currentPage = 1;
    if (currentPage > totalPages) currentPage = totalPages;

    renderPage();
}

function updatePaginationControls(totalPages) {
    const prevBtn = document.getElementById('prevPageBtn');
    const nextBtn = document.getElementById('nextPageBtn');
    const pageInfo = document.getElementById('pageInfo');

    // Update button states
    prevBtn.disabled = currentPage === 1;
    nextBtn.disabled = currentPage === totalPages || totalPages === 0;

    // Update page info
    pageInfo.textContent = totalPages > 0 ? `Page ${currentPage} of ${totalPages}` : 'No data';
}

// Update history table (paginated)
function updateHistoryTable(workouts) {
    const tbody = document.getElementById('historyTableBody');

    if (workouts.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="loading-cell">No workout data available</td></tr>';
        return;
    }

    tbody.innerHTML = workouts.map(workout => `
        <tr>
            <td>${workout.date || '--'}</td>
            <td>${formatExerciseName(workout.exercise)}</td>
            <td>${workout.sets || 0}</td>
            <td>${workout.reps_per_set || 0}</td>
            <td><strong>${workout.total_reps || 0}</strong></td>
            <td>${workout.avg_hr > 0 ? workout.avg_hr + ' bpm' : '--'}</td>
            <td>${workout.avg_spo2 > 0 ? workout.avg_spo2 + '%' : '--'}</td>
        </tr>
    `).join('');
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (unsubscribe) {
        unsubscribe();
    }
});

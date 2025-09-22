// Service Worker for CropAI Mobile PWA

const CACHE_NAME = 'cropai-mobile-v1';
const urlsToCache = [
    '/mobile/',
    '/mobile/index.html',
    '/static/css/style.css',
    '/static/js/main.js',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css',
    'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js'
];

// Install event
self.addEventListener('install', function(event) {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(function(cache) {
                console.log('Opened cache');
                return cache.addAll(urlsToCache);
            })
    );
});

// Fetch event
self.addEventListener('fetch', function(event) {
    event.respondWith(
        caches.match(event.request)
            .then(function(response) {
                // Cache hit - return response
                if (response) {
                    return response;
                }
                
                return fetch(event.request).then(
                    function(response) {
                        // Check if we received a valid response
                        if (!response || response.status !== 200 || response.type !== 'basic') {
                            return response;
                        }
                        
                        // Clone the response
                        var responseToCache = response.clone();
                        
                        caches.open(CACHE_NAME)
                            .then(function(cache) {
                                cache.put(event.request, responseToCache);
                            });
                        
                        return response;
                    }
                );
            })
    );
});

// Activate event
self.addEventListener('activate', function(event) {
    event.waitUntil(
        caches.keys().then(function(cacheNames) {
            return Promise.all(
                cacheNames.map(function(cacheName) {
                    if (cacheName !== CACHE_NAME) {
                        console.log('Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// Background sync for offline predictions
self.addEventListener('sync', function(event) {
    if (event.tag === 'background-sync') {
        event.waitUntil(doBackgroundSync());
    }
});

function doBackgroundSync() {
    // Handle offline predictions when connection is restored
    return new Promise(function(resolve) {
        // Get stored offline predictions
        const offlinePredictions = JSON.parse(localStorage.getItem('offlinePredictions') || '[]');
        
        if (offlinePredictions.length > 0) {
            // Process offline predictions
            offlinePredictions.forEach(function(prediction) {
                fetch('/predict', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(prediction.data)
                })
                .then(function(response) {
                    return response.json();
                })
                .then(function(result) {
                    // Store result for later viewing
                    const results = JSON.parse(localStorage.getItem('offlineResults') || '[]');
                    results.push({
                        timestamp: new Date().toISOString(),
                        data: prediction.data,
                        result: result
                    });
                    localStorage.setItem('offlineResults', JSON.stringify(results));
                })
                .catch(function(error) {
                    console.error('Error processing offline prediction:', error);
                });
            });
            
            // Clear offline predictions
            localStorage.removeItem('offlinePredictions');
        }
        
        resolve();
    });
}

// Push notification handling
self.addEventListener('push', function(event) {
    const options = {
        body: event.data ? event.data.text() : 'New notification from CropAI',
        icon: '/mobile/icons/icon-192x192.png',
        badge: '/mobile/icons/icon-72x72.png',
        vibrate: [100, 50, 100],
        data: {
            dateOfArrival: Date.now(),
            primaryKey: 1
        },
        actions: [
            {
                action: 'explore',
                title: 'View Dashboard',
                icon: '/mobile/icons/icon-96x96.png'
            },
            {
                action: 'close',
                title: 'Close',
                icon: '/mobile/icons/icon-96x96.png'
            }
        ]
    };
    
    event.waitUntil(
        self.registration.showNotification('CropAI Notification', options)
    );
});

// Notification click handling
self.addEventListener('notificationclick', function(event) {
    event.notification.close();
    
    if (event.action === 'explore') {
        event.waitUntil(
            clients.openWindow('/mobile/?tab=dashboard')
        );
    } else if (event.action === 'close') {
        // Just close the notification
    } else {
        // Default action - open the app
        event.waitUntil(
            clients.openWindow('/mobile/')
        );
    }
});

// Message handling for communication with main thread
self.addEventListener('message', function(event) {
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
});

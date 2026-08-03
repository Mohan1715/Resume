// Add any general client-side JavaScript here.
// For now, Bootstrap's JS bundle handles most interactive elements like alerts and modals.

document.addEventListener('DOMContentLoaded', function() {
    // Example: Automatically close flash messages after a few seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bootstrapAlert = new bootstrap.Alert(alert);
            bootstrapAlert.close();
        }, 5000); // Close after 5 seconds
    });
});

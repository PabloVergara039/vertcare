// VetCare - Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    console.log('VetCare System Initialized');
    
    // Auto-hide alerts after 5 seconds
    autoHideAlerts();
    
    // Form validation enhancement
    enhanceFormValidation();
    
    // Smooth scroll for anchor links
    smoothScroll();
    
    // Initialize tooltips if Bootstrap is loaded
    initializeTooltips();
    
    // RUT validation for Chilean format
    setupRutValidation();
});

/**
 * Auto-hide alerts after 5 seconds
 */
function autoHideAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

/**
 * Enhance form validation with real-time feedback
 */
function enhanceFormValidation() {
    const forms = document.querySelectorAll('form[novalidate]');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
        
        // Real-time validation
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                if (this.value.trim() !== '') {
                    this.classList.add('was-validated');
                }
            });
        });
    });
}

/**
 * Smooth scroll for anchor links
 */
function smoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            // Ignorar links con solo "#" o "#" vacío
            if (!href || href === '#' || href.length <= 1) {
                return;
            }
            
            const target = document.querySelector(href);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    if (typeof bootstrap !== 'undefined') {
        const tooltipTriggerList = [].slice.call(
            document.querySelectorAll('[data-bs-toggle="tooltip"]')
        );
        tooltipTriggerList.map(function(tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
}

/**
 * Chilean RUT validation and formatting
 */
function setupRutValidation() {
    const rutInputs = document.querySelectorAll('input[name="rut"], #id_rut');
    
    rutInputs.forEach(input => {
        // Format RUT as user types
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/[^0-9kK]/g, '');
            
            if (value.length > 1) {
                const dv = value.slice(-1);
                const number = value.slice(0, -1);
                
                // Format with thousands separator
                const formatted = number.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
                e.target.value = formatted + '-' + dv;
            } else {
                e.target.value = value;
            }
        });
        
        // Validate RUT on blur
        input.addEventListener('blur', function(e) {
            if (e.target.value) {
                const isValid = validateRut(e.target.value);
                if (!isValid) {
                    e.target.classList.add('is-invalid');
                    showRutError(e.target);
                } else {
                    e.target.classList.remove('is-invalid');
                    e.target.classList.add('is-valid');
                    removeRutError(e.target);
                }
            }
        });
    });
}

/**
 * Validate Chilean RUT
 * @param {string} rut - RUT to validate
 * @returns {boolean} - True if valid
 */
function validateRut(rut) {
    // Remove formatting
    rut = rut.replace(/\./g, '').replace('-', '');
    
    if (rut.length < 2) return false;
    
    const dv = rut.slice(-1).toLowerCase();
    const number = parseInt(rut.slice(0, -1));
    
    if (isNaN(number)) return false;
    
    // Calculate verification digit
    let sum = 0;
    let multiplier = 2;
    
    for (let i = number.toString().length - 1; i >= 0; i--) {
        sum += parseInt(number.toString()[i]) * multiplier;
        multiplier = multiplier === 7 ? 2 : multiplier + 1;
    }
    
    const expectedDv = 11 - (sum % 11);
    let calculatedDv;
    
    if (expectedDv === 11) calculatedDv = '0';
    else if (expectedDv === 10) calculatedDv = 'k';
    else calculatedDv = expectedDv.toString();
    
    return dv === calculatedDv;
}

/**
 * Show RUT validation error
 */
function showRutError(input) {
    const errorDiv = input.parentElement.querySelector('.rut-error');
    if (!errorDiv) {
        const div = document.createElement('div');
        div.className = 'invalid-feedback rut-error';
        div.textContent = 'RUT inválido. Formato: 12345678-9';
        input.parentElement.appendChild(div);
    }
}

/**
 * Remove RUT validation error
 */
function removeRutError(input) {
    const errorDiv = input.parentElement.querySelector('.rut-error');
    if (errorDiv) {
        errorDiv.remove();
    }
}

/**
 * Show loading spinner
 */
function showLoading() {
    const spinner = document.createElement('div');
    spinner.id = 'loading-spinner';
    spinner.className = 'position-fixed top-50 start-50 translate-middle';
    spinner.style.zIndex = '9999';
    spinner.innerHTML = `
        <div class="spinner-border text-primary" role="status">
            <span class="visually-hidden">Cargando...</span>
        </div>
    `;
    document.body.appendChild(spinner);
}

/**
 * Hide loading spinner
 */
function hideLoading() {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) {
        spinner.remove();
    }
}

/**
 * Format phone number
 */
function formatPhone(phone) {
    phone = phone.replace(/\D/g, '');
    if (phone.length === 9) {
        return '+56 ' + phone.substring(0, 1) + ' ' + 
               phone.substring(1, 5) + ' ' + phone.substring(5);
    }
    return phone;
}

/**
 * Confirm action with modal
 */
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Export functions for use in other scripts
window.VetCare = {
    validateRut,
    formatPhone,
    showLoading,
    hideLoading,
    confirmAction
};

console.log('VetCare utilities loaded');

// Vibe Coding - Main JavaScript File

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all animations and interactions
    initScrollAnimations();
    initMobileMenu();
    initSmoothScroll();
    initCardHoverEffects();
    initButtonGlowEffects();
    initFormValidation();
    initLazyLoading();
    initCourseRatings();
    initCourseCards();
});

// Scroll animations
function initScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                
                // Add stagger effect for multiple elements
                const staggerElements = entry.target.querySelectorAll('.stagger-item');
                staggerElements.forEach((el, index) => {
                    setTimeout(() => {
                        el.classList.add('fade-in');
                    }, index * 100);
                });
            }
        });
    }, observerOptions);
    
    // Observe all elements with animation classes
    document.querySelectorAll('.card-hover, .fade-in-on-scroll, .stagger-container').forEach(el => {
        observer.observe(el);
    });
}

// Mobile menu toggle
function initMobileMenu() {
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const mobileMenu = document.getElementById('mobileMenu');
    
    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener('click', function() {
            mobileMenu.classList.toggle('hidden');
            
            // Animate hamburger menu
            const icon = this.querySelector('i');
            if (icon) {
                icon.classList.toggle('fa-bars');
                icon.classList.toggle('fa-times');
            }
        });
        
        // Close menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!mobileMenuBtn.contains(e.target) && !mobileMenu.contains(e.target)) {
                mobileMenu.classList.add('hidden');
                const icon = mobileMenuBtn.querySelector('i');
                if (icon) {
                    icon.classList.add('fa-bars');
                    icon.classList.remove('fa-times');
                }
            }
        });
    }
}

// Smooth scrolling for anchor links
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                const offsetTop = target.offsetTop - 80; // Account for fixed header
                window.scrollTo({
                    top: offsetTop,
                    behavior: 'smooth'
                });
            }
        });
    });
}

// Enhanced card hover effects
function initCardHoverEffects() {
    const cards = document.querySelectorAll('.card-hover');
    
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-8px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
        
        // Add tilt effect on mouse move
        card.addEventListener('mousemove', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            
            const rotateX = (y - centerY) / 10;
            const rotateY = (centerX - x) / 10;
            
            this.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-8px) scale(1.02)`;
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'perspective(1000px) rotateX(0) rotateY(0) translateY(0) scale(1)';
        });
    });
}

// Button glow effects
function initButtonGlowEffects() {
    const buttons = document.querySelectorAll('.btn-glow');
    
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            // Create ripple effect
            const ripple = document.createElement('span');
            ripple.classList.add('ripple');
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
}

// Form validation
function initFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, textarea, select');
        
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            input.addEventListener('input', function() {
                if (this.classList.contains('border-red-500')) {
                    validateField(this);
                }
            });
        });
        
        form.addEventListener('submit', function(e) {
            let isValid = true;
            
            inputs.forEach(input => {
                if (!validateField(input)) {
                    isValid = false;
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                showNotification('Please fill in all required fields correctly.', 'error');
            }
        });
    });
}

// Field validation
function validateField(field) {
    const value = field.value.trim();
    const isRequired = field.hasAttribute('required');
    const type = field.type;
    
    // Remove previous validation classes
    field.classList.remove('border-red-500', 'border-green-500');
    
    if (isRequired && !value) {
        field.classList.add('border-red-500');
        return false;
    }
    
    if (type === 'email' && value && !isValidEmail(value)) {
        field.classList.add('border-red-500');
        return false;
    }
    
    if (value && isRequired) {
        field.classList.add('border-green-500');
    }
    
    return true;
}

// Email validation
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Notification system
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `fixed top-20 right-4 z-50 p-4 rounded-lg shadow-lg transform translate-x-full transition-transform duration-300`;
    
    // Set color based on type
    const colors = {
        success: 'bg-green-600',
        error: 'bg-red-600',
        warning: 'bg-yellow-600',
        info: 'bg-blue-600'
    };
    
    notification.classList.add(colors[type] || colors.info);
    notification.innerHTML = `
        <div class="flex items-center">
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'} mr-3"></i>
            <span>${message}</span>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Slide in
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 5000);
}

// Lazy loading for images
function initLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    
    const imageObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    images.forEach(img => {
        imageObserver.observe(img);
    });
}

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Course emoji fallback function
function get_course_emoji(category) {
    const emojiMap = {
        'programming': '💻',
        'web development': '🌐',
        'data science': '📊',
        'machine learning': '🤖',
        'artificial intelligence': '🧠',
        'mobile development': '📱',
        'game development': '🎮',
        'cybersecurity': '🔒',
        'cloud computing': '☁️',
        'devops': '⚙️',
        'database': '🗄️',
        'ui/ux design': '🎨',
        'blockchain': '⛓️',
        'mathematics': '📐',
        'physics': '⚛️',
        'chemistry': '🧪',
        'biology': '🧬',
        'business': '💼',
        'marketing': '📈',
        'finance': '💰',
        'languages': '🗣️',
        'music': '🎵',
        'art': '🖼️',
        'photography': '📷',
        'writing': '✍️',
        'default': '📚'
    };
    
    const normalizedCategory = category ? category.toLowerCase().trim() : '';
    return emojiMap[normalizedCategory] || emojiMap['default'];
}

// Initialize course rating system
function initCourseRatings() {
    const ratingContainers = document.querySelectorAll('.course-rating');
    
    ratingContainers.forEach(container => {
        const stars = container.querySelectorAll('.star');
        
        stars.forEach((star, index) => {
            star.addEventListener('click', function() {
                const rating = index + 1;
                setRating(container, rating);
            });
            
            star.addEventListener('mouseenter', function() {
                highlightStars(container, index + 1);
            });
        });
        
        container.addEventListener('mouseleave', function() {
            const currentRating = parseInt(container.dataset.rating || '0');
            highlightStars(container, currentRating);
        });
    });
}

// Set rating for a course
function setRating(container, rating) {
    container.dataset.rating = rating;
    highlightStars(container, rating);
    
    // Here you could send the rating to the server
    const courseId = container.closest('.glowing-course-card').dataset.courseId;
    if (courseId) {
        // Send rating to server (implement as needed)
        console.log(`Course ${courseId} rated: ${rating} stars`);
    }
}

// Highlight stars based on rating
function highlightStars(container, rating) {
    const stars = container.querySelectorAll('.star');
    stars.forEach((star, index) => {
        if (index < rating) {
            star.classList.add('active');
            star.classList.remove('empty');
            star.textContent = '★';
        } else {
            star.classList.remove('active');
            star.classList.add('empty');
            star.textContent = '☆';
        }
    });
}

// Initialize course card interactions
function initCourseCards() {
    const courseCards = document.querySelectorAll('.glowing-course-card');
    
    courseCards.forEach(card => {
        // Add click handler for course details
        card.addEventListener('click', function(e) {
            // Don't trigger if clicking on buttons or links
            if (e.target.closest('button') || e.target.closest('a')) {
                return;
            }
            
            const courseId = this.dataset.courseId;
            if (courseId) {
                // Navigate to course details (implement as needed)
                window.location.href = `/course/${courseId}`;
            }
        });
        
        // Handle image loading errors
        const img = card.querySelector('img');
        const emojiFallback = card.querySelector('.emoji-fallback');
        
        if (img && emojiFallback) {
            img.addEventListener('error', function() {
                this.style.display = 'none';
                emojiFallback.style.display = 'block';
            });
            
            img.addEventListener('load', function() {
                emojiFallback.style.display = 'none';
            });
        }
    });
}

// Add CSS for ripple effect
const style = document.createElement('style');
style.textContent = `
    .ripple {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.6);
        transform: scale(0);
        animation: ripple-animation 0.6s ease-out;
        pointer-events: none;
    }
    
    @keyframes ripple-animation {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-in forwards;
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .lazy {
        filter: blur(5px);
        transition: filter 0.3s;
    }
    
    .lazy.loaded {
        filter: blur(0);
    }
`;
document.head.appendChild(style);
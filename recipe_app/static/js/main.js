// Main JavaScript for Recipe App

document.addEventListener('DOMContentLoaded', function() {
    // Initialize any interactive features
    
    // Handle recipe card selection
    const recipeCards = document.querySelectorAll('.recipe-card');
    recipeCards.forEach(card => {
        card.addEventListener('click', function(e) {
            // Toggle checkbox when card is clicked (but not when clicking the checkbox itself)
            if (e.target.type !== 'checkbox') {
                const checkbox = this.querySelector('.recipe-checkbox');
                if (checkbox) {
                    checkbox.checked = !checkbox.checked;
                    // Trigger change event
                    checkbox.dispatchEvent(new Event('change'));
                }
            }
        });
    });
    
    // Form validation
    const recipeForm = document.getElementById('recipe-form');
    if (recipeForm) {
        recipeForm.addEventListener('submit', function(e) {
            const checkedBoxes = document.querySelectorAll('.recipe-checkbox:checked');
            if (checkedBoxes.length === 0) {
                e.preventDefault();
                alert('请至少选择一道菜品！');
                return false;
            }
        });
    }
    
    // Auto-resize textarea
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(textarea => {
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });
    });
});

// Search functionality
function filterRecipes() {
    const input = document.getElementById('search-input');
    if (!input) return;
    
    const filter = input.value.toLowerCase();
    const cards = document.querySelectorAll('.recipe-card');
    
    cards.forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(filter) ? 'block' : 'none';
    });
}


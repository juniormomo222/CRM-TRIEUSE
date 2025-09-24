// ===========================
// CONSTANTES ET CONFIGURATION
// ===========================
const SELECTORS = {
    MOBILE_MENU_BTN: '.mobile-menu-btn',
    NAV_MENU: '.nav-menu',
    FLASH_CLOSE: '.flash-close',
    TABLE_HEADERS: 'th[data-sortable]',
    MODAL_TRIGGERS: '[data-modal-target]',
    MODAL_CLOSES: '.modal-close',
    MODALS: '.modal',
    FORM_INPUTS: '.form-input, .form-select, .form-textarea'
};

const CLASSES = {
    ACTIVE: 'active',
    FOCUSED: 'focused',
    SORTED_ASC: 'sorted-asc',
    SORTED_DESC: 'sorted-desc',
    HIDDEN: 'hidden'
};

const ANIMATION_DURATION = {
    FLASH: 300,
    MODAL: 200
};

// ===========================
// UTILITAIRES
// ===========================
const DomUtils = {
    /**
     * Exécute une fonction si l'élément existe
     */
    safeQuery(selector, callback) {
        const element = document.querySelector(selector);
        if (element && callback) callback(element);
        return element;
    },

    /**
     * Exécute une fonction pour chaque élément d'une NodeList
     */
    forEach(selector, callback) {
        const elements = document.querySelectorAll(selector);
        elements.forEach(callback);
    },

    /**
     * Anime la disparition d'un élément
     */
    fadeOut(element, duration, callback) {
        element.style.transition = `opacity ${duration}ms ease`;
        element.style.opacity = '0';
        setTimeout(() => {
            if (callback) callback();
            element.remove();
        }, duration);
    },

    /**
     * Toggle l'affichage d'un modal avec animation
     */
    toggleModal(modal, show) {
        if (!modal) return;

        modal.style.transition = `opacity ${ANIMATION_DURATION.MODAL}ms ease`;
        
        if (show) {
            modal.style.display = 'flex';
            setTimeout(() => modal.style.opacity = '1', 10);
        } else {
            modal.style.opacity = '0';
            setTimeout(() => modal.style.display = 'none', ANIMATION_DURATION.MODAL);
        }
    }
};

// ===========================
// MENU MOBILE
// ===========================
const MobileMenu = {
    init() {
        DomUtils.safeQuery(SELECTORS.MOBILE_MENU_BTN, (btn) => {
            DomUtils.safeQuery(SELECTORS.NAV_MENU, (menu) => {
                btn.addEventListener('click', () => this.toggleMenu(menu));
            });
        });
    },

    toggleMenu(menu) {
        menu.classList.toggle(CLASSES.ACTIVE);
        
        // Animation smooth
        menu.style.transition = 'transform 0.3s ease, opacity 0.3s ease';
        
        // Ajouter un overlay pour fermer en cliquant à côté
        this.addMenuOverlay(menu);
    },

    addMenuOverlay(menu) {
        if (menu.classList.contains(CLASSES.ACTIVE)) {
            const overlay = document.createElement('div');
            overlay.className = 'menu-overlay';
            overlay.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.5);
                z-index: 998;
            `;
            
            overlay.addEventListener('click', () => this.toggleMenu(menu));
            document.body.appendChild(overlay);
        } else {
            const overlay = document.querySelector('.menu-overlay');
            if (overlay) overlay.remove();
        }
    }
};

// ===========================
// FLASH MESSAGES
// ===========================
const FlashMessages = {
    init() {
        DomUtils.forEach(SELECTORS.FLASH_CLOSE, (btn) => {
            btn.addEventListener('click', (e) => this.closeFlash(e.target));
        });

        // Auto-fermeture après 5 secondes
        this.autoCloseFlashes();
    },

    closeFlash(closeBtn) {
        const flash = closeBtn.closest('.flash-message') || closeBtn.parentElement;
        if (flash) {
            DomUtils.fadeOut(flash, ANIMATION_DURATION.FLASH);
        }
    },

    autoCloseFlashes() {
        DomUtils.forEach('.flash-message', (flash) => {
            setTimeout(() => {
                if (flash.parentElement) {
                    this.closeFlash(flash.querySelector(SELECTORS.FLASH_CLOSE) || flash);
                }
            }, 5000);
        });
    }
};

// ===========================
// TABLE SORTING AMÉLIORÉ
// ===========================
const TableSorter = {
    init() {
        DomUtils.forEach(SELECTORS.TABLE_HEADERS, (header) => {
            header.style.cursor = 'pointer';
            header.title = 'Cliquer pour trier';
            
            header.addEventListener('click', () => this.sortTable(header));
        });
    },

    sortTable(header) {
        const table = header.closest('table');
        const tbody = table.querySelector('tbody');
        const headers = table.querySelectorAll('th');
        
        // Réinitialiser les autres en-têtes
        headers.forEach(h => h.classList.remove(CLASSES.SORTED_ASC, CLASSES.SORTED_DESC));
        
        const columnIndex = Array.from(header.parentElement.children).indexOf(header);
        const rows = Array.from(tbody.querySelectorAll('tr'));
        const isAsc = header.classList.contains(CLASSES.SORTED_ASC);
        const dataType = header.dataset.sortType || 'auto';

        // Animation de tri
        tbody.style.opacity = '0.5';
        
        setTimeout(() => {
            rows.sort((a, b) => this.compareCells(
                a.children[columnIndex], 
                b.children[columnIndex], 
                dataType,
                isAsc
            ));

            if (isAsc) rows.reverse();

            tbody.innerHTML = '';
            rows.forEach(row => tbody.appendChild(row));
            
            header.classList.toggle(CLASSES.SORTED_ASC, !isAsc);
            header.classList.toggle(CLASSES.SORTED_DESC, isAsc);
            
            tbody.style.opacity = '1';
        }, 150);
    },

    compareCells(cellA, cellB, dataType, isAsc) {
        let aText = cellA.textContent.trim();
        let bText = cellB.textContent.trim();
        
        // Utiliser la valeur de data-sort-value si elle existe
        aText = cellA.dataset.sortValue || aText;
        bText = cellB.dataset.sortValue || bText;

        switch (dataType) {
            case 'numeric':
                return (parseFloat(aText) || 0) - (parseFloat(bText) || 0);
            case 'date':
                return new Date(aText) - new Date(bText);
            default:
                return aText.localeCompare(bText, undefined, { numeric: true });
        }
    }
};

// ===========================
// MODALES INTERACTIVES
// ===========================
const ModalManager = {
    init() {
        // Ouvrir les modales
        DomUtils.forEach(SELECTORS.MODAL_TRIGGERS, (trigger) => {
            trigger.addEventListener('click', () => this.openModal(trigger.dataset.modalTarget));
        });

        // Fermer les modales
        DomUtils.forEach(SELECTORS.MODAL_CLOSES, (btn) => {
            btn.addEventListener('click', () => this.closeModal(btn.closest(SELECTORS.MODALS)));
        });

        // Fermer en cliquant à l'extérieur
        document.addEventListener('click', (e) => {
            if (e.target.matches(SELECTORS.MODALS)) {
                this.closeModal(e.target);
            }
        });

        // Fermer avec la touche Échap
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.closeAllModals();
            }
        });
    },

    openModal(modalSelector) {
        const modal = document.querySelector(modalSelector);
        if (modal) {
            DomUtils.toggleModal(modal, true);
            modal.setAttribute('aria-hidden', 'false');
            
            // Focus sur le premier élément interactif
            const focusable = modal.querySelector('input, button, textarea, select');
            if (focusable) focusable.focus();
        }
    },

    closeModal(modal) {
        if (modal) {
            DomUtils.toggleModal(modal, false);
            modal.setAttribute('aria-hidden', 'true');
        }
    },

    closeAllModals() {
        DomUtils.forEach(SELECTORS.MODALS, (modal) => this.closeModal(modal));
    }
};

// ===========================
// FORMULAIRE INTERACTIF
// ===========================
const FormEnhancer = {
    init() {
        DomUtils.forEach(SELECTORS.FORM_INPUTS, (input) => {
            this.enhanceInput(input);
        });
    },

    enhanceInput(input) {
        // Gestion du focus
        input.addEventListener('focus', () => {
            input.classList.add(CLASSES.FOCUSED);
            input.parentElement?.classList.add('focused');
        });

        input.addEventListener('blur', () => {
            input.classList.remove(CLASSES.FOCUSED);
            input.parentElement?.classList.remove('focused');
        });

        // Validation en temps réel
        if (input.hasAttribute('pattern')) {
            input.addEventListener('input', () => this.validateInput(input));
        }

        // Placeholder animé
        if (input.placeholder) {
            this.setupFloatingLabel(input);
        }
    },

    validateInput(input) {
        const isValid = input.checkValidity();
        input.classList.toggle('invalid', !isValid);
        input.classList.toggle('valid', isValid && input.value.length > 0);
    },

    setupFloatingLabel(input) {
        const container = input.closest('.form-group') || input.parentElement;
        if (!container.querySelector('.floating-label')) {
            const label = document.createElement('label');
            label.className = 'floating-label';
            label.textContent = input.placeholder;
            container.appendChild(label);
        }
    }
};

// ===========================
// INITIALISATION
// ===========================
document.addEventListener('DOMContentLoaded', () => {
    MobileMenu.init();
    FlashMessages.init();
    TableSorter.init();
    ModalManager.init();
    FormEnhancer.init();
});

// ===========================
// EXPORT POUR UTILISATION EXTERNE
// ===========================
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        MobileMenu,
        FlashMessages,
        TableSorter,
        ModalManager,
        FormEnhancer,
        DomUtils
    };
}
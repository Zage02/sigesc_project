/**
 * SIGESC - Sistema de Gestão Escolar
 * main.js - Funções JavaScript auxiliares
 * Mercado Angolano
 */

// ============================================
// CONFIGURAÇÕES GLOBAIS
// ============================================

const SIGESC = {
    // Configurações de moeda
    currency: {
        code: 'AOA',
        symbol: 'Kz',
        locale: 'pt-AO',
        decimals: 2
    },
    
    // URLs da API
    api: {
        baseUrl: '/api/v1/',
        municipios: '/api/v1/municipios/',
        alunos: '/api/v1/alunos/',
        funcionarios: '/api/v1/funcionarios/',
    },
    
    // Mensagens
    messages: {
        confirmDelete: 'Tem certeza que deseja eliminar este registo?',
        success: 'Operação realizada com sucesso!',
        error: 'Ocorreu um erro. Por favor, tente novamente.',
        loading: 'A processar...',
        noResults: 'Nenhum resultado encontrado',
    }
};

// ============================================
// UTILITÁRIOS
// ============================================

/**
 * Formatar valor monetário em Kwanzas
 */
function formatMoney(value, showSymbol = true) {
    const num = parseFloat(value) || 0;
    const formatted = num.toLocaleString(SIGESC.currency.locale, {
        minimumFractionDigits: SIGESC.currency.decimals,
        maximumFractionDigits: SIGESC.currency.decimals
    });
    return showSymbol ? `${formatted} ${SIGESC.currency.symbol}` : formatted;
}

/**
 * Formatar data no padrão angolano (dd/mm/yyyy)
 */
function formatDate(date) {
    if (!date) return '';
    const d = new Date(date);
    return d.toLocaleDateString('pt-AO');
}

/**
 * Formatar número de telefone angolano
 */
function formatPhone(phone) {
    if (!phone) return '';
    const cleaned = phone.replace(/\D/g, '');
    if (cleaned.length === 9) {
        return `+244 ${cleaned.slice(0, 3)} ${cleaned.slice(3, 6)} ${cleaned.slice(6)}`;
    }
    return phone;
}

/**
 * Formatar NIF angolano (14 dígitos)
 */
function formatNIF(nif) {
    if (!nif) return '';
    const cleaned = nif.replace(/\D/g, '');
    if (cleaned.length === 14) {
        return `${cleaned.slice(0, 10)}${cleaned.slice(10, 12)}${cleaned.slice(12)}`;
    }
    return nif;
}

/**
 * Validar NIF angolano
 */
function validateNIF(nif) {
    const cleaned = nif.replace(/\D/g, '');
    return cleaned.length === 14;
}

/**
 * Validar telefone angolano
 */
function validatePhone(phone) {
    const cleaned = phone.replace(/\D/g, '');
    return cleaned.length === 9 || cleaned.length === 12; // Com ou sem +244
}

/**
 * Calcular idade a partir da data de nascimento
 */
function calculateAge(birthDate) {
    const today = new Date();
    const birth = new Date(birthDate);
    let age = today.getFullYear() - birth.getFullYear();
    const monthDiff = today.getMonth() - birth.getMonth();
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
        age--;
    }
    return age;
}

// ============================================
// AJAX HELPERS
// ============================================

/**
 * Obter CSRF Token
 */
function getCsrfToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value || 
           document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1];
}

/**
 * Fazer requisição AJAX
 */
async function ajaxRequest(url, options = {}) {
    const defaultOptions = {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken(),
        },
    };
    
    const config = { ...defaultOptions, ...options };
    
    if (config.body && typeof config.body === 'object') {
        config.body = JSON.stringify(config.body);
    }
    
    try {
        const response = await fetch(url, config);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Erro na requisição:', error);
        throw error;
    }
}

/**
 * GET request
 */
async function apiGet(endpoint) {
    return ajaxRequest(SIGESC.api.baseUrl + endpoint);
}

/**
 * POST request
 */
async function apiPost(endpoint, data) {
    return ajaxRequest(SIGESC.api.baseUrl + endpoint, {
        method: 'POST',
        body: data
    });
}

/**
 * PUT request
 */
async function apiPut(endpoint, data) {
    return ajaxRequest(SIGESC.api.baseUrl + endpoint, {
        method: 'PUT',
        body: data
    });
}

/**
 * DELETE request
 */
async function apiDelete(endpoint) {
    return ajaxRequest(SIGESC.api.baseUrl + endpoint, {
        method: 'DELETE'
    });
}

// ============================================
// COMPONENTES UI
// ============================================

/**
 * Mostrar notificação toast
 */
function showToast(message, type = 'success') {
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();
    
    const toastId = 'toast_' + Date.now();
    const bgClass = {
        'success': 'bg-success',
        'error': 'bg-danger',
        'warning': 'bg-warning',
        'info': 'bg-info'
    }[type] || 'bg-success';
    
    const icon = {
        'success': 'bi-check-circle',
        'error': 'bi-exclamation-circle',
        'warning': 'bi-exclamation-triangle',
        'info': 'bi-info-circle'
    }[type] || 'bi-check-circle';
    
    const toastHtml = `
        <div id="${toastId}" class="toast align-items-center text-white ${bgClass} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    <i class="bi ${icon} me-2"></i>${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, { autohide: true, delay: 4000 });
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => toastElement.remove());
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

/**
 * Mostrar loading overlay
 */
function showLoading(element = null) {
    const overlay = document.createElement('div');
    overlay.className = 'loading-overlay';
    overlay.innerHTML = `
        <div class="spinner-border text-primary" role="status">
            <span class="visually-hidden">${SIGESC.messages.loading}</span>
        </div>
    `;
    
    if (element) {
        element.style.position = 'relative';
        element.appendChild(overlay);
    } else {
        document.body.appendChild(overlay);
    }
    
    return overlay;
}

function hideLoading(overlay) {
    if (overlay) {
        overlay.remove();
    }
}

/**
 * Confirmar acção
 */
function confirmAction(message, callback) {
    if (confirm(message || SIGESC.messages.confirmDelete)) {
        callback();
    }
}

// ============================================
// FORMULÁRIOS
// ============================================

/**
 * Serializar formulário para objeto
 */
function serializeForm(form) {
    const formData = new FormData(form);
    const data = {};
    
    formData.forEach((value, key) => {
        if (data[key]) {
            if (!Array.isArray(data[key])) {
                data[key] = [data[key]];
            }
            data[key].push(value);
        } else {
            data[key] = value;
        }
    });
    
    return data;
}

/**
 * Validar formulário Bootstrap
 */
function validateForm(form) {
    if (!form.checkValidity()) {
        form.classList.add('was-validated');
        return false;
    }
    return true;
}

/**
 * Limpar erros do formulário
 */
function clearFormErrors(form) {
    form.querySelectorAll('.is-invalid').forEach(el => el.classList.remove('is-invalid'));
    form.querySelectorAll('.invalid-feedback').forEach(el => el.textContent = '');
    form.classList.remove('was-validated');
}

/**
 * Mostrar erros do formulário (do servidor)
 */
function showFormErrors(form, errors) {
    clearFormErrors(form);
    
    Object.keys(errors).forEach(field => {
        const input = form.querySelector(`[name="${field}"]`);
        if (input) {
            input.classList.add('is-invalid');
            let feedback = input.nextElementSibling;
            if (!feedback || !feedback.classList.contains('invalid-feedback')) {
                feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                input.parentNode.appendChild(feedback);
            }
            feedback.textContent = Array.isArray(errors[field]) ? errors[field].join(', ') : errors[field];
        }
    });
}

// ============================================
// TABELAS E LISTAGENS
// ============================================

/**
 * Configuração padrão para DataTables
 */
const dataTableDefaults = {
    language: {
        url: '//cdn.datatables.net/plug-ins/1.13.7/i18n/pt-PT.json',
    },
    pageLength: 25,
    responsive: true,
    dom: '<"row"<"col-sm-12 col-md-6"l><"col-sm-12 col-md-6"f>>rtip',
    order: [[0, 'desc']],
};

/**
 * Inicializar DataTable
 */
function initDataTable(selector, options = {}) {
    const config = { ...dataTableDefaults, ...options };
    return $(selector).DataTable(config);
}

// ============================================
// ESPECÍFICOS ANGOLA
// ============================================

/**
 * Carregar municípios por província
 */
async function loadMunicipios(provinciaId, selectElement) {
    const select = typeof selectElement === 'string' 
        ? document.querySelector(selectElement) 
        : selectElement;
    
    if (!select) return;
    
    select.innerHTML = '<option value="">A carregar...</option>';
    select.disabled = true;
    
    try {
        const data = await ajaxRequest(`${SIGESC.api.municipios}?provincia=${provinciaId}`);
        
        select.innerHTML = '<option value="">Seleccione o município...</option>';
        
        data.results.forEach(municipio => {
            const option = document.createElement('option');
            option.value = municipio.id;
            option.textContent = municipio.nome;
            select.appendChild(option);
        });
        
        select.disabled = false;
        
        // Trigger Select2 update se existir
        if ($(select).hasClass('select2-hidden-accessible')) {
            $(select).trigger('change.select2');
        }
    } catch (error) {
        select.innerHTML = '<option value="">Erro ao carregar</option>';
        console.error('Erro ao carregar municípios:', error);
    }
}

/**
 * Calcular IRT Angola (2024)
 */
function calcularIRT(rendimentoMensal) {
    const escaloes = [
        { limite: 70000, taxa: 0, abater: 0 },
        { limite: 100000, taxa: 0.10, abater: 7000 },
        { limite: 150000, taxa: 0.13, abater: 10000 },
        { limite: 200000, taxa: 0.16, abater: 14500 },
        { limite: 300000, taxa: 0.18, abater: 18500 },
        { limite: 500000, taxa: 0.19, abater: 21500 },
        { limite: 1000000, taxa: 0.20, abater: 26500 },
        { limite: 1500000, taxa: 0.21, abater: 36500 },
        { limite: 2000000, taxa: 0.22, abater: 51500 },
        { limite: Infinity, taxa: 0.25, abater: 111500 }
    ];
    
    for (const escalao of escaloes) {
        if (rendimentoMensal <= escalao.limite) {
            if (escalao.taxa === 0) return 0;
            return (rendimentoMensal * escalao.taxa) - escalao.abater;
        }
    }
    
    return 0;
}

/**
 * Calcular INSS trabalhador (3%)
 */
function calcularINSS(salarioBruto) {
    return salarioBruto * 0.03;
}

/**
 * Calcular salário líquido
 */
function calcularSalarioLiquido(salarioBruto) {
    const inss = calcularINSS(salarioBruto);
    const baseIRT = salarioBruto - inss; // INSS é deduzido antes do IRT
    const irt = calcularIRT(baseIRT);
    return salarioBruto - inss - irt;
}

/**
 * Sistema de notas Angola (0-20)
 * MAC (40%) + Prova (60%)
 */
function calcularMediaTrimestral(mac, prova) {
    return (mac * 0.4) + (prova * 0.6);
}

function calcularMediaFinal(trim1, trim2, trim3) {
    return (trim1 + trim2 + trim3) / 3;
}

function verificarAprovacao(mediaFinal) {
    return mediaFinal >= 10; // Aprovado se média >= 10
}

function obterClassificacao(nota) {
    if (nota >= 18) return { texto: 'Muito Bom', cor: 'success' };
    if (nota >= 14) return { texto: 'Bom', cor: 'info' };
    if (nota >= 10) return { texto: 'Suficiente', cor: 'warning' };
    return { texto: 'Insuficiente', cor: 'danger' };
}

// ============================================
// INICIALIZAÇÃO
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    // Inicializar tooltips Bootstrap
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipTriggerList.forEach(el => new bootstrap.Tooltip(el));
    
    // Inicializar popovers Bootstrap
    const popoverTriggerList = document.querySelectorAll('[data-bs-toggle="popover"]');
    popoverTriggerList.forEach(el => new bootstrap.Popover(el));
    
    // Auto-dismiss alerts
    document.querySelectorAll('.alert-dismissible').forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Confirmação de delete em formulários
    document.querySelectorAll('form[data-confirm]').forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!confirm(this.dataset.confirm || SIGESC.messages.confirmDelete)) {
                e.preventDefault();
            }
        });
    });
    
    // Província -> Município dinâmico
    document.querySelectorAll('[data-provincia-target]').forEach(select => {
        select.addEventListener('change', function() {
            const targetSelector = this.dataset.provinciaTarget;
            if (this.value) {
                loadMunicipios(this.value, targetSelector);
            }
        });
    });
    
    // Preview de imagens
    document.querySelectorAll('input[type="file"][data-preview]').forEach(input => {
        input.addEventListener('change', function() {
            const previewSelector = this.dataset.preview;
            const preview = document.querySelector(previewSelector);
            
            if (this.files && this.files[0] && preview) {
                const reader = new FileReader();
                reader.onload = e => {
                    if (preview.tagName === 'IMG') {
                        preview.src = e.target.result;
                    } else {
                        preview.style.backgroundImage = `url(${e.target.result})`;
                    }
                };
                reader.readAsDataURL(this.files[0]);
            }
        });
    });
    
    // Máscaras de input (se Inputmask disponível)
    if (typeof Inputmask !== 'undefined') {
        // NIF Angola (14 dígitos)
        Inputmask({ mask: '99999999999999' }).mask('.nif-mask');
        
        // Telefone Angola
        Inputmask({ mask: '+244 999 999 999' }).mask('.phone-mask');
        
        // Moeda (Kwanzas)
        Inputmask({
            alias: 'numeric',
            groupSeparator: ' ',
            radixPoint: ',',
            digits: 2,
            autoGroup: true,
            suffix: ' Kz'
        }).mask('.money-mask');
    }
    
    console.log('SIGESC - Sistema de Gestão Escolar inicializado');
});

// Exportar para uso global
window.SIGESC = SIGESC;
window.formatMoney = formatMoney;
window.formatDate = formatDate;
window.formatPhone = formatPhone;
window.formatNIF = formatNIF;
window.showToast = showToast;
window.showLoading = showLoading;
window.hideLoading = hideLoading;
window.calcularIRT = calcularIRT;
window.calcularINSS = calcularINSS;
window.calcularSalarioLiquido = calcularSalarioLiquido;
window.calcularMediaTrimestral = calcularMediaTrimestral;
window.calcularMediaFinal = calcularMediaFinal;
window.loadMunicipios = loadMunicipios;

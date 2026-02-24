const API_BASE = '/api/accountant';
let currentStartDate = null;
let currentEndDate = null;

// Завантаження замовлень
async function loadOrders(startDate = null, endDate = null) {
    try {
        let url = `${API_BASE}/orders`;
        if (startDate && endDate) {
            url += `?start_date=${startDate}&end_date=${endDate}`;
        }

        const response = await fetch(url);
        const orders = await response.json();

        const tbody = document.getElementById('ordersTableBody');
        if (orders.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center">Немає замовлень</td></tr>';
            updateStatistics([]);
            return;
        }

        tbody.innerHTML = orders.map(order => {
            const statusBadge = {
                'created': '<span class="badge bg-warning">Створено</span>',
                'completed': '<span class="badge bg-info">Виконано</span>',
                'paid': '<span class="badge bg-success">Оплачено</span>'
            }[order.status] || '<span class="badge bg-secondary">Невідомо</span>';

            const product = order.product || {};
            const finalPrice = product.price ? product.price * (1 - order.discount / 100) : 0;
            const discountText = order.discount > 0 ? `${order.discount}%` : 'Немає';

            let actions = '';
            if (order.status === 'paid' || order.status === 'completed') {
                actions = `<button class="btn btn-sm btn-info" onclick="viewInvoice(${order.id})">
                    <i class="bi bi-receipt"></i> Деталі рахунку
                </button>`;
            }

            return `
                <tr>
                    <td>${order.id}</td>
                    <td>${product.name || 'Невідомо'}</td>
                    <td>${product.price ? product.price.toFixed(2) : '0.00'} грн</td>
                    <td>${discountText}</td>
                    <td><strong>${finalPrice.toFixed(2)} грн</strong></td>
                    <td>${statusBadge}</td>
                    <td>${new Date(order.created_at).toLocaleString('uk-UA')}</td>
                    <td>${actions}</td>
                </tr>
            `;
        }).join('');

        updateStatistics(orders);
    } catch (error) {
        console.error('Помилка завантаження замовлень:', error);
        document.getElementById('ordersTableBody').innerHTML = 
            '<tr><td colspan="8" class="text-center text-danger">Помилка завантаження</td></tr>';
    }
}

// Оновлення статистики
function updateStatistics(orders) {
    document.getElementById('totalOrders').textContent = orders.length;

    const paidOrders = orders.filter(o => o.status === 'paid').length;
    document.getElementById('paidOrders').textContent = paidOrders;

    const totalAmount = orders
        .filter(o => o.status === 'paid' && o.product)
        .reduce((sum, o) => {
            const finalPrice = o.product.price * (1 - o.discount / 100);
            return sum + finalPrice;
        }, 0);
    document.getElementById('totalAmount').textContent = totalAmount.toFixed(2) + ' грн';
}

// Застосування фільтрів
function applyFilters() {
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;

    if (startDate && endDate) {
        if (startDate > endDate) {
            showModal('Помилка', 'Початкова дата не може бути пізніше кінцевої!', 'error');
            return;
        }
        currentStartDate = startDate;
        currentEndDate = endDate;
        loadOrders(startDate, endDate);
    } else {
        showModal('Увага', 'Введіть обидві дати!', 'error');
    }
}

// Очищення фільтрів
function clearFilters() {
    document.getElementById('startDate').value = '';
    document.getElementById('endDate').value = '';
    currentStartDate = null;
    currentEndDate = null;
    loadOrders();
}

// Перегляд деталей рахунку
async function viewInvoice(orderId) {
    try {
        const response = await fetch(`${API_BASE}/orders/${orderId}/invoice-details`);
        if (!response.ok) {
            showModal('Помилка', 'Рахунок не знайдено для цього замовлення', 'error');
            return;
        }

        const invoice = await response.json();
        const message = `Рахунок #${invoice.invoice_id}

Продукт: ${invoice.product_name}
Ціна: ${invoice.product_price.toFixed(2)} грн
Знижка: ${invoice.discount}%
Фінальна ціна: ${invoice.final_price.toFixed(2)} грн

Дата замовлення: ${new Date(invoice.order_date).toLocaleString('uk-UA')}
Дата рахунку: ${new Date(invoice.invoice_date).toLocaleString('uk-UA')}`;

        showModal('Деталі рахунку', message, 'info');
    } catch (error) {
        showModal('Помилка', 'Помилка завантаження рахунку: ' + error.message, 'error');
    }
}

// Ініціалізація при завантаженні сторінки
document.addEventListener('DOMContentLoaded', function() {
    loadOrders();
    // Автоматичне оновлення кожні 5 секунд з урахуванням активних фільтрів
    setInterval(() => {
        if (currentStartDate && currentEndDate) {
            loadOrders(currentStartDate, currentEndDate);
        } else {
            loadOrders();
        }
    }, 5000);
});


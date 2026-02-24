const API_BASE = '/api/consultant';

// Завантаження замовлень
async function loadOrders() {
    try {
        const response = await fetch(`${API_BASE}/orders`);
        const orders = await response.json();

        const tbody = document.getElementById('ordersTableBody');
        if (orders.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="text-center">Немає замовлень</td></tr>';
            return;
        }

        // Завантажуємо деталі кожного замовлення
        const ordersWithDetails = await Promise.all(
            orders.map(async (order) => {
                try {
                    const detailResponse = await fetch(`${API_BASE}/orders/${order.id}`);
                    if (detailResponse.ok) {
                        return await detailResponse.json();
                    }
                } catch (e) {
                    console.error('Помилка завантаження замовлення', order.id, e);
                }
                return order;
            })
        );

        tbody.innerHTML = ordersWithDetails.map(order => {
            const statusBadge = {
                'created': '<span class="badge bg-warning">Створено</span>',
                'completed': '<span class="badge bg-info">Виконано</span>',
                'paid': '<span class="badge bg-success">Оплачено</span>'
            }[order.status] || '<span class="badge bg-secondary">Невідомо</span>';

            const product = order.product || {};
            const productPrice = product.price || 0;
            const finalPrice = productPrice * (1 - (order.discount || 0) / 100);
            const discountText = order.discount > 0 ? `${order.discount}%` : 'Немає';

            let actions = '';
            if (order.status === 'created') {
                actions = `<button class="btn btn-sm btn-success" onclick="completeOrder(${order.id})">
                    <i class="bi bi-check-circle"></i> Відзначити як виконане
                </button>`;
            } else {
                actions = '<span class="text-muted">Оброблено</span>';
            }

            return `
                <tr id="order-${order.id}">
                    <td>${order.id}</td>
                    <td>${product.name || 'Завантаження...'}</td>
                    <td>${finalPrice.toFixed(2)} грн</td>
                    <td>${discountText}</td>
                    <td>${statusBadge}</td>
                    <td>${new Date(order.created_at).toLocaleString('uk-UA')}</td>
                    <td>${actions}</td>
                </tr>
            `;
        }).join('');
    } catch (error) {
        console.error('Помилка завантаження замовлень:', error);
        document.getElementById('ordersTableBody').innerHTML = 
            '<tr><td colspan="7" class="text-center text-danger">Помилка завантаження</td></tr>';
    }
}

// Відзначення замовлення як виконаного
async function completeOrder(orderId) {
    showConfirm('Відзначити замовлення як виконане?', async () => {
        try {
            const response = await fetch(`${API_BASE}/orders/${orderId}/complete`, {
                method: 'PATCH'
            });

            if (response.ok) {
                showModal('Успіх', 'Замовлення відзначено як виконане!', 'success');
                loadOrders();
            } else {
                const error = await response.json();
                showModal('Помилка', error.detail, 'error');
            }
        } catch (error) {
            showModal('Помилка', 'Помилка: ' + error.message, 'error');
        }
    });
}

// Ініціалізація при завантаженні сторінки
document.addEventListener('DOMContentLoaded', function() {
    loadOrders();
    setInterval(loadOrders, 5000); // Оновлення кожні 5 секунд
});


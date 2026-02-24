const API_BASE = '/api/cashier';

// Завантаження продуктів
async function loadProducts() {
    try {
        const response = await fetch(`${API_BASE}/products`);
        if (!response.ok) {
            // Якщо продуктів немає, показуємо кнопку завантаження
            document.getElementById('seedProductsBtn').style.display = 'block';
            return;
        }
        const products = await response.json();

        const select = document.getElementById('productSelect');
        select.innerHTML = '<option value="">Оберіть продукт...</option>';

        if (products.length === 0) {
            document.getElementById('seedProductsBtn').style.display = 'block';
            return;
        }

        document.getElementById('seedProductsBtn').style.display = 'none';

        products.forEach(product => {
            const option = document.createElement('option');
            option.value = product.id;
            option.textContent = `${product.name} - ${product.price} грн`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Помилка завантаження продуктів:', error);
        document.getElementById('seedProductsBtn').style.display = 'block';
    }
}

// Завантаження замовлень
async function loadOrders() {
    try {
        // Отримуємо замовлення через consultant API для отримання списку
                const listResponse = await fetch('/api/consultant/orders');
        const ordersList = await listResponse.json();

        if (ordersList.length === 0) {
            document.getElementById('ordersTableBody').innerHTML = 
                '<tr><td colspan="7" class="text-center">Немає замовлень</td></tr>';
            return;
        }

        // Отримуємо деталі кожного замовлення з продуктами
        const orders = await Promise.all(
            ordersList.map(async (order) => {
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

        const tbody = document.getElementById('ordersTableBody');
        if (orders.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="text-center">Немає замовлень</td></tr>';
            return;
        }

        tbody.innerHTML = orders.map(order => {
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
            if (order.status === 'completed') {
                actions = `<button class="btn btn-sm btn-success" onclick="createInvoice(${order.id})">
                    <i class="bi bi-receipt"></i> Створити рахунок
                </button>`;
            } else if (order.status === 'created') {
                actions = '<span class="text-muted">Очікує обробки</span>';
            }

            if (order.status === 'completed') {
                const invoiceBtn = `<button class="btn btn-sm btn-primary ms-2" onclick="payOrder(${order.id})">
                    <i class="bi bi-credit-card"></i> Прийняти оплату
                </button>`;
                actions += invoiceBtn;
            }

            return `
                <tr>
                    <td>${order.id}</td>
                    <td>${product.name || 'Невідомо'}</td>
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

// Створення замовлення
async function createOrder() {
    const productId = document.getElementById('productSelect').value;
    if (!productId) {
        showModal('Увага', 'Оберіть продукт!', 'error');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/orders`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({product_id: parseInt(productId)})
        });

        if (response.ok) {
            showModal('Успіх', 'Замовлення створено успішно!', 'success');
            loadOrders();
        } else {
            const error = await response.json();
            showModal('Помилка', error.detail, 'error');
        }
    } catch (error) {
        showModal('Помилка', 'Помилка створення замовлення: ' + error.message, 'error');
    }
}

// Створення рахунку
async function createInvoice(orderId) {
    try {
        const response = await fetch(`${API_BASE}/orders/${orderId}/invoice`, {
            method: 'POST'
        });

        if (response.ok) {
            showModal('Успіх', 'Рахунок створено успішно!', 'success');
            loadOrders();
        } else {
            const error = await response.json();
            showModal('Помилка', error.detail, 'error');
        }
    } catch (error) {
        showModal('Помилка', 'Помилка створення рахунку: ' + error.message, 'error');
    }
}

// Прийняття оплати
async function payOrder(orderId) {
    try {
        const response = await fetch(`${API_BASE}/orders/${orderId}/pay`, {
            method: 'PATCH'
        });

        if (response.ok) {
            showModal('Успіх', 'Оплату прийнято!', 'success');
            loadOrders();
        } else {
            const error = await response.json();
            showModal('Помилка', error.detail, 'error');
        }
    } catch (error) {
        showModal('Помилка', 'Помилка прийняття оплати: ' + error.message, 'error');
    }
}

// Завантаження тестових продуктів
async function seedProducts() {
    try {
        const response = await fetch(`${API_BASE}/products/seed`, {
            method: 'POST'
        });

        if (response.ok) {
            const result = await response.json();
            showModal('Успіх', `Тестові продукти завантажено! Створено ${result.products.length} продуктів`, 'success');
            loadProducts();
        } else {
            const error = await response.json();
            showModal('Помилка', 'Помилка завантаження продуктів: ' + (error.detail || 'Невідома помилка'), 'error');
        }
    } catch (error) {
        showModal('Помилка', 'Помилка: ' + error.message, 'error');
    }
}

// Ініціалізація при завантаженні сторінки
document.addEventListener('DOMContentLoaded', function() {
    loadProducts();
    loadOrders();
    setInterval(loadOrders, 5000); // Оновлення кожні 5 секунд
});


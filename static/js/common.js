// Функція для показу модального вікна
function showModal(title, message, type = 'info') {
    const modal = new bootstrap.Modal(document.getElementById('messageModal'));
    const modalLabel = document.getElementById('messageModalLabel');
    const modalBody = document.getElementById('messageModalBody');
    const modalHeader = document.getElementById('messageModalHeader');

    modalLabel.innerHTML = `<i class="bi bi-${type === 'error' ? 'exclamation-triangle' : type === 'success' ? 'check-circle' : 'info-circle'}"></i> ${title}`;

    // Якщо message містить переноси рядків, використовуємо pre для форматування
    if (message.includes('\n')) {
        modalBody.innerHTML = '<pre style="white-space: pre-wrap;">' + message + '</pre>';
    } else {
        modalBody.textContent = message;
    }

    // Змінюємо колір заголовка
    modalHeader.className = 'modal-header';
    if (type === 'error') {
        modalHeader.classList.add('bg-danger', 'text-white');
    } else if (type === 'success') {
        modalHeader.classList.add('bg-success', 'text-white');
    } else if (type === 'info') {
        modalHeader.classList.add('bg-info', 'text-white');
    } else {
        modalHeader.classList.add('bg-primary', 'text-white');
    }

    modal.show();
}

// Функція для підтвердження (якщо модальне вікно підтвердження існує)
function showConfirm(message, callback) {
    const confirmModal = document.getElementById('confirmModal');
    if (!confirmModal) {
        // Якщо модальне вікно підтвердження не існує, використовуємо стандартний confirm
        if (confirm(message)) {
            callback();
        }
        return;
    }

    const modal = new bootstrap.Modal(confirmModal);
    document.getElementById('confirmModalBody').textContent = message;

    const confirmBtn = document.getElementById('confirmBtn');
    const newConfirmBtn = confirmBtn.cloneNode(true);
    confirmBtn.parentNode.replaceChild(newConfirmBtn, confirmBtn);

    newConfirmBtn.onclick = () => {
        modal.hide();
        callback();
    };

    modal.show();
}


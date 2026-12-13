function showNotification(message, type) {
    const notification = document.getElementById('notification');
    if (!notification) return;
    notification.textContent = message;
    notification.className = 'notification ' + type;
    notification.style.display = 'block';
    setTimeout(() => {
        notification.style.display = 'none';
    }, 3000);
}

window.fetchWithAuth = function(url, options = {}) {
    return fetch(url, options)
        .then(response => {
            if (response.status === 401) {
                window.location.href = '/login';
                return Promise.reject('Unauthorized');
            }
            return response;
        });
};

(function() {
    const modal = document.getElementById('customModal');
    if (!modal) return;
    const modalMessage = document.getElementById('modalMessage');
    const confirmBtn = document.getElementById('modalConfirmBtn');
    const cancelBtn = document.getElementById('modalCancelBtn');
    const overlay = modal.querySelector('.modal_overlay');
    let modalResolve = null;
    window.showModal = function(message) {
        return new Promise((resolve) => {
            modalMessage.textContent = message;
            modal.style.display = 'flex';
            modalResolve = resolve;
        });
    };
    function hideModal() {
        modal.style.display = 'none';
        if (modalResolve) {
            modalResolve(false);
            modalResolve = null;
        }
    }
    confirmBtn.addEventListener('click', function() {
        modal.style.display = 'none';
        if (modalResolve) {
            modalResolve(true);
            modalResolve = null;
        }
    });
    cancelBtn.addEventListener('click', hideModal);
    overlay.addEventListener('click', hideModal);
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && modal.style.display === 'flex') {
            hideModal();
        }
    });
})();

document.addEventListener('DOMContentLoaded', function() {
    const yearSpan = document.getElementById('currentYear');
    if (yearSpan) {
        yearSpan.textContent = new Date().getFullYear();
    }
    const scrollBtn = document.getElementById('scrollButton');
    if (scrollBtn) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 300) {
                scrollBtn.parentElement.classList.add('visible');
            } else {
                scrollBtn.parentElement.classList.remove('visible');
            }
        });
        scrollBtn.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetElement = document.querySelector(this.getAttribute('href'));
            if (targetElement) {
                targetElement.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
    const burger = document.getElementById('burgerBtn');
    const nav = document.getElementById('navMenu');
    if (burger && nav) {
        burger.addEventListener('click', function(e) {
            e.stopPropagation();
            nav.classList.toggle('open');
        });
        document.addEventListener('click', function(e) {
            if (!nav.contains(e.target) && !burger.contains(e.target)) {
                nav.classList.remove('open');
            }
        });
        nav.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', function() {
                nav.classList.remove('open');
            });
        });
    }
});

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('loginForm');
    if (!form) return;
    form.addEventListener('submit', function(e) {
        e.preventDefault();
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn.disabled) return;
        const formData = new FormData(form);
        const actionUrl = form.getAttribute('action');
        const originalText = submitBtn.textContent;
        submitBtn.textContent = '...';
        submitBtn.disabled = true;
        fetch(actionUrl, {
            method: 'POST',
            body: formData,
            credentials: 'include'
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showNotification(data.error, 'error');
            } else if (data.access_token) {
                window.location.href = '/applications';
            }
        })
        .finally(() => {
            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        });
    });
});

document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('#contact form');
    if (!form) return;
    form.addEventListener('submit', function(e) {
        e.preventDefault();
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn.disabled) return;
        const formData = new FormData(form);
        const actionUrl = form.getAttribute('action');
        const originalText = submitBtn.textContent;
        submitBtn.disabled = true;
        fetch(actionUrl, {
            method: 'POST',
            body: formData,
            credentials: 'include'
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showNotification(data.error, 'error');
            } else if (data.message) {
                showNotification(data.message, 'success');
                form.reset();
                const textarea = document.getElementById('message');
                if (textarea) {
                    textarea.style.height = 'auto';
                }
            } else {
                showNotification('', 'error');
            }
        })
        .finally(() => {
            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        });
    });
});

document.addEventListener('DOMContentLoaded', function() {
    if (!document.querySelector('.page .button_take') &&
        !document.querySelector('.page .button_delete') &&
        !document.querySelector('.page .button_release')) return;
    function buttonAction(selector, url, method, confirmText, onMessage) {
        document.querySelectorAll(selector).forEach(button => {
            button.addEventListener('click', async function() {
                const appId = this.dataset.id;
                if (!appId || this.disabled) return;
                const confirmed = await window.showModal(confirmText + ' #' + appId + '?');
                if (!confirmed) return;
                const originalText = this.textContent;
                this.textContent = '...';
                this.disabled = true;
                fetchWithAuth(`/applications/${appId}${url}`, {
                    method: method,
                    headers: { 'Content-Type': 'application/json' },
                    credentials: 'include'
                })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showNotification(data.error, 'error');
                    } else if (data.message) {
                        showNotification(data.message, 'success');
                        if (onMessage === 'reload') {
                            setTimeout(() => location.reload(), 1000);
                        } else {
                            const row = this.closest('tr');
                            if (row) row.remove();
                        }
                    }
                })
                .finally(() => {
                    this.textContent = originalText;
                    this.disabled = false;
                });
            });
        });
    }
    buttonAction('.button_take', '/take', 'POST', 'Принять обращение', 'reload');
    buttonAction('.button_release', '/release', 'POST', 'Вернуть обращение', 'reload');
    buttonAction('.button_delete', '', 'DELETE', 'Удалить обращение', 'remove');
});

document.addEventListener('DOMContentLoaded', function() {
    if (!document.querySelector('.btn_reset_password') && !document.getElementById('createManagerForm')) return;
    const createForm = document.getElementById('createManagerForm');
    if (createForm) {
        createForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn.disabled) return;
            const formData = new FormData(this);
            const actionUrl = this.action;
            const originalText = submitBtn.textContent;
            submitBtn.textContent = '...';
            submitBtn.disabled = true;
            fetchWithAuth(actionUrl, {
                method: 'POST',
                body: formData,
                credentials: 'include'
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showNotification(data.error, 'error');
                } else if (data.message) {
                    showNotification(data.message, 'success');
                    this.reset();
                    setTimeout(() => location.reload(), 1000);
                }
            })
            .finally(() => {
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            });
        });
    }
    document.querySelectorAll('.btn_delete_user').forEach(button => {
        button.addEventListener('click', async function() {
            const userId = this.dataset.id;
            if (!userId || this.disabled) return;
            const confirmed = await window.showModal('Удалить сотрудника #' + userId + '?');
            if (!confirmed) return;
            const originalText = this.textContent;
            this.textContent = '...';
            this.disabled = true;
            fetchWithAuth(`/admin/${userId}`, {
                method: 'DELETE',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include'
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showNotification(data.error, 'error');
                } else if (data.message) {
                    showNotification(data.message, 'success');
                    const row = this.closest('tr');
                    if (row) row.remove();
                }
            })
            .finally(() => {
                this.textContent = originalText;
                this.disabled = false;
            });
        });
    });
    document.querySelectorAll('.btn_reset_password').forEach(button => {
        button.addEventListener('click', function() {
            const userId = this.dataset.id;
            if (!userId) return;
            document.getElementById('reset_user_id').value = userId;
            document.getElementById('resetPasswordModal').style.display = 'flex';
            document.getElementById('reset_new_password').value = '';
            document.getElementById('reset_new_password').focus();
        });
    });
    document.getElementById('resetCancelBtn').addEventListener('click', function() {
        document.getElementById('resetPasswordModal').style.display = 'none';
    });
    document.querySelector('.reset_modal').addEventListener('click', function(e) {
        if (e.target === this) {
            this.style.display = 'none';
        }
    });
    const resetForm = document.getElementById('resetPasswordForm');
    if (resetForm) {
        resetForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const userId = document.getElementById('reset_user_id').value;
            const newPassword = document.getElementById('reset_new_password').value;
            if (!newPassword || newPassword.length < 8) {
                showNotification('Пароль должен быть не менее 8 символов!', 'error');
                return;
            }
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn.disabled) return;
            const originalText = submitBtn.textContent;
            submitBtn.textContent = '...';
            submitBtn.disabled = true;
            const formData = new FormData();
            formData.append('new_password', newPassword);
            fetchWithAuth(`/admin/${userId}/reset_password`, {
                method: 'POST',
                body: formData,
                credentials: 'include'
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showNotification(data.error, 'error');
                } else if (data.message) {
                    showNotification(data.message, 'success');
                    document.getElementById('resetPasswordModal').style.display = 'none';
                }
            })
            .finally(() => {
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            });
        });
    }
});

document.addEventListener('DOMContentLoaded', function() {
    if (!document.getElementById('editNameForm') && !document.getElementById('editPasswordForm')) return;
    const nameForm = document.getElementById('editNameForm');
    if (nameForm) {
        nameForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn.disabled) return;
            const formData = new FormData(this);
            const actionUrl = this.action;
            const originalText = submitBtn.textContent;
            submitBtn.textContent = '...';
            submitBtn.disabled = true;
            fetchWithAuth(actionUrl, {
                method: 'POST',
                body: formData,
                credentials: 'include'
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showNotification(data.error, 'error');
                } else if (data.message) {
                    showNotification(data.message, 'success');
                    setTimeout(() => location.reload(), 1000);
                }
            })
            .finally(() => {
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            });
        });
    }
    const passwordForm = document.getElementById('editPasswordForm');
    if (passwordForm) {
        passwordForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const newPass = document.getElementById('new_password').value;
            const confirmPass = document.getElementById('confirm_password').value;
            if (newPass !== confirmPass) {
                showNotification('Пароли не совпадают!', 'error');
                return;
            }
            if (newPass.length < 8) {
                showNotification('Пароль должен быть не меньше 8 символов!', 'error');
                return;
            }
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn.disabled) return;
            const formData = new FormData(this);
            const actionUrl = this.action;
            const originalText = submitBtn.textContent;
            submitBtn.textContent = '...';
            submitBtn.disabled = true;
            fetchWithAuth(actionUrl, {
                method: 'POST',
                body: formData,
                credentials: 'include'
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showNotification(data.error, 'error');
                } else if (data.message) {
                    showNotification(data.message, 'success');
                    this.reset();
                }
            })
            .finally(() => {
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            });
        });
    }
});

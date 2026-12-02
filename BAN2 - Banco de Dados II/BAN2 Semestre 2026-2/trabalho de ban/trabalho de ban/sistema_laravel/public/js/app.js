document.querySelector('[data-menu-toggle]')?.addEventListener('click', () => document.body.classList.toggle('menu-open'));
document.querySelector('[data-menu-close]')?.addEventListener('click', () => document.body.classList.remove('menu-open'));
document.querySelectorAll('[data-dismiss]').forEach(button => button.addEventListener('click', () => button.closest('.alert')?.remove()));

const typeSelect = document.querySelector('[data-client-type]');
if (typeSelect) {
  const initialType = typeSelect.value;
  const syncType = () => {
    document.querySelectorAll('[data-client-group]').forEach(group => {
      const active = group.dataset.clientGroup === typeSelect.value;
      group.hidden = !active;
      group.querySelectorAll('input, select').forEach(field => {
        field.disabled = !active;
        field.required = active;
      });
    });
  };
  typeSelect.addEventListener('change', () => {
    if (typeSelect.dataset.fixed && typeSelect.value !== initialType) typeSelect.value = initialType;
    syncType();
  });
  syncType();
}

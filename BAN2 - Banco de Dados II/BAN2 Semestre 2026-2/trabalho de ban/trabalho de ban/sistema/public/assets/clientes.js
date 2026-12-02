const select = document.querySelector('#tipo-cliente');
function alternarTipo() {
  document.querySelectorAll('.tipo-grupo').forEach(grupo => {
    const ativo = grupo.dataset.tipo === select.value;
    grupo.hidden = !ativo;
    grupo.querySelectorAll('input').forEach(campo => { campo.disabled = !ativo; campo.required = ativo; });
  });
}
if (select) {
  if (select.dataset.fixo) select.addEventListener('change', () => {
    const inicial = document.querySelector('.tipo-grupo:not([hidden])')?.dataset.tipo;
    if (inicial && select.value !== inicial) select.value = inicial;
  });
  select.addEventListener('change', alternarTipo);
  alternarTipo();
}

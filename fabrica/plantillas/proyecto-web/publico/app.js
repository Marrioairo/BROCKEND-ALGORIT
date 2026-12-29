const respuesta = await fetch("/api/aviso").catch(() => null);
if (respuesta?.ok) {
  const aviso = await respuesta.json();
  const elemento = document.getElementById("aviso");
  elemento.textContent = aviso.texto;
  elemento.dataset.nivel = aviso.nivel;
  elemento.hidden = false;
}

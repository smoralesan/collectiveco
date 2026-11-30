document.querySelectorAll('.lead-form').forEach(form=>form.addEventListener('submit',event=>{
  event.preventDefault();form.querySelector('[role=status]').textContent='Gracias. Esta demostración no envía ni almacena tus datos.';
}));

document.querySelectorAll("[data-print-legal]").forEach(button=>button.addEventListener("click",()=>window.print()));

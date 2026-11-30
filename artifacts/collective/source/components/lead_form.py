"""Reusable presale hero enquiry form for Collective projects."""
import html

def render_lead_form(*,project_name,link):
    E=lambda value:html.escape(str(value),quote=True)
    flag='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18-5-5-5-13 0-18Z"/></svg>'
    chevron='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
    return f'''<form class="lead-form" data-component="ProjectLeadForm" aria-labelledby="project-lead-title">
<div class="lead-form-heading"><h2 id="project-lead-title">Solicita información.</h2><p>Conoce {E(project_name)} y sus opciones de inversión.</p></div>
<p class="lead-required-note">Los campos con <span aria-hidden="true">*</span> son obligatorios.</p>
<div class="lead-fields-grid"><label class="lead-field" for="lead-name">Nombre completo <span aria-hidden="true">*</span><input id="lead-name" name="nombre" autocomplete="name" placeholder="Tu nombre completo" maxlength="120" required></label>
<div class="lead-field"><label for="lead-phone">Teléfono <span aria-hidden="true">*</span></label><div class="lead-phone-row"><div class="lead-country">{flag}<label class="lead-sr-only" for="lead-country">Indicativo telefónico</label><select id="lead-country" name="indicativo"><option value="+57">+57</option><option value="+1">+1</option><option value="+34">+34</option><option value="+52">+52</option><option value="+593">+593</option><option value="+51">+51</option><option value="+56">+56</option><option value="+54">+54</option><option value="+507">+507</option></select>{chevron}</div><input id="lead-phone" name="telefono" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="Tu número" pattern="[0-9 ]{{7,24}}" title="Escribe entre 7 y 24 caracteres usando solo números y espacios." required></div></div>
<label class="lead-field" for="lead-email">Correo electrónico <span aria-hidden="true">*</span><input id="lead-email" name="correo" type="email" autocomplete="email" placeholder="tu@correo.com" maxlength="254" required></label>
<label class="lead-field" for="lead-city">Ciudad de residencia <span aria-hidden="true">*</span><input id="lead-city" name="ciudad" autocomplete="address-level2" placeholder="¿En qué ciudad vives?" maxlength="100" required></label></div>
<label class="lead-consent" for="lead-consent"><input id="lead-consent" name="autorizacion" type="checkbox" required><span>Acepto la <a href="{E(link('legal/politica-de-privacidad'))}">política de tratamiento de datos personales</a> de Collective Developers. <span aria-hidden="true">*</span></span></label>
<button type="submit">Solicitar información</button><p class="lead-demo-note" role="status" aria-live="polite">Formulario de demostración: por ahora no envía ni guarda tus datos.</p><a class="lead-terms" href="{E(link('legal/terminos-y-condiciones'))}">Términos y condiciones</a>
</form>'''

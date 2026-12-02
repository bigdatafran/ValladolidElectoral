---
paths:
  - .streamlit/config.toml
  - src/streamlitvalladolid/app.py
---

# Estilo de la aplicación

Características de estilo acordadas con el usuario, en el orden en que se han ido definiendo. Mantener esta lista actualizada cuando se acuerde un cambio de estilo nuevo — no dispersar estas decisiones en otros ficheros.

## Colores de fondo

- Fondo de las páginas centrales (área principal): `#FAEBEB` — `backgroundColor` en `[theme]` de `.streamlit/config.toml`.
- Fondo del lateral del menú: `#F09278` — `backgroundColor` en `[theme.sidebar]` de `.streamlit/config.toml`.
- Es un tema "locked" (sin `[theme.light]`/`[theme.dark]`): no hay selector de modo claro/oscuro en la app. Si en algún momento se pide ese selector, hay que definir ambos modos explícitamente (ver `references/theme.md` del skill de Streamlit, sección "Choose a config shape").
- Preferir siempre `.streamlit/config.toml` para colores, fuentes, radios y paddings antes que CSS — ver la siguiente sección para la única excepción que hay ahora mismo.

## Tamaño de letra

- **Probado y descartado:** CSS dirigido solo al menú vía `st.sidebar.html()` apuntando a `.st-key-menu_principal` / `.st-key-menu_submenu` (con `key=` en los dos `st.sidebar.radio`). Se confirmó en el navegador (herramientas de desarrollador) que la clase `st-key-menu_submenu` sí existe en el DOM sobre el `<p>` del texto de cada opción, pero el `<style>` inyectado con `st.sidebar.html()` no tiene ningún efecto sobre él (ni con selector amplio + `!important`): ese contenido no llega a afectar al resto de la página. No reintentar esta vía sin antes poder verificar en un navegador real que el `<style>` llega al DOM principal.
- **Solución aplicada:** `baseFontSize = 20` en `[theme]` de `.streamlit/config.toml` (el valor por defecto de Streamlit es 16; se probó primero 18). Sube el tamaño de letra de **toda la app**, no solo del menú — no hay forma de limitarlo solo al lateral con las herramientas disponibles. El usuario lo está probando; si no convence, volver al valor por defecto (quitar la línea `baseFontSize`) en vez de seguir subiendo.

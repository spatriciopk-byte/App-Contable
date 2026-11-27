"""URLs y selectores del portal SRI en Línea: el único lugar donde viven (security/CR-004).

Valores observados en el LAB-002; si el portal cambia, se corrige aquí y en ningún otro archivo.
Las listas de selectores son candidatos en orden de preferencia: se usa el primero visible.
"""

PROFILE_URL = "https://srienlinea.sri.gob.ec/sri-en-linea/contribuyente/perfil"
RECEIVED_VOUCHERS_URL = (
    "https://srienlinea.sri.gob.ec/tuportal-internet/accederAplicacion.jspa"
    "?redireccion=57&idGrupo=55"
)

# Formulario de inicio de sesión
LOGIN_USER_SELECTORS = ("#usuario", "input[name='usuario']")
LOGIN_PASSWORD_SELECTORS = ("#password", "input[type='password']")
LOGIN_SUBMIT_SELECTORS = ("#kc-login", "button[type='submit']")

# Consulta «Comprobantes electrónicos recibidos»
YEAR_SELECTOR = "[id='frmPrincipal:ano']"
MONTH_SELECTOR = "[id='frmPrincipal:mes']"
DAY_SELECTOR = "[id='frmPrincipal:dia']"
VOUCHER_TYPE_SELECTOR = "[id='frmPrincipal:cmbTipoComprobante']"
SEARCH_BUTTON_SELECTOR = "[id='frmPrincipal:btnBuscar']"
DOWNLOAD_LINK_SELECTOR = "[id='frmPrincipal:lnkTxtlistado']"

# Contenedores habituales de mensajes en páginas PrimeFaces/JSF
MESSAGES_SELECTOR = ".ui-messages, .ui-message, .ui-growl-message, [id*='mensaje'], [id*='Mensaje']"

# Texto de los avisos del portal (banner amarillo): «Captcha incorrecta», «No existen datos…»
MESSAGE_TEXT_SELECTOR = (
    ".ui-messages-info-summary, .ui-messages-warn-summary, "
    ".ui-messages-error-summary, .ui-messages-fatal-summary"
)

# Desafío visible del captcha (reCAPTCHA). LAB-002 no llegó a ver uno: estos candidatos son los
# marcos habituales del desafío y se confirman a mano contra el portal real.
CAPTCHA_SELECTORS = (
    "iframe[src*='recaptcha/api2/bframe']",
    "iframe[title*='recaptcha challenge']",
)

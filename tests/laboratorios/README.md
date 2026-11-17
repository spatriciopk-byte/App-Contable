# Laboratorios (pruebas de concepto)

Un **laboratorio** es un experimento corto para responder una pregunta técnica **antes** de escribir código de producción: "¿el web service del SRI devuelve el XML con solo la clave?", "¿Playwright puede bajar el reporte .txt con Edge?", "¿cuánto tarda descargar 500 comprobantes?".

## Reglas

1. **No es código de producción.** pytest no los ejecuta, Ruff y mypy no los revisan y no cuentan para la cobertura.
2. **Nada de `src/` depende de un laboratorio.** Cuando un laboratorio funciona, su aprendizaje se **reescribe** en `src/` con pruebas, siguiendo los estándares. No se copia ni se importa el script.
3. **Cada laboratorio vive en su carpeta** `LAB-XXX-slug/` (numeración secuencial de 3 dígitos, slug en minúsculas con guiones) con:
   - `README.md` — basado en [`_plantilla/README.md`](_plantilla/README.md): pregunta, hipótesis, cómo ejecutarlo, resultado y conclusión.
   - Uno o más scripts `.py` comentados en español.
   - `salida/` (opcional) — resultados generados; **está ignorada por git** porque puede contener datos reales.
4. **Nunca versionar credenciales ni datos reales** de contribuyentes (RUC, claves, XML de clientes). Las credenciales se pasan por variables de entorno o se escriben al ejecutar.
5. **Se cierran con una conclusión:** `Viable → pasa a código` (enlazar la historia o tarea que lo implementa), `Viable con ajustes` o `Descartado` (y por qué). Un laboratorio descartado **no se borra**: documenta lo que no funcionó.

## Cómo ejecutar uno

```powershell
.venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py <clave_de_acceso>
```

## Índice

| ID | Pregunta | Estado | Conclusión |
|---|---|---|---|
| [LAB-001](LAB-001-web-service-autorizacion/README.md) | ¿Con solo la clave de acceso, el web service público del SRI devuelve el XML autorizado? | En curso | — |
| [LAB-002](LAB-002-portal-comprobantes-recibidos/README.md) | ¿Qué filtros tiene la consulta de comprobantes recibidos del portal y qué formato tiene el listado .txt? | Viable → pasa a código | Listado por tabulaciones (Latin-1, 12 columnas), filtro por fecha de emisión, reCAPTCHA invisible y códigos de tipo propios del portal. |
| [LAB-003](LAB-003-prueba-integral/README.md) | ¿El flujo completo portal → claves → web service → XML funciona de punta a punta para un período real? | Viable → pasa a código | 87 de 87 claves `AUTORIZADO` con importes coincidentes en la corrida completa. |

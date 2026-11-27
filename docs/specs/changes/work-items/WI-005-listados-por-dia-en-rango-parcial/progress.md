# Progreso: WI-005 — Listados día por día en rango parcial

| Unidad | Estado |
|--------|--------|
| WI-005 | Done |

**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```text
~ src/sri_descargas/application/use_cases/fetch_voucher_listings.py
~ src/sri_descargas/domain/voucher_listing.py
~ tests/unit/test_fetch_voucher_listings.py
~ tests/unit/test_voucher_listing.py
```

**Decisiones adicionales:**
- Un rango que termina hoy o después pide «Todos» en el mes actual aunque empiece después del día 1; lo anterior al día inicial se informa como fuera de rango, como hasta ahora.
- Si se cancela entre consultas diarias, se conserva y se guarda lo ya obtenido del mes.
- Pruebas existentes de rango parcial se ajustaron al nuevo comportamiento.

**Verificación:** pytest (1042 pasan, cobertura 99,3 %), Ruff, mypy y `scripts/arch/verify.py` en verde (1 aviso previo CR-006).

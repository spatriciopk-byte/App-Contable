"""Pruebas unitarias de la lista blanca: coincidencias exactas, hosts con puerto y validación."""

import pytest

from sri_descargas.domain.allowlist import (
    DOMAINS_LOCATION,
    HOSTS_LOCATION,
    ORIGINS_LOCATION,
    Allowlist,
    AllowlistError,
    host_without_port,
)


@pytest.mark.tc("WI-003/TC-001")
def test_origen_listado_se_permite_y_el_no_listado_no() -> None:
    allowlist = Allowlist(allowed_origins=("http://localhost:3000", "http://localhost:4000"))

    assert allowlist.is_origin_allowed("http://localhost:3000")
    assert allowlist.is_origin_allowed("http://localhost:4000")
    assert not allowlist.is_origin_allowed("http://localhost:5000")


@pytest.mark.tc("WI-003/TC-002")
@pytest.mark.parametrize(
    "origin", ["https://localhost:3000", "http://localhost:3001", "http://localhost:3000/"]
)
def test_origen_con_esquema_puerto_o_barra_distintos_no_se_permite(origin: str) -> None:
    allowlist = Allowlist(allowed_origins=("http://localhost:3000",))

    assert not allowlist.is_origin_allowed(origin)


@pytest.mark.tc("WI-003/TC-001")
def test_sin_origenes_no_se_permite_ninguno() -> None:
    assert not Allowlist().is_origin_allowed("http://localhost:3000")


@pytest.mark.tc("WI-003/TC-004")
@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("localhost", "localhost"),
        ("LOCALHOST:8765", "localhost"),
        ("[::1]:8765", "::1"),
        ("::1", "::1"),
        ("  host.ejemplo  ", "host.ejemplo"),
    ],
)
def test_host_sin_puerto_normaliza_nombre_y_puerto(header: str, expected: str) -> None:
    assert host_without_port(header) == expected


@pytest.mark.tc("WI-003/TC-004")
def test_host_con_puerto_se_permite_pero_un_nombre_enganoso_no() -> None:
    allowlist = Allowlist(allowed_hosts=("localhost", "::1"))

    assert allowlist.is_host_allowed("localhost:8765")
    assert allowlist.is_host_allowed("[::1]:8765")
    assert not allowlist.is_host_allowed("localhost.evil.example.com")
    assert not allowlist.is_host_allowed("")


@pytest.mark.tc("WI-003/TC-007")
def test_dominio_se_compara_exacto_sin_distinguir_mayusculas() -> None:
    allowlist = Allowlist(allowed_domains=("Cel.SRI.gob.ec",))

    assert allowlist.is_domain_allowed("cel.sri.gob.ec")
    assert not allowlist.is_domain_allowed("sri.gob.ec")
    assert not allowlist.is_domain_allowed("otro.cel.sri.gob.ec")


@pytest.mark.tc("WI-003/TC-013")
@pytest.mark.parametrize(
    ("field", "location"),
    [
        ("allowed_origins", ORIGINS_LOCATION),
        ("allowed_hosts", HOSTS_LOCATION),
        ("allowed_domains", DOMAINS_LOCATION),
    ],
)
@pytest.mark.parametrize("entry", ["", "   "])
def test_entrada_vacia_se_rechaza_nombrando_la_lista(field: str, location: str, entry: str) -> None:
    with pytest.raises(AllowlistError, match=r"\[.+\] allowed_\w+: no se admiten entradas vacías"):
        Allowlist(**{field: ("valido", entry)})
    with pytest.raises(AllowlistError) as error:
        Allowlist(**{field: (entry,)})
    assert location in str(error.value)


@pytest.mark.tc("WI-003/TC-014")
@pytest.mark.parametrize(
    ("field", "location"),
    [
        ("allowed_origins", ORIGINS_LOCATION),
        ("allowed_hosts", HOSTS_LOCATION),
        ("allowed_domains", DOMAINS_LOCATION),
    ],
)
def test_comodin_se_rechaza_en_las_tres_listas(field: str, location: str) -> None:
    with pytest.raises(AllowlistError) as error:
        Allowlist(**{field: ("*",)})

    assert location in str(error.value)
    assert "comodín" in str(error.value)


@pytest.mark.tc("WI-003/TC-013")
def test_lista_vacia_de_origenes_es_valida() -> None:
    assert Allowlist(allowed_origins=()).allowed_origins == ()

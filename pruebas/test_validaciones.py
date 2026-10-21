from raya.validaciones import (clabe_valida, curp_valida, digito_verificador_clabe,
                               digito_verificador_curp, digito_verificador_nss, nss_valido, rfc_valido)


def test_rfc_de_pruebas_del_sat():
    # El SAT publica este RFC para pruebas de CFDI: debe salir válido.
    assert rfc_valido("EKU9003173C9")
    assert not rfc_valido("EKU9003173C8")      # un solo carácter mal
    assert not rfc_valido("EKU9013173C9")      # mes 13 no existe


def test_rfc_teocintle():
    assert rfc_valido("MHT150312QK8")


def test_curp_digito_verificador():
    base = "GOLS900115HPLNPR0"              # 17 caracteres con formato de CURP
    curp = base + digito_verificador_curp(base)
    assert curp_valida(curp)
    assert not curp_valida(curp[:-1] + str((int(curp[-1]) + 1) % 10))


def test_nss_luhn():
    nss = "1234567890" + digito_verificador_nss("1234567890")
    assert nss_valido(nss)
    assert not nss_valido(nss[:-1] + str((int(nss[-1]) + 1) % 10))


def test_clabe():
    base = "01218000123456789"
    clabe = base + digito_verificador_clabe(base)
    assert clabe_valida(clabe)
    assert clabe_valida(clabe, "012")
    assert not clabe_valida(clabe, "002")      # no es de ese banco
    assert not clabe_valida(clabe[:-1] + str((int(clabe[-1]) + 1) % 10))

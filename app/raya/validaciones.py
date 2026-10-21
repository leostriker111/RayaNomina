"""
Validación de identificadores oficiales mexicanos con su dígito verificador.

Un DÍGITO VERIFICADOR es un número que se calcula con los demás caracteres. Si
alguien se equivoca al teclear un solo carácter, el cálculo ya no coincide y el
error se detecta antes de guardar. Es lo mismo que hace el último número de una
tarjeta de crédito.

    rfc_valido("MHT150312QK8")      -> True     (persona moral, 12)
    curp_valida("...")              -> True / False
    nss_valido("12345678903")       -> True / False
    clabe_valida("002180...")       -> True / False
"""
import re
from datetime import date

# Valor de cada carácter para el dígito verificador del RFC (algoritmo del SAT)
_VALORES_RFC = {caracter: posicion for posicion, caracter in
                enumerate("0123456789ABCDEFGHIJKLMN&OPQRSTUVWXYZ Ñ")}

# Valor de cada carácter para el dígito verificador de la CURP (RENAPO)
_VALORES_CURP = {caracter: posicion for posicion, caracter in
                 enumerate("0123456789ABCDEFGHIJKLMNÑOPQRSTUVWXYZ")}


def _fecha_valida(aammdd):
    """Las 6 cifras de fecha del RFC/CURP deben ser un día que exista (no 31 de febrero)."""
    anio, mes, dia = int(aammdd[0:2]), int(aammdd[2:4]), int(aammdd[4:6])
    for siglo in (1900, 2000):
        try:
            date(siglo + anio, mes, dia)
            return True
        except ValueError:
            pass
    return False


def digito_verificador_rfc(rfc_sin_digito):
    """
    Calcula el último carácter del RFC.

    Por qué la persona moral lleva un espacio al inicio: su RFC tiene 12 caracteres
    y el de persona física 13; el algoritmo trabaja con 12 posiciones antes del
    dígito, así que a la moral (11 sin dígito) se le antepone un espacio.
    Comprobado con el RFC de pruebas del SAT: EKU9003173C9.
    """
    base = rfc_sin_digito.rjust(12)
    suma = 0
    for posicion, caracter in enumerate(base):
        suma += _VALORES_RFC[caracter] * (13 - posicion)
    resto = 11 - suma % 11
    if resto == 11:
        return "0"
    if resto == 10:
        return "A"
    return str(resto)


def rfc_valido(rfc):
    """RFC de persona física (13) o moral (12): formato, fecha y dígito verificador."""
    rfc = rfc.strip().upper()
    if not re.fullmatch(r"[A-ZÑ&]{3,4}[0-9]{6}[A-Z0-9]{3}", rfc):
        return False
    letras = 4 if len(rfc) == 13 else 3
    if not _fecha_valida(rfc[letras:letras + 6]):
        return False
    return rfc[-1] == digito_verificador_rfc(rfc[:-1])


def digito_verificador_curp(curp_17):
    """El carácter 18 de la CURP: suma ponderada de los 17 anteriores, módulo 10."""
    suma = 0
    for posicion, caracter in enumerate(curp_17):
        suma += _VALORES_CURP[caracter] * (18 - posicion)
    digito = 10 - suma % 10
    return "0" if digito == 10 else str(digito)


def curp_valida(curp):
    curp = curp.strip().upper()
    if not re.fullmatch(r"[A-Z]{4}[0-9]{6}[HMX][A-Z]{5}[A-Z0-9][0-9]", curp):
        return False
    if not _fecha_valida(curp[4:10]):
        return False
    return curp[-1] == digito_verificador_curp(curp[:17])


def digito_verificador_nss(nss_10):
    """
    El último dígito del Número de Seguridad Social es un dígito de Luhn: se doblan
    las cifras en posición impar (de izquierda a derecha, empezando en la segunda),
    se suman sus dígitos y se busca lo que falta para llegar a la siguiente decena.
    """
    suma = 0
    for posicion, caracter in enumerate(nss_10):
        cifra = int(caracter)
        if posicion % 2 == 1:
            cifra = cifra * 2
            if cifra > 9:
                cifra = cifra - 9
        suma += cifra
    return str((10 - suma % 10) % 10)


def nss_valido(nss):
    nss = nss.strip()
    if not re.fullmatch(r"[0-9]{11}", nss):
        return False
    return nss[-1] == digito_verificador_nss(nss[:10])


def digito_verificador_clabe(clabe_17):
    """
    CLABE: 3 dígitos de banco + 3 de plaza + 11 de cuenta + 1 de control.
    Control: cada cifra se multiplica por 3, 7, 1, 3, 7, 1... se toma el último
    dígito de cada producto, se suman, y el control es lo que falta para la decena.
    """
    pesos = [3, 7, 1]
    suma = 0
    for posicion, caracter in enumerate(clabe_17):
        suma += (int(caracter) * pesos[posicion % 3]) % 10
    return str((10 - suma % 10) % 10)


def clabe_valida(clabe, clave_banco=None):
    """Si se da la clave del banco, también comprueba que la CLABE sea de ese banco."""
    clabe = clabe.strip()
    if not re.fullmatch(r"[0-9]{18}", clabe):
        return False
    if clave_banco is not None and clabe[:3] != clave_banco:
        return False
    return clabe[-1] == digito_verificador_clabe(clabe[:17])

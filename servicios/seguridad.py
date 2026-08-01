import base64
import hashlib
import hmac
import secrets


class Seguridad:

    ALGORITMO = "sha256"
    ITERACIONES = 200_000
    TAMANIO_SALT = 16

    # ======================================
    # GENERAR HASH DE CONTRASEÑA
    # ======================================

    @classmethod
    def generar_hash(cls, clave):

        clave = str(clave)

        salt = secrets.token_bytes(
            cls.TAMANIO_SALT
        )

        hash_generado = hashlib.pbkdf2_hmac(
            cls.ALGORITMO,
            clave.encode("utf-8"),
            salt,
            cls.ITERACIONES
        )

        salt_base64 = base64.b64encode(
            salt
        ).decode("utf-8")

        hash_base64 = base64.b64encode(
            hash_generado
        ).decode("utf-8")

        return (
            f"pbkdf2_{cls.ALGORITMO}"
            f"${cls.ITERACIONES}"
            f"${salt_base64}"
            f"${hash_base64}"
        )

    # ======================================
    # VERIFICAR CONTRASEÑA
    # ======================================

    @classmethod
    def verificar_clave(
        cls,
        clave_ingresada,
        clave_guardada
    ):

        try:

            partes = str(
                clave_guardada
            ).split("$")

            if len(partes) != 4:
                return False

            algoritmo_texto = partes[0]
            iteraciones = int(partes[1])
            salt_base64 = partes[2]
            hash_guardado_base64 = partes[3]

            if not algoritmo_texto.startswith(
                "pbkdf2_"
            ):
                return False

            algoritmo = algoritmo_texto.replace(
                "pbkdf2_",
                ""
            )

            salt = base64.b64decode(
                salt_base64
            )

            hash_guardado = base64.b64decode(
                hash_guardado_base64
            )

            hash_ingresado = hashlib.pbkdf2_hmac(
                algoritmo,
                str(clave_ingresada).encode("utf-8"),
                salt,
                iteraciones
            )

            return hmac.compare_digest(
                hash_ingresado,
                hash_guardado
            )

        except (
            ValueError,
            TypeError,
            IndexError
        ):

            return False
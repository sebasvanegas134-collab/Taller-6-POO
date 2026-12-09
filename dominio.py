from abc import ABC, abstractmethod
import math


class ErrorVariante(Exception):
    pass


class ErrorHabilidad(Exception):
    pass


class ErrorArchivo(Exception):
    def __init__(self, personaje: str, detalle: str):
        self.personaje = personaje
        self.detalle = detalle
        super().__init__(f"[{personaje}] {detalle}")


class Habilidad(ABC):
    # Regla de índices planos (0-23):
    # - Planta dueña: indice // 6  (0: Peashooter, 1: Chomper, 2: Sunflower, 3: Cactus)
    # - Slot / Par:   (indice % 6) // 2  (0, 1 o 2)
    # - Tipo:         indice % 2 == 1  (False = base [par], True = alterna [impar])
    CLAVES_REQUERIDAS: tuple[str, ...] = ()
    CLAVES_BOOLEANAS: frozenset[str] = frozenset({"controlable", "invulnerable"})

    def __init__(self, indice: int, nombre: str, descripcion: str, estadisticas: dict):
        if isinstance(indice, int) and not isinstance(indice, bool) and 0 <= indice <= 23:
            self._indice = indice
        else:
            raise ErrorHabilidad("El índice de la habilidad debe ser un entero entre 0 y 23.")

        if isinstance(nombre, str) and nombre.strip():
            self._nombre = nombre.strip()
        else:
            raise ErrorHabilidad("El nombre de la habilidad no puede estar vacío.")

        if isinstance(descripcion, str) and descripcion.strip():
            self._descripcion = descripcion.strip()
        else:
            raise ErrorHabilidad(f"La descripción de '{self._nombre}' no puede estar vacía.")

        if not isinstance(estadisticas, dict):
            raise ErrorHabilidad("Las estadísticas de la habilidad deben ser un diccionario.")

        for clave in self.CLAVES_REQUERIDAS:
            if clave not in estadisticas:
                raise ErrorHabilidad(f"Falta el stat '{clave}' en la habilidad '{self._nombre}'.")
            valor = estadisticas[clave]
            if clave in self.CLAVES_BOOLEANAS:
                if not isinstance(valor, bool):
                    raise ErrorHabilidad(f"El stat '{clave}' de '{self._nombre}' debe ser booleano.")
            else:
                if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor):
                    raise ErrorHabilidad(f"El stat '{clave}' de '{self._nombre}' debe ser numérico finito.")

        self._estadisticas = dict(estadisticas)

    @property
    def indice(self) -> int:
        return self._indice

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def descripcion(self) -> str:
        return self._descripcion

    @property
    def estadisticas(self) -> dict:
        return dict(self._estadisticas)

    @property
    def par(self) -> int:
        return (self._indice % 6) // 2

    @property
    def es_alterna(self) -> bool:
        return self._indice % 2 == 1

    @abstractmethod
    def activar(self) -> str:
        pass


class HabilidadImpacto(Habilidad):
    CLAVES_REQUERIDAS = ("daño", "radio", "tiempo")

    def activar(self) -> str:
        daño = self._estadisticas["daño"]
        radio = self._estadisticas["radio"]
        tiempo = self._estadisticas["tiempo"]

        if daño < 0:
            tecnico = f"Haz médico: {abs(daño)} PS/s | Alcance: {radio}m | Duración: {tiempo}s"
        else:
            tecnico = f"Impacto directo: {daño} daño | Radio: {radio}m | Ventana: {tiempo}s"
        return f"{self._descripcion}\n[{tecnico}]"


class HabilidadDespliegue(Habilidad):
    CLAVES_REQUERIDAS = ("daño", "vida_entidad", "duracion", "controlable")

    def activar(self) -> str:
        daño = self._estadisticas["daño"]
        vida = self._estadisticas["vida_entidad"]
        duracion = self._estadisticas["duracion"]
        controlable = self._estadisticas["controlable"]

        if controlable:
            tecnico = f"Dron pilotable: {vida} PS | Vuelo: {duracion}s | Disparo: {daño} daño"
        elif daño < 0:
            tecnico = f"Soporte desplegable: {vida} PS | Cura: {abs(daño)} PS/pulso | {duracion}s"
        elif daño > 0:
            tecnico = f"Entidad ofensiva: {vida} PS | Daño: {daño} | Activa: {duracion}s"
        else:
            tecnico = f"Cobertura estática: {vida} PS | Duración: {duracion}s"
        return f"{self._descripcion}\n[{tecnico}]"


class HabilidadEstado(Habilidad):
    CLAVES_REQUERIDAS = ("multiplicador_velocidad", "duracion", "invulnerable")

    def activar(self) -> str:
        mult = self._estadisticas["multiplicador_velocidad"]
        duracion = self._estadisticas["duracion"]
        invulnerable = self._estadisticas["invulnerable"]

        if invulnerable:
            tecnico = f"Subterráneo invulnerable | Velocidad x{mult} | Duración: {duracion}s"
        else:
            tecnico = f"Impulso en superficie | Velocidad x{mult} | Duración: {duracion}s"
        return f"{self._descripcion}\n[{tecnico}]"


class Variante:
    def __init__(
        self,
        nombre: str,
        vida: int,
        daño: int,
        velocidad: float,
        tipo_disparo: str,
        equipadas: list[Habilidad],
    ):
        if isinstance(nombre, str) and nombre.strip():
            self._nombre = nombre.strip()
        else:
            raise ErrorVariante("El nombre de la variante no puede estar vacío.")

        if isinstance(vida, int) and not isinstance(vida, bool) and vida > 0:
            self._vida = vida
        else:
            raise ErrorVariante("La vida debe ser un número entero mayor a 0.")

        if isinstance(daño, int) and not isinstance(daño, bool) and daño >= 0:
            self._daño = daño
        else:
            raise ErrorVariante("El daño debe ser un número entero mayor o igual a 0.")

        if isinstance(velocidad, (int, float)) and not isinstance(velocidad, bool) and math.isfinite(velocidad) and velocidad > 0:
            self._velocidad = float(velocidad)
        else:
            raise ErrorVariante("La velocidad debe ser un número finito mayor a 0.")

        if isinstance(tipo_disparo, str) and tipo_disparo.strip():
            self._tipo_disparo = tipo_disparo.strip()
        else:
            raise ErrorVariante("El tipo de disparo no puede estar vacío.")

        if not isinstance(equipadas, list) or len(equipadas) != 3:
            raise ErrorHabilidad("Cada variante debe tener exactamente 3 habilidades equipadas.")

        id_planta_ref = None
        for par_esperado, hab in enumerate(equipadas):
            if not isinstance(hab, Habilidad):
                raise ErrorHabilidad("Todos los elementos equipados deben ser instancias de Habilidad.")
            if hab.par != par_esperado:
                raise ErrorHabilidad(
                    f"La habilidad '{hab.nombre}' (par {hab.par}) no corresponde al slot {par_esperado}."
                )
            planta_actual = hab.indice // 6
            if id_planta_ref is None:
                id_planta_ref = planta_actual
            elif planta_actual != id_planta_ref:
                raise ErrorHabilidad("No se pueden mezclar habilidades de distintos personajes en una variante.")

        self._equipadas: list[Habilidad] = list(equipadas)

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def vida(self) -> int:
        return self._vida

    @property
    def daño(self) -> int:
        return self._daño

    @property
    def velocidad(self) -> float:
        return self._velocidad

    @property
    def tipo_disparo(self) -> str:
        return self._tipo_disparo

    @property
    def equipadas(self) -> list[Habilidad]:
        return list(self._equipadas)

    def obtener_stats(self) -> dict:
        return {
            "nombre": self._nombre,
            "vida": self._vida,
            "daño": self._daño,
            "velocidad": self._velocidad,
            "tipo_disparo": self._tipo_disparo,
        }

    def equipar_habilidad(self, habilidad: Habilidad) -> None:
        if not isinstance(habilidad, Habilidad):
            raise ErrorHabilidad("El objeto a equipar debe ser una instancia de Habilidad.")
        if habilidad.indice // 6 != self._equipadas[0].indice // 6:
            raise ErrorHabilidad("La habilidad no pertenece a la misma clase de personaje que la variante.")
        self._equipadas[habilidad.par] = habilidad


class Personaje(ABC):
    ID_PLANTA: int = -1

    def __init__(
        self,
        nombre: str,
        descripcion: str,
        habilidades: list[Habilidad],
        variantes: list[Variante],
    ):
        if isinstance(nombre, str) and nombre.strip():
            self._nombre = nombre.strip()
        else:
            raise ErrorVariante("El nombre del personaje no puede estar vacío.")

        if isinstance(descripcion, str) and descripcion.strip():
            self._descripcion = descripcion.strip()
        else:
            raise ErrorVariante(f"La descripción de {self._nombre} no puede estar vacía.")

        if not isinstance(habilidades, list) or len(habilidades) != 6:
            raise ErrorHabilidad(f"{self._nombre} debe tener exactamente 6 habilidades.")

        inicio_rango = self.ID_PLANTA * 6
        for offset, hab in enumerate(habilidades):
            if not isinstance(hab, Habilidad) or hab.indice != inicio_rango + offset:
                raise ErrorHabilidad(
                    f"Habilidad inválida en posición {offset} para {self._nombre} "
                    f"(se esperaba índice {inicio_rango + offset})."
                )

        if not isinstance(variantes, list) or len(variantes) < 1:
            raise ErrorVariante(f"{self._nombre} debe tener al menos su variante base.")

        self._habilidades: list[Habilidad] = list(habilidades)
        self._variantes: list[Variante] = []
        for var in variantes:
            self.agregar_variante(var)

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def descripcion(self) -> str:
        return self._descripcion

    @property
    def variantes(self) -> list[Variante]:
        return list(self._variantes)

    def agregar_variante(self, variante: Variante) -> None:
        if not isinstance(variante, Variante):
            raise ErrorVariante("Solo se pueden agregar instancias de Variante.")

        if any(v.nombre.lower() == variante.nombre.lower() for v in self._variantes):
            raise ErrorVariante(f"Ya existe una variante llamada '{variante.nombre}' en {self._nombre}.")

        for hab in variante.equipadas:
            if hab.indice // 6 != self.ID_PLANTA:
                raise ErrorHabilidad(f"La habilidad '{hab.nombre}' no pertenece a {self._nombre}.")

        self._variantes.append(variante)

    def eliminar_variante(self, indice: int) -> None:
        if not isinstance(indice, int) or isinstance(indice, bool):
            raise ErrorVariante("El índice de variante debe ser un entero.")
        if indice == 0:
            raise ErrorVariante("No se puede eliminar la variante base del personaje.")
        if not (0 <= indice < len(self._variantes)):
            raise ErrorVariante("El índice de la variante a eliminar no existe.")
        self._variantes.pop(indice)

    def obtener_habilidades(self) -> list[Habilidad]:
        return list(self._habilidades)

    def equipar_en_variante(self, idx_variante: int, habilidad: Habilidad) -> None:
        if not isinstance(habilidad, Habilidad) or habilidad.indice // 6 != self.ID_PLANTA:
            raise ErrorHabilidad(f"La habilidad no corresponde a {self._nombre}.")
        if not isinstance(idx_variante, int) or isinstance(idx_variante, bool) or not (0 <= idx_variante < len(self._variantes)):
            raise ErrorVariante("Índice de variante inválido.")
        self._variantes[idx_variante].equipar_habilidad(habilidad)

    @abstractmethod
    def especialidad_tactica(self, variante: Variante) -> str:
        pass


class Peashooter(Personaje):
    ID_PLANTA = 0

    def especialidad_tactica(self, variante: Variante) -> str:
        potencial_area = round(variante.daño * 1.25 + variante.velocidad * 4, 1)
        return f"Asalto y daño en área ({variante.tipo_disparo}) — Índice ofensivo: {potencial_area}"


class Chomper(Personaje):
    ID_PLANTA = 1

    def especialidad_tactica(self, variante: Variante) -> str:
        emboscada = round(variante.daño * (variante.velocidad / 5.0), 1)
        return f"Emboscada cuerpo a cuerpo ({variante.tipo_disparo}) — Daño de flanqueo: {emboscada}"


class Sunflower(Personaje):
    ID_PLANTA = 2

    def especialidad_tactica(self, variante: Variante) -> str:
        soporte = round((variante.vida * 0.4) + (variante.velocidad * 10), 1)
        return f"Soporte médico y fuego continuo ({variante.tipo_disparo}) — Índice de asistencia: {soporte}"


class Cactus(Personaje):
    ID_PLANTA = 3

    def especialidad_tactica(self, variante: Variante) -> str:
        critico = round(variante.daño * 2.2, 1)
        return f"Francotirador y control de zona ({variante.tipo_disparo}) — Crítico estimado: {critico}"
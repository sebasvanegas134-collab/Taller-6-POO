import json
import os
import shutil
import tempfile

from dominio import (
    Cactus,
    Chomper,
    ErrorArchivo,
    ErrorHabilidad,
    ErrorVariante,
    Habilidad,
    HabilidadDespliegue,
    HabilidadEstado,
    HabilidadImpacto,
    Peashooter,
    Personaje,
    Sunflower,
    Variante,
)


class GestorPersistencia:
    CATALOGO_HABILIDADES: dict[int, dict] = {
        # --- PEASHOOTER (0 - 5) ---
        0: {
            "tipo": "impacto",
            "nombre": "Frijo-bomba",
            "descripcion": (
                "Los zombis suelen confundir el frijol picante con cerebros y corren a comérselo. "
                "Tiene una mecha corta e inflige un daño masivo a todos los zombis cercanos."
            ),
            "estadisticas": {"daño": 175, "radio": 8.0, "tiempo": 3.0},
        },
        1: {
            "tipo": "impacto",
            "nombre": "Frijo-bomba Sombrero",
            "descripcion": (
                "Actúa de forma muy similar a la Frijo-bomba estándar, pero provoca una explosión "
                "mucho más grande con mayor daño y alcance, aunque tarda un poco más en detonar."
            ),
            "estadisticas": {"daño": 250, "radio": 11.0, "tiempo": 5.0},
        },
        2: {
            "tipo": "impacto",
            "nombre": "Guisante Gatling",
            "descripcion": (
                "Permite al Lanzaguisantes enterrarse en el suelo para convertirse en una torreta fija "
                "y disparar una ráfaga rápida de 100 guisantes."
            ),
            "estadisticas": {"daño": 12, "radio": 1.0, "tiempo": 15.0},
        },
        3: {
            "tipo": "impacto",
            "nombre": "Retro Gatling",
            "descripcion": (
                "Dispara mucho más lento y tiene la mitad de munición que el Guisante Gatling normal, "
                "pero cada disparo inflige un daño considerablemente mayor."
            ),
            "estadisticas": {"daño": 22, "radio": 1.0, "tiempo": 15.0},
        },
        4: {
            "tipo": "estado",
            "nombre": "Híper",
            "descripcion": (
                "Permite al Lanzaguisantes correr a velocidades impresionantes y saltar extremadamente "
                "alto durante varios segundos."
            ),
            "estadisticas": {"multiplicador_velocidad": 1.6, "duracion": 8.0, "invulnerable": False},
        },
        5: {
            "tipo": "estado",
            "nombre": "Súper Salto Guisante",
            "descripcion": (
                "No aumenta la velocidad al correr, pero permite al Lanzaguisantes saltar aún más alto "
                "y ascender más rápido que con Híper."
            ),
            "estadisticas": {"multiplicador_velocidad": 1.15, "duracion": 8.0, "invulnerable": False},
        },
        # --- CHOMPER (6 - 11) ---
        6: {
            "tipo": "impacto",
            "nombre": "Pringue",
            "descripcion": (
                "Escupe una sustancia pegajosa que cubre a los zombis, inflige daño continuo, los "
                "ralentiza fuertemente y desactiva sus habilidades por unos segundos."
            ),
            "estadisticas": {"daño": 25, "radio": 4.5, "tiempo": 3.0},
        },
        7: {
            "tipo": "impacto",
            "nombre": "Superpringue Pegajoso",
            "descripcion": (
                "Inflige menos daño que el Pringue normal, pero inmoviliza por completo a los zombis "
                "en su sitio para que no puedan escapar."
            ),
            "estadisticas": {"daño": 10, "radio": 4.0, "tiempo": 4.0},
        },
        8: {
            "tipo": "estado",
            "nombre": "Cavar",
            "descripcion": (
                "La Planta Carnívora se sumerge bajo tierra volviéndose invulnerable mientras busca "
                "una presa para devorarla desde abajo."
            ),
            "estadisticas": {"multiplicador_velocidad": 1.35, "duracion": 7.0, "invulnerable": True},
        },
        9: {
            "tipo": "estado",
            "nombre": "Cavar Veloz",
            "descripcion": (
                "Se desplaza mucho más rápido bajo tierra que el Cavar normal, aunque tiene una "
                "duración más corta; ideal para alcanzar objetivos cercanos."
            ),
            "estadisticas": {"multiplicador_velocidad": 1.85, "duracion": 4.5, "invulnerable": True},
        },
        10: {
            "tipo": "despliegue",
            "nombre": "Pinchohierba",
            "descripcion": (
                "Coloca una trampa en el suelo que atrapa y deja indefensos a los zombis que la "
                "pisan para poder devorarlos."
            ),
            "estadisticas": {"daño": 35, "vida_entidad": 50, "duracion": 60.0, "controlable": False},
        },
        11: {
            "tipo": "despliegue",
            "nombre": "Pinchohierba Espinuda",
            "descripcion": (
                "Inflige mucho más daño a los zombis atrapados que la Pinchohierba normal, pero solo "
                "permite tener dos trampas activas a la vez."
            ),
            "estadisticas": {"daño": 70, "vida_entidad": 75, "duracion": 60.0, "controlable": False},
        },
        # --- SUNFLOWER (12 - 17) ---
        12: {
            "tipo": "impacto",
            "nombre": "Rayo Curativo",
            "descripcion": (
                "Emite un haz de luz continuo que cura constantemente a los compañeros cercanos "
                "mientras el Girasol se mantenga cerca de su objetivo."
            ),
            "estadisticas": {"daño": -15, "radio": 12.0, "tiempo": 99.0},
        },
        13: {
            "tipo": "impacto",
            "nombre": "Rayo Curativo Arcoíris",
            "descripcion": (
                "Funciona igual que el Rayo Curativo estándar restaurando salud sin tiempo de recarga, "
                "pero proyecta un brillante haz de luz multicolor."
            ),
            "estadisticas": {"daño": -15, "radio": 12.0, "tiempo": 99.0},
        },
        14: {
            "tipo": "despliegue",
            "nombre": "Planta Curativa",
            "descripcion": (
                "Planta una maceta en el suelo que genera soles curativos periódicamente para restaurar "
                "la salud de todas las plantas cercanas durante 30 segundos."
            ),
            "estadisticas": {"daño": -20, "vida_entidad": 40, "duracion": 30.0, "controlable": False},
        },
        15: {
            "tipo": "despliegue",
            "nombre": "Flor Oscura",
            "descripcion": (
                "Esta contraparte maligna se niega a curar aliados; en su lugar, dispara rápidamente "
                "láseres dañinos contra cualquier zombi que se acerque."
            ),
            "estadisticas": {"daño": 12, "vida_entidad": 40, "duracion": 30.0, "controlable": False},
        },
        16: {
            "tipo": "impacto",
            "nombre": "Rayo Solar",
            "descripcion": (
                "El Girasol se enraíza en el suelo para disparar un devastador rayo concentrado de "
                "luz solar contra los enemigos."
            ),
            "estadisticas": {"daño": 18, "radio": 1.0, "tiempo": 10.0},
        },
        17: {
            "tipo": "impacto",
            "nombre": "Rayo de Destello Solar",
            "descripcion": (
                "Se enraíza en el suelo para lanzar un rayo de energía solar mucho más potente y "
                "destructivo que el normal, aunque con menor capacidad de munición."
            ),
            "estadisticas": {"daño": 28, "radio": 1.0, "tiempo": 7.0},
        },
        # --- CACTUS (18 - 23) ---
        18: {
            "tipo": "despliegue",
            "nombre": "Papa Mina",
            "descripcion": (
                "Entierra una mina explosiva que obliga a los zombis a mirar al suelo y detona al "
                "contacto con un poderoso ¡PUM!"
            ),
            "estadisticas": {"daño": 175, "vida_entidad": 30, "duracion": 90.0, "controlable": False},
        },
        19: {
            "tipo": "despliegue",
            "nombre": "Mina Pepita de Papa",
            "descripcion": (
                "Minas más pequeñas y menos dañinas que las Papas Mina originales, pero se recargan "
                "más rápido y pueden desplegarse en mayor cantidad."
            ),
            "estadisticas": {"daño": 90, "vida_entidad": 20, "duracion": 90.0, "controlable": False},
        },
        20: {
            "tipo": "despliegue",
            "nombre": "Almena de Nuez Cáscara-rabias",
            "descripcion": (
                "Coloca una barrera defensiva de nueces que funciona como escudo y bloquea el paso "
                "de los zombis."
            ),
            "estadisticas": {"daño": 0, "vida_entidad": 200, "duracion": 45.0, "controlable": False},
        },
        21: {
            "tipo": "despliegue",
            "nombre": "Doncella de Hierro",
            "descripcion": (
                "Nueces revestidas con una pesada armadura de hierro, mucho más altas y resistentes "
                "para bloquear disparos y cubrir objetivos."
            ),
            "estadisticas": {"daño": 0, "vida_entidad": 400, "duracion": 45.0, "controlable": False},
        },
        22: {
            "tipo": "despliegue",
            "nombre": "Dron Ajo",
            "descripcion": (
                "Lanza un dron volador para vigilar a los zombis desde el cielo, atacarlos desde el "
                "aire y pedir devastadores ataques de maíz."
            ),
            "estadisticas": {"daño": 14, "vida_entidad": 25, "duracion": 30.0, "controlable": True},
        },
        23: {
            "tipo": "despliegue",
            "nombre": "Dron Alcachofa",
            "descripcion": (
                "Tiene una coraza mucho más gruesa que le otorga mayor salud para resistir más en "
                "combate, a cambio de menor potencia de fuego que el Dron Ajo."
            ),
            "estadisticas": {"daño": 9, "vida_entidad": 60, "duracion": 35.0, "controlable": True},
        },
    }

    DEFAULTS_PERSONAJES: dict[str, dict] = {
        "Peashooter": {
            "descripcion": (
                "El Lanzaguisantes siempre está en la primera línea de combate contra cualquier invasión "
                "zombi. Le gusta jugar rápido, suelto y frenético, adoptando una mentalidad de correr y "
                "disparar. Su generoso daño de área lo hace ideal para acabar con hordas de zombis."
            ),
            "variantes": [
                {
                    "nombre": "Lanzaguisantes",
                    "vida": 125,
                    "daño": 35,
                    "velocidad": 7.5,
                    "tipo_disparo": "Explosivo de área",
                    "equipadas": [0, 2, 4],
                }
            ],
        },
        "Chomper": {
            "descripcion": (
                "La Planta Carnívora es la especialista del combate cuerpo a cuerpo del equipo de las "
                "plantas. Puede excavar bajo tierra para desplazarse sigilosamente, atrapar zombis "
                "desprevenidos por la espalda y tragarlos enteros de un solo bocado."
            ),
            "variantes": [
                {
                    "nombre": "Planta Carnívora",
                    "vida": 175,
                    "daño": 75,
                    "velocidad": 7.8,
                    "tipo_disparo": "Mordisco cuerpo a cuerpo",
                    "equipadas": [6, 8, 10],
                }
            ],
        },
        "Sunflower": {
            "descripcion": (
                "El Girasol es la columna vertebral del ejército de las plantas y mantiene a sus "
                "compañeros en combate gracias a su curación superior y su personalidad radiante. "
                "Su gran velocidad y sus rayos de energía solar la convierten en el apoyo médico esencial."
            ),
            "variantes": [
                {
                    "nombre": "Girasol",
                    "vida": 110,
                    "daño": 12,
                    "velocidad": 8.0,
                    "tipo_disparo": "Pulso solar automático",
                    "equipadas": [12, 14, 16],
                }
            ],
        },
        "Cactus": {
            "descripcion": (
                "El Cactus es la especialista de largo alcance del equipo de las plantas, capaz de "
                "disparar espinas a gran velocidad contra zombis lejanos. Sus Papas Mina explosivas, "
                "sus Nueces Cáscara-rabias y su precisión la convierten en la francotiradora definitiva."
            ),
            "variantes": [
                {
                    "nombre": "Cactus",
                    "vida": 125,
                    "daño": 32,
                    "velocidad": 6.8,
                    "tipo_disparo": "Disparo de precisión",
                    "equipadas": [18, 20, 22],
                }
            ],
        },
    }

    ORDEN_PERSONAJES: tuple[str, ...] = ("Peashooter", "Chomper", "Sunflower", "Cactus")

    def __init__(self, ruta_archivo: str = "data/datos.txt", ruta_respaldo: str = "data/datos_backup.txt"):
        self._ruta_archivo = ruta_archivo
        self._ruta_respaldo = ruta_respaldo
        self._catalogo_instancias: dict[int, Habilidad] = self._construir_catalogo_habilidades()

    def _construir_catalogo_habilidades(self) -> dict[int, Habilidad]:
        mapa_clases = {
            "impacto": HabilidadImpacto,
            "despliegue": HabilidadDespliegue,
            "estado": HabilidadEstado,
        }
        instancias: dict[int, Habilidad] = {}
        for idx, info in self.CATALOGO_HABILIDADES.items():
            clase_hab = mapa_clases[info["tipo"]]
            instancias[idx] = clase_hab(
                indice=idx,
                nombre=info["nombre"],
                descripcion=info["descripcion"],
                estadisticas=info["estadisticas"],
            )
        return instancias

    def _crear_instancia_personaje(self, nombre: str, variantes: list[Variante]) -> Personaje:
        mapa_plantas = {
            "Peashooter": Peashooter,
            "Chomper": Chomper,
            "Sunflower": Sunflower,
            "Cactus": Cactus,
        }
        clase_planta = mapa_plantas[nombre]
        inicio = clase_planta.ID_PLANTA * 6
        habilidades_planta = [self._catalogo_instancias[i] for i in range(inicio, inicio + 6)]
        descripcion = self.DEFAULTS_PERSONAJES[nombre]["descripcion"]
        return clase_planta(
            nombre=nombre,
            descripcion=descripcion,
            habilidades=habilidades_planta,
            variantes=variantes,
        )

    def _construir_personaje_default(self, nombre: str) -> Personaje:
        bloque_default = self.DEFAULTS_PERSONAJES[nombre]
        variantes = []
        for var_data in bloque_default["variantes"]:
            equipadas = [self._catalogo_instancias[idx] for idx in var_data["equipadas"]]
            variantes.append(
                Variante(
                    nombre=var_data["nombre"],
                    vida=var_data["vida"],
                    daño=var_data["daño"],
                    velocidad=var_data["velocidad"],
                    tipo_disparo=var_data["tipo_disparo"],
                    equipadas=equipadas,
                )
            )
        return self._crear_instancia_personaje(nombre, variantes)

    def _validar_bloque(self, nombre: str, datos: object) -> list[Variante]:
        if not isinstance(datos, dict):
            raise ErrorArchivo(nombre, "El bloque del personaje no es un objeto JSON válido.")

        variantes_raw = datos.get("variantes")
        if not isinstance(variantes_raw, list) or len(variantes_raw) < 1:
            raise ErrorArchivo(nombre, "La lista 'variantes' está vacía o no existe.")

        nombre_base_esperado = self.DEFAULTS_PERSONAJES[nombre]["variantes"][0]["nombre"].lower()
        variantes_objetos: list[Variante] = []

        for pos, var_dict in enumerate(variantes_raw):
            if not isinstance(var_dict, dict):
                raise ErrorArchivo(nombre, f"La variante en posición {pos} no tiene formato válido.")

            claves_var = ("nombre", "vida", "daño", "velocidad", "tipo_disparo", "equipadas")
            for clave in claves_var:
                if clave not in var_dict:
                    raise ErrorArchivo(nombre, f"Falta la clave '{clave}' en la variante #{pos}.")

            if pos == 0 and str(var_dict["nombre"]).strip().lower() != nombre_base_esperado:
                raise ErrorArchivo(
                    nombre,
                    f"La variante base fue alterada (se esperaba '{nombre_base_esperado}').",
                )

            indices_hab = var_dict["equipadas"]
            if not isinstance(indices_hab, list) or len(indices_hab) != 3:
                raise ErrorArchivo(nombre, f"La variante '{var_dict['nombre']}' debe tener 3 habilidades.")

            equipadas_obj: list[Habilidad] = []
            for idx_hab in indices_hab:
                if not isinstance(idx_hab, int) or isinstance(idx_hab, bool) or idx_hab not in self._catalogo_instancias:
                    raise ErrorArchivo(nombre, f"Índice de habilidad inválido ({idx_hab}).")
                equipadas_obj.append(self._catalogo_instancias[idx_hab])

            try:
                variante_obj = Variante(
                    nombre=var_dict["nombre"],
                    vida=var_dict["vida"],
                    daño=var_dict["daño"],
                    velocidad=var_dict["velocidad"],
                    tipo_disparo=var_dict["tipo_disparo"],
                    equipadas=equipadas_obj,
                )
            except (ErrorVariante, ErrorHabilidad) as exc:
                raise ErrorArchivo(nombre, str(exc)) from exc

            variantes_objetos.append(variante_obj)

        return variantes_objetos

    def _respaldar_archivo(self) -> None:
        if os.path.exists(self._ruta_archivo):
            shutil.copy2(self._ruta_archivo, self._ruta_respaldo)

    def cargar_todo(self) -> tuple[list[Personaje], list[str]]:
        if not os.path.exists(self._ruta_archivo):
            personajes = [self._construir_personaje_default(nombre) for nombre in self.ORDEN_PERSONAJES]
            self.guardar_todo(personajes)
            return personajes, []

        try:
            with open(self._ruta_archivo, "r", encoding="utf-8") as archivo:
                contenido = json.load(archivo)
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            self._respaldar_archivo()
            personajes = [self._construir_personaje_default(nombre) for nombre in self.ORDEN_PERSONAJES]
            self.guardar_todo(personajes)
            aviso = (
                f"El archivo '{self._ruta_archivo}' tenía formato JSON inválido. "
                f"Se respaldó en '{self._ruta_respaldo}' y se restauraron los 4 personajes."
            )
            return personajes, [aviso]

        if not isinstance(contenido, dict):
            self._respaldar_archivo()
            personajes = [self._construir_personaje_default(nombre) for nombre in self.ORDEN_PERSONAJES]
            self.guardar_todo(personajes)
            aviso = (
                f"Estructura raíz inválida en '{self._ruta_archivo}'. "
                f"Se respaldó en '{self._ruta_respaldo}' y se restauraron los 4 personajes."
            )
            return personajes, [aviso]

        personajes_cargados: list[Personaje] = []
        avisos: list[str] = []
        hubo_corrupcion = False

        for nombre in self.ORDEN_PERSONAJES:
            try:
                variantes = self._validar_bloque(nombre, contenido.get(nombre))
                personaje = self._crear_instancia_personaje(nombre, variantes)
            except (ErrorArchivo, ErrorVariante, ErrorHabilidad) as exc:
                hubo_corrupcion = True
                personaje = self._construir_personaje_default(nombre)
                avisos.append(
                    f"Datos corruptos en {nombre} ({exc}). Se restauró solo este personaje a sus valores base."
                )
            personajes_cargados.append(personaje)

        if hubo_corrupcion:
            self._respaldar_archivo()
            self.guardar_todo(personajes_cargados)
            avisos.insert(0, f"Se guardó una copia del archivo original en '{self._ruta_respaldo}'.")

        return personajes_cargados, avisos

    def guardar_todo(self, personajes: list[Personaje]) -> None:
        estructura_salida: dict[str, dict] = {}
        for personaje in personajes:
            lista_vars = []
            for var in personaje.variantes:
                stats = var.obtener_stats()
                stats["equipadas"] = [hab.indice for hab in var.equipadas]
                lista_vars.append(stats)
            estructura_salida[personaje.nombre] = {"variantes": lista_vars}

        directorio = os.path.dirname(self._ruta_archivo)
        if directorio:
            os.makedirs(directorio, exist_ok=True)

        ruta_temporal = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=directorio or ".",
                prefix=".tmp_",
                suffix=".json",
                delete=False,
            ) as archivo_tmp:
                ruta_temporal = archivo_tmp.name
                json.dump(estructura_salida, archivo_tmp, ensure_ascii=False, indent=4)
                archivo_tmp.flush()
                os.fsync(archivo_tmp.fileno())
            os.replace(ruta_temporal, self._ruta_archivo)
        except Exception:
            if ruta_temporal and os.path.exists(ruta_temporal):
                os.remove(ruta_temporal)
            raise
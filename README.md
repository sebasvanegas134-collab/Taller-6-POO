<img width="736" height="310" alt="LogoUNAL" src="https://github.com/user-attachments/assets/73744e6f-1a2d-4a8e-88e1-b6811630c9cc" />

Actividad: Actividad 6 - Interfaz Gráfica y Archivos de Texto (CRUD)

Estudiante: Sebastian Vanegas Sanchez

Docente: Walter Hugo Arboleda Mazo

Asignatura: Programación Orientada a Objetos 2026-2S, Universidad Nacional de Colombia

# Menú de Personalización de Plantas (CRUD en Python)

Aplicación de escritorio desarrollada en Python con `tkinter` que recrea, a escala simplificada, la pantalla de selección y personalización del bando de las plantas en *Plants vs. Zombies: Garden Warfare*. Permite consultar, registrar, actualizar y borrar variantes de cuatro clases base (Peashooter, Chomper, Sunflower y Cactus), almacenando el estado de forma persistente en un archivo de texto estructurado en formato JSON.

Proyecto desarrollado exclusivamente con fines académicos y sin ánimo de lucro. *Plants vs. Zombies* y *Garden Warfare* son marcas registradas de Electronic Arts; esta aplicación no guarda relación oficial con dicha compañía.

## Requisitos y ejecución

- Python 3.9 o superior (desarrollado y probado en Python 3.14).
- `tkinter`: incluido en las instalaciones estándar de Python para Windows y macOS. En distribuciones Linux basadas en Debian/Ubuntu puede requerir `sudo apt install python3-tk`.
- Pillow (opcional): mejora el recorte y escalado de las hojas de sprites (`pip install pillow`). Si no está disponible, la aplicación funciona de manera nativa mediante `tkinter.PhotoImage`.

Desde la raíz del proyecto, ejecuta en Windows (utilizando el lanzador oficial para evitar conflictos con el alias de Microsoft Store):

```bash
py main.py
```

En Linux o macOS (o en entornos donde `python` apunte directamente al intérprete):

```bash
python3 main.py
```

Al arrancar, `main.py` verifica los directorios requeridos y crea `data/` y `sprites/` si no existen (en sistemas insensibles a mayúsculas como Windows opera directamente sobre la carpeta `Sprites/` del proyecto). Durante la primera ejecución, al no existir `data/datos.txt`, se genera automáticamente con los cuatro personajes y sus variantes predeterminadas. En inicios posteriores, dicho archivo se lee y valida, reescribiéndose ante cada operación de creación, actualización o eliminación.

## Estructura del proyecto

```text
main.py                      Punto de entrada y arranque de la aplicación
dominio.py                   Modelos del dominio, jerarquía de clases y excepciones
persistencia.py              Lectura, validación, respaldo y escritura en disco
interfaz.py                  Ventana principal, panel de personalización y modal de creación
data/                        Archivo datos.txt y copia de respaldo datos_backup.txt
Sprites/                     Hojas de sprites en formato PNG
PVZGW1_MENU.mdj   Diagramas de clases y casos de uso organizados en StarUML
```

## CRUD en la interfaz

| Operación | Control en la interfaz | Interfaz (`interfaz.py`) | Dominio (`dominio.py`) | Efecto en `data/datos.txt` |
|-----------|------------------------|--------------------------|------------------------|----------------------------|
| Create | Botón "+" junto al selector de variante; despliega un formulario con nombre, vida, daño, velocidad y tipo de disparo | `PanelCostumizacion.accion_create`, `ModalCrearVariante` | `Variante`, `Personaje.agregar_variante` | Añade la nueva variante al final de la colección del personaje con sus tres habilidades base asignadas |
| Read | Controles ◀ y ▶ para navegar entre variantes y botones superiores para alternar de personaje | `PanelCostumizacion.accion_read`, `cambiar_variante`, `VentanaPrincipal.seleccionar_personaje` | Propiedades de `Variante` (`vida`, `daño`, `velocidad`, `tipo_disparo`), `Personaje.especialidad_tactica`, `Habilidad.activar` | Sin cambios en disco. Despliega los objetos cargados en memoria tras la lectura inicial mediante `GestorPersistencia.cargar_todo` |
| Update | Tres botones interactivos correspondientes a las habilidades equipadas; cada clic alterna entre la habilidad base y su versión alterna | `PanelCostumizacion.accion_update` | `Personaje.equipar_en_variante`, `Variante.equipar_habilidad` | Actualiza el índice correspondiente dentro del arreglo `equipadas` de esa variante |
| Delete | Botón "Eliminar" (deshabilitado cuando está seleccionada la variante base) | `PanelCostumizacion.accion_delete` | `Personaje.eliminar_variante` | Remueve la variante seleccionada de la lista del personaje |

Después de ejecutar Create, Update o Delete, se invoca `GestorPersistencia.guardar_todo` (que serializa cada variante mediante `Variante.obtener_stats()`) para reescribir el archivo completo.

## Archivo de datos

`data/datos.txt` es un archivo de texto plano estructurado en JSON: cada personaje contiene una lista de variantes, y cada variante almacena sus atributos numéricos junto con los índices de sus tres habilidades equipadas. A modo de ejemplo (donde la segunda entrada corresponde a una variante personalizada):

```json
{
    "Peashooter": {
        "variantes": [
            {
                "nombre": "Lanzaguisantes",
                "vida": 125,
                "daño": 35,
                "velocidad": 7.5,
                "tipo_disparo": "Explosivo de área",
                "equipadas": [0, 2, 4]
            },
            {
                "nombre": "Guisante Fuego",
                "vida": 130,
                "daño": 30,
                "velocidad": 7.0,
                "tipo_disparo": "Fuego",
                "equipadas": [1, 2, 4]
            }
        ]
    },
    "Chomper": { "variantes": [ "..." ] },
    "Sunflower": { "variantes": [ "..." ] },
    "Cactus": { "variantes": [ "..." ] }
}
```

La primera posición de cada arreglo corresponde siempre a la variante base del personaje.

### Índices de habilidades

Cada personaje dispone de seis habilidades fijas organizadas en tres pares (habilidad base y versión alterna). Los índices van de 0 a 23 y se decodifican mediante las siguientes reglas:

| Dato | Cálculo |
|------|---------|
| Personaje propietario | `indice // 6` (0 Peashooter, 1 Chomper, 2 Sunflower, 3 Cactus) |
| Par (ranura en la variante) | `(indice % 6) // 2` (0, 1 o 2) |
| Versión | Base si el índice es par; alterna si es impar |

Por ejemplo, en Peashooter el par 0 agrupa los índices 0 (Frijo-bomba) y 1 (Frijo-bomba Sombrero), mientras que el par 1 corresponde a 2 (Guisante Gatling) y 3 (Retro Gatling).

El catálogo completo reside en el código (`GestorPersistencia.CATALOGO_HABILIDADES`), por lo que el archivo de texto únicamente registra qué índices están equipados sin duplicar sus estadísticas.

### Tipos de habilidad

| Clase | Estadísticas requeridas |
|-------|-------------------------|
| `HabilidadImpacto` | `daño`, `radio`, `tiempo` |
| `HabilidadDespliegue` | `daño`, `vida_entidad`, `duracion`, `controlable` |
| `HabilidadEstado` | `multiplicador_velocidad`, `duracion`, `invulnerable` |

## Reglas y validación

Las reglas de integridad se aplican directamente en los constructores del modelo de dominio, garantizando que no puedan instanciarse objetos inconsistentes ni desde el formulario ni desde el archivo de texto:

- **Nombre de variante:** cadena no vacía y única por personaje (comparación insensible a mayúsculas).
- **Atributos de combate:** `vida` debe ser un entero mayor que 0; `daño`, un entero mayor o igual que 0; `velocidad`, un número finito mayor que 0; y `tipo_disparo`, una cadena no vacía.
- **Equipamiento:** toda variante mantiene exactamente tres habilidades equipadas, una por cada par y todas pertenecientes al mismo personaje.
- **Catálogo por personaje:** cada personaje conserva exactamente seis habilidades con índices consecutivos.
- **Protección de variante base:** la variante en la posición 0 no puede eliminarse y su nombre en disco debe coincidir con el predeterminado; de lo contrario, el bloque del personaje se considera corrupto.
- **Atributos de habilidad:** deben ser valores numéricos finitos (o booleanos según el campo) e incluir todas las claves exigidas por su subclase.

El control de errores se apoya en tres excepciones propias: `ErrorVariante`, `ErrorHabilidad` y `ErrorArchivo`. La interfaz (`interfaz.py`) captura `ErrorVariante` y `ErrorHabilidad` para notificar al usuario mediante cuadros de diálogo, mientras que `ErrorArchivo` es capturada internamente por `GestorPersistencia.cargar_todo` (`persistencia.py`), que acumula las incidencias en una lista de avisos desplegada al iniciar desde `main.py` con `messagebox.showwarning`.

### Recuperación ante datos dañados

| Situación al cargar | Comportamiento del sistema |
|---------------------|----------------------------|
| No existe `datos.txt` | Se crea un archivo nuevo con los cuatro personajes y variantes base por defecto |
| JSON mal formado o raíz inválida | Se genera copia de seguridad del archivo y se restauran los cuatro personajes |
| Datos corruptos en un solo personaje | Se respalda el archivo y se restaura únicamente el personaje afectado, conservando los demás |

El respaldo se guarda en `data/datos_backup.txt`, sobrescribiendo la copia previa ante cada evento de recuperación, y la aplicación informa lo ocurrido mediante una advertencia al abrir.

Para evitar archivos truncados ante cierres inesperados, la escritura se realiza primero sobre un archivo temporal que luego reemplaza a `datos.txt` atómicamente mediante `os.replace`. Si falla el guardado en Create o Update, la interfaz revierte el cambio en memoria.

## Diseño orientado a objetos

El modelado estructural y de comportamiento del sistema se encuentra documentado en los archivos de StarUML incluidos en la raíz del proyecto (`PVZGW1_MENU.mdj`).

| Concepto | Aplicación en el proyecto |
|----------|---------------------------|
| Abstracción y herencia | `Personaje` (clase abstracta) especializada en `Peashooter`, `Chomper`, `Sunflower` y `Cactus`. `Habilidad` (clase abstracta) especializada en `HabilidadImpacto`, `HabilidadDespliegue` y `HabilidadEstado` |
| Polimorfismo | `Personaje.especialidad_tactica(variante)` y `Habilidad.activar()` producen salidas específicas según la subclase concreta invocada |
| Composición | Cada `Personaje` administra el ciclo de vida de sus variantes y de sus seis habilidades |
| Asociación | Cada `Variante` referencia tres habilidades equipadas compartidas desde el catálogo del personaje |
| Encapsulamiento | Atributos protegidos expuestos mediante propiedades (`@property`) de solo lectura; las colecciones internas se retornan como copias |
| Excepciones propias | `ErrorVariante`, `ErrorHabilidad` y `ErrorArchivo` |
| Herencia de `tkinter` | `VentanaPrincipal` (`tk.Tk`), `PanelCostumizacion` (`tk.Frame`) y `ModalCrearVariante` (`tk.Toplevel`) |
| Separación de responsabilidades | `dominio.py` es independiente de la vista y del almacenamiento; `GestorPersistencia` centraliza toda operación de E/S; la interfaz solo coordina eventos y presenta resultados |

### Decisiones de diseño

- **Validación en constructores:** impide que datos inválidos se propaguen por la aplicación y centraliza las reglas de negocio en el dominio.
- **Clase única `Variante`:** las variantes creadas por el usuario cambian sus parámetros numéricos, no su lógica de comportamiento, la cual recae en `Personaje` y `Habilidad`.
- **Tres subclases de `Habilidad`:** agrupar las 24 habilidades según su mecánica (impacto, despliegue y estado) evita crear 24 clases redundantes.
- **Catálogo fijo en código:** al ser constantes las estadísticas de las habilidades, persistir solo índices reduce el tamaño del archivo y minimiza puntos de falla.
- **JSON dentro de `.txt`:** conserva la jerarquía natural entre personajes, variantes y equipamiento utilizando el módulo estándar `json`.
- **Recuperación granular por personaje:** evita que una corrupción parcial destruya todas las variantes personalizadas del usuario.

### Convenciones y supuestos

- `velocidad` representa un indicador adimensional del ritmo de acción de la variante (mayor que 0) que interviene en el cálculo táctico.
- La especialidad táctica es una métrica calculada propia del proyecto:

| Personaje | Fórmula | Indicador mostrado |
|-----------|---------|--------------------|
| Peashooter | `daño * 1.25 + velocidad * 4` | Índice ofensivo |
| Chomper | `daño * (velocidad / 5)` | Daño de flanqueo |
| Sunflower | `vida * 0.4 + velocidad * 10` | Índice de asistencia |
| Cactus | `daño * 2.2` | Crítico estimado |

- En las habilidades, un valor negativo en `daño` representa curación; en las variantes, en cambio, se exige `daño >= 0`.
- Todas las habilidades están disponibles desde el inicio sin sistema de desbloqueo progresivo.
- Quedan fuera del alcance intencionalmente el modo jefe, los accesorios cosméticos, las mejoras de armas, las pestañas *Appearance* y *Gestures* del menú original y dependencias externas como `pygame`. La animación de los personajes se resuelve directamente con `tkinter` (`PhotoImage`), empleando Pillow únicamente de forma opcional para el recorte y escalado de sprites.

## Limitaciones conocidas

- La operación Update permite alternar las habilidades equipadas, pero no editar las estadísticas base de una variante ya creada.
- Si falla la escritura en disco durante Delete, el cambio no se revierte automáticamente en memoria; la interfaz notifica el error y el archivo se sincroniza en el siguiente guardado exitoso.
- La operación Read consulta los objetos mantenidos en memoria sin releer `datos.txt` durante la sesión.
- Las rutas relativas (`data/` y `sprites/`) se resuelven respecto al directorio de trabajo actual, por lo que el programa debe ejecutarse desde la carpeta raíz del proyecto.
- El nombre de la variante base no es editable y `datos_backup.txt` conserva únicamente la copia de la última recuperación realizada.

## Tecnologías y herramientas

- Python 3.9 o superior
- `tkinter` (`tk.Tk`, `tk.Frame`, `tk.Toplevel`, `messagebox`)
- Pillow (opcional) para procesamiento y escalado de hojas de sprites
- Biblioteca estándar de Python: `abc`, `json`, `math`, `os`, `shutil`, `tempfile`
- StarUML para el modelado de clases y casos de uso

## Créditos

- Sprites en pixel art generados con Pixellab.
- Revisión del código asistidos con Claude (Anthropic) y depuracion asistido con Antigravity (Google).
- *Plants vs. Zombies* y *Garden Warfare* son marcas registradas de Electronic Arts; este proyecto no está afiliado a ellas.
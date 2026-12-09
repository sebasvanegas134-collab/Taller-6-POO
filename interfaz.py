import tkinter as tk
from tkinter import messagebox
from dominio import ErrorHabilidad, ErrorVariante, Habilidad, Variante, Personaje
import os
try:
    from PIL import Image, ImageTk
    TIENE_PILLOW = True
except ImportError:
    TIENE_PILLOW = False
    
    
class ModalCrearVariante(tk.Toplevel):
    def __init__(self, parent, nombre_personaje: str, habilidades_base: list[Habilidad], callback_guardar):
        super().__init__(parent)
        self.title(f"Nueva Variante - {nombre_personaje}")
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self._habilidades_base = habilidades_base
        self._callback_guardar = callback_guardar
        self._crear_formulario()
        
        
    def _crear_formulario(self):
    
        tk.Label(self, text="Nombre de la variante:").grid(row=0, column=0, sticky="e", padx=(15, 8), pady=(15, 6))
        self.entry_nombre = tk.Entry(self, width=28)
        self.entry_nombre.grid(row=0, column=1, padx=(0, 15), pady=(15, 6))
        self.entry_nombre.focus()  
        
        tk.Label(self, text="Vida:").grid(row=1, column=0, sticky="e", padx=(15, 8), pady=6)
        self.entry_vida = tk.Entry(self, width=28)
        self.entry_vida.grid(row=1, column=1, padx=(0, 15), pady=6)

        tk.Label(self, text="Daño:").grid(row=2, column=0, sticky="e", padx=(15, 8), pady=6)
        self.entry_daño = tk.Entry(self, width=28)
        self.entry_daño.grid(row=2, column=1, padx=(0, 15), pady=6)

        tk.Label(self, text="Velocidad:").grid(row=3, column=0, sticky="e", padx=(15, 8), pady=6)
        self.entry_velocidad = tk.Entry(self, width=28)
        self.entry_velocidad.grid(row=3, column=1, padx=(0, 15), pady=6)

        tk.Label(self, text="Tipo de disparo:").grid(row=4, column=0, sticky="e", padx=(15, 8), pady=6)
        self.disparo = tk.Entry(self, width=28)
        self.disparo.grid(row=4, column=1, padx=(0, 15), pady=6)

        caja_datos = tk.Frame(self)
        caja_datos.grid(row=5, column=0, columnspan=2, pady=(12, 15))

        tk.Button(caja_datos, text="Guardar", width=10, command=self._confirmar_creacion).pack(side="left", padx=6)
        tk.Button(caja_datos, text="Cancelar", width=10, command=self.destroy).pack(side="left", padx=6)
        
    def _validar_inputs(self):
        nombre = self.entry_nombre.get().strip()
        vida = self.entry_vida.get().strip()
        daño = self.entry_daño.get().strip()
        velocidad = self.entry_velocidad.get().strip()
        disparo = self.disparo.get().strip()
        
        try:
            vida = int(vida)
            daño = int(daño)
            velocidad = float(velocidad.replace(",", "."))
            
        except ValueError:
            raise ErrorVariante("Vida, daño y velocidad deben ser valores numéricos.")
        return {"nombre": nombre,
                "vida": vida,
                "daño" : daño,
                "velocidad" : velocidad,
                "tipo_disparo" : disparo
                }
    def _confirmar_creacion(self)->None:
        try:
            datos = self._validar_inputs()
            nueva = Variante(nombre=datos["nombre"], vida=datos["vida"], daño=datos["daño"], velocidad=datos["velocidad"], tipo_disparo=datos["tipo_disparo"], equipadas=self._habilidades_base)
            
            self._callback_guardar(nueva)
            
            self.destroy()
            
        except (ErrorVariante, ErrorHabilidad) as error:
            messagebox.showerror("Error en variante", str(error), parent=self)
        except OSError as error:
            messagebox.showerror("Error al guardar", f"No se pudo guardar la variante:\n{error}", parent=self)
            
class PanelCostumizacion(tk.Frame):
    def __init__(self, parent, personaje_inicial: Personaje, callback_persistir):
        super().__init__(parent, bd=2, relief="groove", padx=15, pady=15)
        self._personaje = personaje_inicial
        self._callback_persistir = callback_persistir
        self._idx_variante = 0
        
        self._crear_widgets()
        self.accion_read()
        
    def cambiar_personaje(self, nuevo_personaje: Personaje)->None:
        self._personaje = nuevo_personaje
        self._idx_variante = 0
        self.accion_read()
        
    def _crear_widgets(self):
        seleccion = tk.Frame(self)
        seleccion.pack(fill="x", pady=6)
        
        tk.Button(seleccion, text="◀", width=3, command=lambda: self.cambiar_variante(-1)).pack(side="left", padx=4)

        self._lbl_variante = tk.Label(seleccion, text="", font=("Arial", 11, "bold"), width=24)
        self._lbl_variante.pack(side="left", padx=6)
        
        tk.Button(seleccion, text="▶", width=3, command=lambda: self.cambiar_variante(1)).pack(side="left", padx=4)
        
        tk.Button(seleccion, text="+", width=3, command=self.accion_create).pack(side="left", padx=(12, 4))

        self._btn_eliminar = tk.Button(seleccion, text="Eliminar", command=self.accion_delete)
        self._btn_eliminar.pack(side="left", padx=4)
        
        
        estadisticas = tk.Frame(self, bd=1, relief="sunken", padx=10, pady=8)
        estadisticas.pack(fill="x", pady=6)

        self._lbl_stats = tk.Label(estadisticas, text="", font=("Arial", 10))
        self._lbl_stats.pack(anchor="w", pady=2)

        self._lbl_especialidad = tk.Label(estadisticas, text="", font=("Arial", 9, "italic"), wraplength=440, justify="left")
        self._lbl_especialidad.pack(anchor="w", pady=2)
        habilidades = tk.Frame(self)
        habilidades.pack(fill="x", pady=6)

        fila_botones = tk.Frame(habilidades)
        fila_botones.pack(fill="x")

        self._botones_habilidades: list[tk.Button] = []
        for par in range(3):
            btn = tk.Button(fila_botones, text="", command=lambda p=par: self.accion_update(p))
            btn.pack(side="left", expand=True, fill="x", padx=4)
            self._botones_habilidades.append(btn)

        self._lbl_desc_habilidades = tk.Label(habilidades, text="", justify="left", wraplength=450)
        self._lbl_desc_habilidades.pack(anchor="w", pady=(8, 0))
        
    def cambiar_variante(self, delta:int):
        self._idx_variante = (self._idx_variante + delta) % len(self._personaje.variantes)
        
        self.accion_read()
        
    def accion_read(self):
        var_actual = self._personaje.variantes[self._idx_variante] 
        
        self._lbl_variante.config(text=var_actual.nombre)
        
        self._lbl_stats.config(
            text=f"Vida: {var_actual.vida} | Daño: {var_actual.daño} | Velocidad: {var_actual.velocidad} | Disparo: {var_actual.tipo_disparo}"
        )
        
        self._lbl_especialidad.config(text=self._personaje.especialidad_tactica(var_actual))
        
        for btn, habilidad in zip(self._botones_habilidades, var_actual.equipadas):
            btn.config(text=habilidad.nombre)
            
        descripciones = "\n".join(habilidad.activar() for habilidad in var_actual.equipadas)
        self._lbl_desc_habilidades.config(text=descripciones)
        
        estado = "disabled" if self._idx_variante ==0 else "normal"
        self._btn_eliminar.config(state=estado)
    
    def accion_create(self)->None:
        total_hab_plantas = self._personaje.obtener_habilidades()        
        HabBase = [total_hab_plantas[0], total_hab_plantas[2], total_hab_plantas[4]]
        
        def _guardar_nueva(nueva: Variante)->None:
            self._personaje.agregar_variante(nueva)
            try:
                self._callback_persistir()
            except OSError:
                self._personaje.eliminar_variante(len(self._personaje.variantes) - 1)
                raise
            self._idx_variante = len(self._personaje.variantes) - 1
            self.accion_read()
            
        ModalCrearVariante(self, self._personaje.nombre, HabBase, _guardar_nueva)
        
    def accion_update(self, par: int) -> None:
        total_hab_plantas = self._personaje.obtener_habilidades()
        var_actual = self._personaje.variantes[self._idx_variante]
        hab_equipada = var_actual.equipadas[par]

        indice_opuesto = par * 2 if hab_equipada.es_alterna else par * 2 + 1
        hab_opuesta = total_hab_plantas[indice_opuesto]

        try:
            self._personaje.equipar_en_variante(self._idx_variante, hab_opuesta)
            try:
                self._callback_persistir()
            except OSError as error:
                self._personaje.equipar_en_variante(self._idx_variante, hab_equipada)
                messagebox.showerror("Error al guardar", f"No se pudo guardar el cambio:\n{error}", parent=self)
                return
            self.accion_read()
        except (ErrorHabilidad, ErrorVariante) as error:
            messagebox.showerror("Error al equipar", str(error), parent=self)

    def accion_delete(self) -> None:
        try:
            self._personaje.eliminar_variante(self._idx_variante)
            self._idx_variante = max(0, self._idx_variante - 1)
            self.accion_read()
            self._callback_persistir()
        except ErrorVariante as error:
            messagebox.showerror("Error al eliminar", str(error), parent=self)
        except OSError as error:
            messagebox.showerror("Error al guardar", f"La variante se quitó de memoria, pero falló el guardado:\n{error}", parent=self)
            
class VentanaPrincipal(tk.Tk):
    COLORES_PLANTA = {
        "Peashooter": "#4CAF50",
        "Chomper": "#9C27B0",
        "Sunflower": "#FBC02D",
        "Cactus": "#2E7D32",
    }

    SPRITES_PLANTA = {
        "Peashooter": {
            "archivo": "pixellab-Green-peashooter-plant-warrior-1796766831181.png",
            "columnas": 4,
            "filas": 4,
        },
        "Chomper": {
            "archivo": "pixellab-Purple-venus-flytrap-monster-p-1796767055459.png",
            "columnas": 4,
            "filas": 4,
        },
        "Sunflower": {
            "archivo": "pixellab-Cute-expressive-sunflower-plan-1796767551274.png",
            "columnas": 4,
            "filas": 4,
        },
        "Cactus": {
            "archivo": "ec2cdd95f488070d8c69e42e8ca7f632.png",
            "columnas": 3,
            "filas": 2,
        },
    }

    def __init__(self, plantas: list[Personaje], gestor):
        super().__init__()
        self.title("PvZ Garden Warfare - Menú de Personalización")
        self.resizable(False, False)

        self._plantas = plantas
        self._gestor = gestor
        self._idx_planta = 0

        self._fotogramas: list = []
        self._cuadro_actual = 0
        self._id_animacion = None

        self._construir_interfaz()
        self.seleccionar_personaje(0)

    def _construir_interfaz(self) -> None:
        # Barra superior con los 4 personajes
        barra_plantas = tk.Frame(self, pady=10, padx=15)
        barra_plantas.pack(fill="x")

        self._botones_plantas: list[tk.Button] = []
        for idx, planta in enumerate(self._plantas):
            btn = tk.Button(
                barra_plantas,
                text=planta.nombre,
                width=14,
                font=("Arial", 10, "bold"),
                command=lambda i=idx: self.seleccionar_personaje(i),
            )
            btn.pack(side="left", expand=True, padx=4)
            self._botones_plantas.append(btn)

        # Contenedor principal: izquierda (sprite + bio) / derecha (PanelCostumizacion)
        zona_central = tk.Frame(self, padx=15, pady=10)
        zona_central.pack(fill="both", expand=True)

        panel_visual = tk.Frame(zona_central, width=250, padx=10, pady=10)
        panel_visual.pack(side="left", fill="y")

        self._lbl_nombre_planta = tk.Label(panel_visual, text="", font=("Arial", 14, "bold"))
        self._lbl_nombre_planta.pack(pady=(0, 8))

        self._lbl_sprite = tk.Label(panel_visual, width=180, height=180, relief="ridge", bd=2)
        self._lbl_sprite.pack(pady=6)

        self._lbl_bio_planta = tk.Label(
            panel_visual,
            text="",
            wraplength=230,
            justify="left",
            font=("Arial", 9),
        )
        self._lbl_bio_planta.pack(pady=(8, 0))

        self._panel_costumizacion = PanelCostumizacion(
            zona_central,
            personaje_inicial=self._plantas[0],
            callback_persistir=self._guardar_cambios,
        )
        self._panel_costumizacion.pack(side="right", fill="both", expand=True, padx=(10, 0))

    def seleccionar_personaje(self, indice: int) -> None:
        self._idx_planta = indice
        planta_actual = self._plantas[indice]

        for idx, btn in enumerate(self._botones_plantas):
            btn.config(relief="sunken" if idx == indice else "raised")

        self._lbl_nombre_planta.config(text=planta_actual.nombre)
        self._lbl_bio_planta.config(text=planta_actual.descripcion)
        self._cargar_sprite(planta_actual.nombre)
        self._panel_costumizacion.cambiar_personaje(planta_actual)

    def _cargar_sprite(self, nombre_planta: str) -> None:
        if self._id_animacion is not None:
            self.after_cancel(self._id_animacion)
            self._id_animacion = None

        self._fotogramas.clear()
        self._cuadro_actual = 0

        info_sprite = self.SPRITES_PLANTA.get(nombre_planta)
        ruta_png = ""
        if info_sprite:
            ruta_relativa = os.path.join("sprites", info_sprite["archivo"])
            ruta_local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sprites", info_sprite["archivo"])
            ruta_png = ruta_relativa if os.path.exists(ruta_relativa) else ruta_local

        color_fondo = self.COLORES_PLANTA.get(nombre_planta, "#607D8B")

        if info_sprite and os.path.exists(ruta_png):
            columnas = info_sprite["columnas"]
            filas = info_sprite["filas"]
            try:
                if TIENE_PILLOW:
                    with Image.open(ruta_png) as hoja:
                        hoja_rgba = hoja.convert("RGBA")
                        ancho_celda = hoja_rgba.width // columnas
                        alto_celda = hoja_rgba.height // filas
                        escala = min(160 / ancho_celda, 160 / alto_celda)
                        nuevo_ancho = max(1, int(ancho_celda * escala))
                        nuevo_alto = max(1, int(alto_celda * escala))
                        filtro_nearest = getattr(Image, "Resampling", Image).NEAREST

                        for fila in range(filas):
                            for col in range(columnas):
                                caja = (
                                    col * ancho_celda,
                                    fila * alto_celda,
                                    (col + 1) * ancho_celda,
                                    (fila + 1) * alto_celda,
                                )
                                celda = hoja_rgba.crop(caja).resize((nuevo_ancho, nuevo_alto), filtro_nearest)
                                self._fotogramas.append(ImageTk.PhotoImage(celda))
                else:
                    hoja = tk.PhotoImage(master=self, file=ruta_png)
                    ancho_celda = hoja.width() // columnas
                    alto_celda = hoja.height() // filas
                    if ancho_celda > 0 and alto_celda > 0:
                        zoom_num = 5
                        sub_den = max(1, (max(ancho_celda, alto_celda) * zoom_num + 159) // 160)
                        for fila in range(filas):
                            for col in range(columnas):
                                x1 = col * ancho_celda
                                y1 = fila * alto_celda
                                x2 = (col + 1) * ancho_celda
                                y2 = (fila + 1) * alto_celda
                                recorte = tk.PhotoImage(master=self)
                                recorte.tk.call(recorte.name, "copy", hoja.name, "-from", x1, y1, x2, y2)
                                ampliada = recorte.zoom(zoom_num, zoom_num)
                                self._fotogramas.append(ampliada.subsample(sub_den, sub_den))
            except (OSError, ValueError, tk.TclError):
                self._fotogramas.clear()

        if self._fotogramas:
            self._lbl_sprite.config(
                image=self._fotogramas[0],
                text="",
                bg="#1E1E1E",
                width=180,
                height=180,
            )
            if len(self._fotogramas) > 1:
                self._cuadro_actual = 1
                self._id_animacion = self.after(110, self._animar_sprite)
        else:
            # Placeholder visual si falta el sprite PNG o no se pudo cargar
            self._lbl_sprite.config(
                image="",
                text=f"[ Sprite {nombre_planta} ]\n({info_sprite['archivo'] if info_sprite else 'sprites/'})",
                bg=color_fondo,
                fg="white",
                font=("Arial", 10, "bold"),
                width=24,
                height=10,
            )

    def _animar_sprite(self) -> None:
        if not self._fotogramas:
            return
        self._lbl_sprite.config(image=self._fotogramas[self._cuadro_actual])
        self._cuadro_actual = (self._cuadro_actual + 1) % len(self._fotogramas)
        self._id_animacion = self.after(110, self._animar_sprite)

    def _guardar_cambios(self) -> None:
        self._gestor.guardar_todo(self._plantas)    
        
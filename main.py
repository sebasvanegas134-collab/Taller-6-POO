import os
from tkinter import messagebox

from interfaz import VentanaPrincipal
from persistencia import GestorPersistencia


def main() -> None:
    os.makedirs("data", exist_ok=True)
    os.makedirs("sprites", exist_ok=True)

    gestor = GestorPersistencia(
        ruta_archivo=os.path.join("data", "datos.txt"),
        ruta_respaldo=os.path.join("data", "datos_backup.txt"),
    )
    plantas, avisos = gestor.cargar_todo()

    app = VentanaPrincipal(plantas, gestor)
    if avisos:
        messagebox.showwarning("Recuperación de datos", "\n\n".join(avisos), parent=app)

    app.mainloop()


if __name__ == "__main__":
    main()
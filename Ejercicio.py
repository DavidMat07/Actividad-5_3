"""
Actividad 5_3 - Comparación de Optimización y Documentación en Python
======================================================================
Aplicación Tkinter que muestra en tiempo real datos de la ISS (International
Space Station) usando dos versiones: NO optimizada y OPTIMIZADA.

Autor: IES Rafael Alberti
Fecha: 10/4/2026
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import urllib.request
import json
import time
import cProfile
import pstats
import io
import threading
from datetime import datetime
import math


# ─────────────────────────────────────────────
#  VERSIÓN NO OPTIMIZADA
# ─────────────────────────────────────────────

def fetch_iss_data_unoptimized():
    """
    Obtiene la posición actual de la ISS desde la API open-notify.org.

    Versión NO optimizada: usa múltiples variables temporales innecesarias,
    bucles redundantes para procesar la respuesta y recálculos repetidos.

    Returns:
        dict: Diccionario con 'latitude', 'longitude', 'timestamp' y 'altitude_km'.
              En caso de error, devuelve valores por defecto.
    """
    try:
        url = "http://api.open-notify.org/iss-now.json"
        response = urllib.request.urlopen(url, timeout=5)
        raw_bytes = response.read()
        raw_str = raw_bytes.decode("utf-8")
        data = json.loads(raw_str)

        # Procesamiento NO optimizado: variables innecesarias y bucles redundantes
        keys_list = []
        for key in data:
            keys_list.append(key)

        position_dict = {}
        for k in keys_list:
            position_dict[k] = data[k]

        lat_str = ""
        lon_str = ""
        for k in position_dict:
            if k == "iss_position":
                for coord_key in position_dict[k]:
                    if coord_key == "latitude":
                        lat_str = position_dict[k][coord_key]
                    if coord_key == "longitude":
                        lon_str = position_dict[k][coord_key]

        lat_float = float(lat_str)
        lon_float = float(lon_str)

        # Recálculo repetido innecesario
        lat_rounded = round(lat_float, 4)
        lon_rounded = round(lon_float, 4)
        lat_rounded2 = round(lat_float, 4)  # repetido
        lon_rounded2 = round(lon_float, 4)  # repetido

        # Lista innecesaria con duplicados
        coords_list = [lat_rounded, lon_rounded, lat_rounded2, lon_rounded2]
        final_lat = coords_list[0]
        final_lon = coords_list[1]

        # Altitud aproximada calculada ineficientemente con bucle
        altitude_values = []
        for i in range(10):
            altitude_values.append(408 + math.sin(i) * 2)
        altitude = sum(altitude_values) / len(altitude_values)

        ts = data.get("timestamp", int(time.time()))

        result = {}
        result["latitude"] = final_lat
        result["longitude"] = final_lon
        result["timestamp"] = ts
        result["altitude_km"] = round(altitude, 2)
        return result

    except Exception as e:
        return {"latitude": 0.0, "longitude": 0.0,
                "timestamp": int(time.time()), "altitude_km": 408.0,
                "error": str(e)}


def calculate_speed_unoptimized(lat1, lon1, lat2, lon2):
    """
    Calcula la velocidad aproximada de la ISS entre dos posiciones.

    Versión NO optimizada: recalcula constantes en cada llamada y usa
    variables intermedias innecesarias.

    Parameters:
        lat1 (float): Latitud inicial en grados.
        lon1 (float): Longitud inicial en grados.
        lat2 (float): Latitud final en grados.
        lon2 (float): Longitud final en grados.

    Returns:
        float: Velocidad aproximada en km/s.
    """
    PI = math.pi
    PI2 = math.pi        # duplicado innecesario
    EARTH_RADIUS = 6371
    EARTH_RADIUS2 = 6371  # duplicado

    dlat = (lat2 - lat1) * PI / 180
    dlon = (lon2 - lon1) * PI2 / 180

    a_val = math.sin(dlat / 2) ** 2
    b_val = math.cos(lat1 * PI / 180)
    c_val = math.cos(lat2 * PI / 180)
    d_val = math.sin(dlon / 2) ** 2
    e_val = a_val + b_val * c_val * d_val

    f_val = 2 * math.atan2(math.sqrt(e_val), math.sqrt(1 - e_val))
    dist = EARTH_RADIUS2 * f_val
    speed = dist / 5   # 5 segundos de intervalo
    return round(speed, 3)


def profile_unoptimized():
    """
    Ejecuta fetch_iss_data_unoptimized() bajo cProfile y devuelve el informe.

    Returns:
        str: Informe de cProfile con las 8 funciones más lentas.
    """
    pr = cProfile.Profile()
    pr.enable()
    fetch_iss_data_unoptimized()
    pr.disable()

    stream = io.StringIO()
    ps = pstats.Stats(pr, stream=stream).sort_stats("cumulative")
    ps.print_stats(8)
    return stream.getvalue()


# ─────────────────────────────────────────────
#  VERSIÓN OPTIMIZADA
# ─────────────────────────────────────────────

_ISS_URL = "http://api.open-notify.org/iss-now.json"
_ALT_BASE = 408.0
_EARTH_RADIUS = 6371.0
_DEG2RAD = math.pi / 180


def fetch_iss_data_optimized():
    """
    Obtiene la posición actual de la ISS desde la API open-notify.org.

    Versión OPTIMIZADA: acceso directo al diccionario JSON, sin bucles
    redundantes ni variables intermedias innecesarias. Usa una sola
    expresión para la altitud aproximada.

    Returns:
        dict: Diccionario con 'latitude', 'longitude', 'timestamp' y 'altitude_km'.
              En caso de error devuelve valores por defecto.
    """
    try:
        with urllib.request.urlopen(_ISS_URL, timeout=5) as response:
            data = json.loads(response.read())

        pos = data["iss_position"]
        # Acceso directo sin bucles
        lat = round(float(pos["latitude"]), 4)
        lon = round(float(pos["longitude"]), 4)

        # Altitud con generador en lugar de lista completa
        altitude = _ALT_BASE + sum(
            math.sin(i) * 2 for i in range(10)
        ) / 10

        return {
            "latitude": lat,
            "longitude": lon,
            "timestamp": data["timestamp"],
            "altitude_km": round(altitude, 2),
        }
    except Exception as e:
        return {"latitude": 0.0, "longitude": 0.0,
                "timestamp": int(time.time()), "altitude_km": _ALT_BASE,
                "error": str(e)}


def calculate_speed_optimized(lat1, lon1, lat2, lon2):
    """
    Calcula la velocidad aproximada de la ISS entre dos posiciones.

    Versión OPTIMIZADA: usa constantes del módulo y evita recalcular
    conversiones múltiples veces.

    Parameters:
        lat1 (float): Latitud inicial en grados.
        lon1 (float): Longitud inicial en grados.
        lat2 (float): Latitud final en grados.
        lon2 (float): Longitud final en grados.

    Returns:
        float: Velocidad aproximada en km/s.
    """
    dlat = (lat2 - lat1) * _DEG2RAD
    dlon = (lon2 - lon1) * _DEG2RAD
    a = (math.sin(dlat / 2) ** 2
         + math.cos(lat1 * _DEG2RAD)
         * math.cos(lat2 * _DEG2RAD)
         * math.sin(dlon / 2) ** 2)
    dist = _EARTH_RADIUS * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(dist / 5, 3)


def profile_optimized():
    """
    Ejecuta fetch_iss_data_optimized() bajo cProfile y devuelve el informe.

    Returns:
        str: Informe de cProfile con las 8 funciones más lentas.
    """
    pr = cProfile.Profile()
    pr.enable()
    fetch_iss_data_optimized()
    pr.disable()

    stream = io.StringIO()
    ps = pstats.Stats(pr, stream=stream).sort_stats("cumulative")
    ps.print_stats(8)
    return stream.getvalue()


# ─────────────────────────────────────────────
#  DOCSTRINGS PARA VENTANA HELP
# ─────────────────────────────────────────────

HELP_UNOPTIMIZED = """\
fetch_iss_data_unoptimized()
────────────────────────────
Qué hace: Obtiene latitud, longitud, altitud y timestamp de la ISS.
Técnicas poco eficientes:
  • Itera sobre las claves del JSON con un bucle for innecesario.
  • Usa variables intermedias duplicadas (coords_list con 4 elementos
    cuando sólo se necesitan 2).
  • Recalcula la altitud con una lista de 10 elementos en lugar de un
    generador o una expresión directa.
  • Declara constantes matemáticas (PI, EARTH_RADIUS) repetidas.
Parámetros: ninguno.
Retorna: dict con latitude, longitude, timestamp, altitude_km.

calculate_speed_unoptimized(lat1, lon1, lat2, lon2)
───────────────────────────────────────────────────
Qué hace: Calcula la velocidad aproximada entre dos posiciones GPS.
Técnicas poco eficientes:
  • Redeclara PI y EARTH_RADIUS dentro de la función en cada llamada.
  • Variables intermedias a_val…f_val que hacen el código más verboso.
Parámetros:
  lat1, lon1 – posición anterior (grados).
  lat2, lon2 – posición actual (grados).
Retorna: float – velocidad en km/s.

profile_unoptimized()
──────────────────────
Qué hace: Ejecuta las funciones anteriores bajo cProfile.
Retorna: str – informe con las 8 funciones más costosas.
"""

HELP_OPTIMIZED = """\
fetch_iss_data_optimized()
──────────────────────────
Qué hace: Obtiene latitud, longitud, altitud y timestamp de la ISS.
Técnicas optimizadas:
  • Acceso directo al diccionario JSON sin bucles redundantes.
  • Usa context manager (with) para cerrar la conexión automáticamente.
  • Calcula la altitud con un generador (sum(... for i in ...)) evitando
    crear una lista completa en memoria.
  • Constantes (_ISS_URL, _ALT_BASE, _DEG2RAD) definidas a nivel de
    módulo para no recalcularlas en cada llamada.
Parámetros: ninguno.
Retorna: dict con latitude, longitude, timestamp, altitude_km.

calculate_speed_optimized(lat1, lon1, lat2, lon2)
─────────────────────────────────────────────────
Qué hace: Calcula la velocidad aproximada entre dos posiciones GPS.
Técnicas optimizadas:
  • Usa la constante _DEG2RAD del módulo.
  • Expresión compacta de Haversine en pocas líneas.
Parámetros:
  lat1, lon1 – posición anterior (grados).
  lat2, lon2 – posición actual (grados).
Retorna: float – velocidad en km/s.

profile_optimized()
────────────────────
Qué hace: Ejecuta las funciones anteriores bajo cProfile.
Retorna: str – informe con las 8 funciones más costosas.
"""


# ─────────────────────────────────────────────
#  INTERFAZ GRÁFICA
# ─────────────────────────────────────────────

class ISSPanel(tk.Frame):
    """
    Panel que muestra los datos de la ISS para una versión (optimizada o no).

    Parameters:
        parent (tk.Widget): Widget padre.
        title (str): Título del panel.
        fetch_fn (callable): Función de obtención de datos.
        profile_fn (callable): Función de profiling.
        help_text (str): Texto de ayuda/documentación.
        color (str): Color de acento del panel.
        tag (str): Etiqueta identificativa ('NO OPTIMIZADA' | 'OPTIMIZADA').
    """

    def __init__(self, parent, title, fetch_fn, profile_fn,
                 help_text, color, tag):
        super().__init__(parent, bg="#0d1117", bd=0)
        self.fetch_fn = fetch_fn
        self.profile_fn = profile_fn
        self.help_text = help_text
        self.color = color
        self.tag = tag

        self._prev_lat = 0.0
        self._prev_lon = 0.0
        self._running = False
        self._update_count = 0

        self._build_ui(title)

    def _build_ui(self, title):
        """Construye todos los widgets del panel."""

        # ── Encabezado ──
        header = tk.Frame(self, bg=self.color)
        header.pack(fill="x", padx=0, pady=0)

        tk.Label(
            header, text=title,
            font=("Courier New", 13, "bold"),
            fg="#0d1117", bg=self.color, pady=8
        ).pack(side="left", padx=14)

        tk.Label(
            header, text=self.tag,
            font=("Courier New", 9, "bold"),
            fg="#0d1117", bg=self.color
        ).pack(side="right", padx=14)

        # ── Datos principales ──
        data_frame = tk.Frame(self, bg="#0d1117")
        data_frame.pack(fill="x", padx=14, pady=10)

        self.lbl_lat = self._data_label(data_frame, "🌐 Latitud", "—")
        self.lbl_lon = self._data_label(data_frame, "🌐 Longitud", "—")
        self.lbl_alt = self._data_label(data_frame, "🛰  Altitud", "—")
        self.lbl_spd = self._data_label(data_frame, "⚡ Velocidad", "—")
        self.lbl_ts  = self._data_label(data_frame, "🕐 Timestamp", "—")
        self.lbl_upd = self._data_label(data_frame, "🔄 Última act.", "—")

        # ── Indicador de estado ──
        status_frame = tk.Frame(self, bg="#0d1117")
        status_frame.pack(fill="x", padx=14, pady=(0, 6))

        self.status_canvas = tk.Canvas(
            status_frame, width=14, height=14,
            bg="#0d1117", highlightthickness=0
        )
        self.status_canvas.pack(side="left")
        self._dot = self.status_canvas.create_oval(
            2, 2, 12, 12, fill="#444", outline=""
        )

        self.lbl_status = tk.Label(
            status_frame, text="  Esperando...",
            font=("Courier New", 9), fg="#888", bg="#0d1117"
        )
        self.lbl_status.pack(side="left")

        self.lbl_exec = tk.Label(
            status_frame, text="",
            font=("Courier New", 9, "bold"),
            fg=self.color, bg="#0d1117"
        )
        self.lbl_exec.pack(side="right")

        # ── Separador ──
        sep = tk.Frame(self, bg=self.color, height=1)
        sep.pack(fill="x", padx=14, pady=4)

        # ── cProfile ──
        tk.Label(
            self,
            text="▶ cProfile – Rendimiento de funciones",
            font=("Courier New", 9, "bold"),
            fg=self.color, bg="#0d1117"
        ).pack(anchor="w", padx=14, pady=(4, 0))

        self.profile_box = scrolledtext.ScrolledText(
            self, height=9,
            font=("Courier New", 8),
            bg="#161b22", fg="#8b949e",
            insertbackground=self.color,
            relief="flat", bd=0,
            highlightbackground="#30363d",
            highlightthickness=1,
            wrap="none"
        )
        self.profile_box.pack(fill="both", padx=14, pady=(0, 8))

        # ── Botones ──
        btn_frame = tk.Frame(self, bg="#0d1117")
        btn_frame.pack(fill="x", padx=14, pady=(0, 14))

        self.btn_start = tk.Button(
            btn_frame, text="▶ Iniciar",
            font=("Courier New", 10, "bold"),
            bg=self.color, fg="#0d1117",
            relief="flat", cursor="hand2",
            activebackground="#ffffff",
            command=self.start
        )
        self.btn_start.pack(side="left", padx=(0, 6))

        self.btn_stop = tk.Button(
            btn_frame, text="■ Detener",
            font=("Courier New", 10),
            bg="#21262d", fg="#8b949e",
            relief="flat", cursor="hand2",
            activebackground="#30363d",
            command=self.stop
        )
        self.btn_stop.pack(side="left", padx=(0, 6))

        tk.Button(
            btn_frame, text="? Help",
            font=("Courier New", 10),
            bg="#21262d", fg=self.color,
            relief="flat", cursor="hand2",
            activebackground="#30363d",
            command=self.show_help
        ).pack(side="right")

    def _data_label(self, parent, key, value):
        """Crea una fila clave-valor y devuelve el Label del valor."""
        row = tk.Frame(parent, bg="#0d1117")
        row.pack(fill="x", pady=1)
        tk.Label(
            row, text=f"{key}:",
            font=("Courier New", 9),
            fg="#58a6ff", bg="#0d1117", width=16, anchor="w"
        ).pack(side="left")
        lbl = tk.Label(
            row, text=value,
            font=("Courier New", 11, "bold"),
            fg="#e6edf3", bg="#0d1117", anchor="w"
        )
        lbl.pack(side="left")
        return lbl

    def start(self):
        """Inicia la actualización periódica en un hilo separado."""
        if self._running:
            return
        self._running = True
        self.btn_start.config(state="disabled")
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        """Detiene la actualización periódica."""
        self._running = False
        self.btn_start.config(state="normal")
        self.status_canvas.itemconfig(self._dot, fill="#444")
        self.lbl_status.config(text="  Detenido", fg="#555")

    def _loop(self):
        """Bucle de actualización que se ejecuta en un hilo de fondo."""
        while self._running:
            t0 = time.perf_counter()
            data = self.fetch_fn()
            elapsed = time.perf_counter() - t0

            profile_text = self.profile_fn()
            self.after(0, self._update_ui, data, elapsed, profile_text)
            time.sleep(5)

    def _update_ui(self, data, elapsed, profile_text):
        """
        Actualiza todos los widgets con los datos recibidos.

        Parameters:
            data (dict): Datos de la ISS.
            elapsed (float): Tiempo de ejecución en segundos.
            profile_text (str): Informe de cProfile.
        """
        if "error" in data:
            self.lbl_status.config(
                text=f"  Error: {data['error'][:40]}", fg="#f85149"
            )
            self.status_canvas.itemconfig(self._dot, fill="#f85149")
            return

        lat, lon = data["latitude"], data["longitude"]

        speed = 0.0
        if self._update_count > 0:
            speed = abs(calculate_speed_optimized(
                self._prev_lat, self._prev_lon, lat, lon
            ))

        self._prev_lat, self._prev_lon = lat, lon
        self._update_count += 1

        self.lbl_lat.config(text=f"{lat:+.4f}°")
        self.lbl_lon.config(text=f"{lon:+.4f}°")
        self.lbl_alt.config(text=f"{data['altitude_km']} km")
        self.lbl_spd.config(text=f"{speed:.3f} km/s")
        self.lbl_ts.config(
            text=datetime.fromtimestamp(data["timestamp"]).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )
        self.lbl_upd.config(
            text=datetime.now().strftime("%H:%M:%S")
        )

        ms = elapsed * 1000
        color = "#3fb950" if ms < 300 else ("#f0883e" if ms < 800 else "#f85149")
        self.lbl_exec.config(text=f"⏱ {ms:.1f} ms", fg=color)
        self.status_canvas.itemconfig(self._dot, fill=color)
        self.lbl_status.config(
            text=f"  Actualización #{self._update_count}", fg="#8b949e"
        )

        # Actualizar cProfile
        self.profile_box.config(state="normal")
        self.profile_box.delete("1.0", "end")
        self.profile_box.insert("end", profile_text)
        self.profile_box.config(state="disabled")

    def show_help(self):
        """Abre una ventana emergente con la documentación (docstrings)."""
        win = tk.Toplevel(self)
        win.title(f"Documentación – {self.tag}")
        win.configure(bg="#0d1117")
        win.geometry("640x460")
        win.resizable(True, True)

        tk.Label(
            win, text=f"📄 Documentación – {self.tag}",
            font=("Courier New", 12, "bold"),
            fg=self.color, bg="#0d1117", pady=10
        ).pack()

        txt = scrolledtext.ScrolledText(
            win,
            font=("Courier New", 9),
            bg="#161b22", fg="#e6edf3",
            relief="flat", bd=0,
            highlightbackground="#30363d",
            highlightthickness=1,
            wrap="word"
        )
        txt.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        txt.insert("end", self.help_text)
        txt.config(state="disabled")


class App(tk.Tk):
    """
    Ventana principal de la aplicación.

    Divide la pantalla en dos paneles (versión NO optimizada y OPTIMIZADA)
    con una barra de título central.
    """

    def __init__(self):
        super().__init__()
        self.title("ISS Tracker – Comparación de Optimización | Actividad 5_3")
        self.configure(bg="#0d1117")
        self.geometry("1200x780")
        self.minsize(900, 640)

        self._build_header()
        self._build_panels()
        self._build_footer()

    def _build_header(self):
        """Construye la barra superior con el título."""
        header = tk.Frame(self, bg="#161b22", height=52)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🛰  ISS REAL-TIME TRACKER  ·  Actividad 5_3",
            font=("Courier New", 14, "bold"),
            fg="#58a6ff", bg="#161b22"
        ).pack(side="left", padx=20, pady=12)

        tk.Label(
            header,
            text="IES Rafael Alberti · 10/4/2026",
            font=("Courier New", 9),
            fg="#484f58", bg="#161b22"
        ).pack(side="right", padx=20)

    def _build_panels(self):
        """Crea los dos paneles lado a lado con un separador."""
        container = tk.Frame(self, bg="#0d1117")
        container.pack(fill="both", expand=True, padx=8, pady=8)

        # Panel izquierdo – NO optimizado
        self.panel_left = ISSPanel(
            container,
            title="❌  Versión NO Optimizada",
            fetch_fn=fetch_iss_data_unoptimized,
            profile_fn=profile_unoptimized,
            help_text=HELP_UNOPTIMIZED,
            color="#f0883e",
            tag="NO OPTIMIZADA"
        )
        self.panel_left.pack(
            side="left", fill="both", expand=True, padx=(0, 4)
        )

        # Separador vertical
        sep = tk.Frame(container, bg="#21262d", width=2)
        sep.pack(side="left", fill="y", padx=0)

        # Panel derecho – Optimizado
        self.panel_right = ISSPanel(
            container,
            title="✔  Versión Optimizada",
            fetch_fn=fetch_iss_data_optimized,
            profile_fn=profile_optimized,
            help_text=HELP_OPTIMIZED,
            color="#3fb950",
            tag="OPTIMIZADA"
        )
        self.panel_right.pack(
            side="left", fill="both", expand=True, padx=(4, 0)
        )

    def _build_footer(self):
        """Construye la barra inferior con leyenda de colores."""
        footer = tk.Frame(self, bg="#161b22", height=30)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text="⏱ Verde < 300 ms   ·   Naranja 300-800 ms   ·   Rojo > 800 ms",
            font=("Courier New", 8),
            fg="#484f58", bg="#161b22"
        ).pack(side="left", padx=16, pady=6)

        tk.Label(
            footer,
            text="API: open-notify.org  ·  Intervalo: 5 s",
            font=("Courier New", 8),
            fg="#484f58", bg="#161b22"
        ).pack(side="right", padx=16)


# ─────────────────────────────────────────────
#  PUNTO DE ENTRADA
# ─────────────────────────────────────────────

if __name__ == "__main__":
    app = App()
    app.mainloop()
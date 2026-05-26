# -------------------------
# Funcion para animar texto de bienvenida (efecto escritura)
# -------------------------
def animar_texto(label, texto, i=0):
    if i <= len(texto):
        label.configure(text=texto[:i])
        ventana.after(100, animar_texto, label, texto, i+1)

# --------------------------
# Imports (Librerias necesarias /requeridas)
# --------------------------
import customtkinter as ctk
import threading
import time
import psutil
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import ttk
import GPUtil

# Configuración inicial de estilo
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# -------------------------
# Clase para procesos propios con barra de progreso
# -------------------------
class Proceso(threading.Thread):
    def __init__(self, frame, nombre, duracion=15):
        super().__init__()
        self.nombre = nombre
        self.duracion = duracion
        self.running = True

        # Etiqueta con nombre y estado
        self.label = ctk.CTkLabel(frame, text=f"{self.nombre} - Activo")
        self.label.pack(pady=2)

        # Barra de progreso
        self.progress = ctk.CTkProgressBar(frame, width=300)
        self.progress.pack(pady=2)
        self.progress.set(0)

    def run(self):
        progreso = 0
        paso = 1 / (self.duracion * 2)  # Avanza cada 0.5s
        while self.running and progreso <= 1:
            time.sleep(0.5)
            progreso += paso
            self.progress.set(progreso)
        if self.running:
            self.label.configure(text=f"{self.nombre} - Finalizado")

    def stop(self):
        self.running = False
        self.label.configure(text=f"{self.nombre} - Detenido")

# -------------------------
# Funciones GUI
# -------------------------
def iniciar_proceso():
    nombre = f"Proceso {len(procesos)+1}"
    p = Proceso(tab1, nombre, 15)  # Ahora se dibuja en la pestaña
    procesos.append(p)
    p.start()

def detener_proceso():
    if procesos:
        procesos[-1].stop()  # Detiene el último proceso creado

def actualizar_tabla():
    for fila in tabla.get_children():
        tabla.delete(fila)

    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            tabla.insert("", "end", values=(
                proc.info['pid'],
                proc.info['name'],
                proc.info['cpu_percent'],
                round(proc.info['memory_percent'], 2)
            ))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    ventana.after(2000, actualizar_tabla)

def actualizar_graficas():
    global last_net

    # CPU y Memoria
    cpu = psutil.cpu_percent()
    memoria = psutil.virtual_memory().percent

    # Disco C
    disco_c = psutil.disk_usage('C:\\').percent

    # Red (Wifi) → velocidad subida/bajada
    net = psutil.net_io_counters()
    bytes_sent = net.bytes_sent - last_net.bytes_sent
    bytes_recv = net.bytes_recv - last_net.bytes_recv
    last_net = net

    # Convertir a Mbps
    up_mbps = (bytes_sent * 8) / (1024*1024)
    down_mbps = (bytes_recv * 8) / (1024*1024)

    # GPU (si existe)
    try:
        gpu = GPUtil.getGPUs()[0].load * 100
    except:
        gpu = 0

    # Agregar datos
    cpu_data.append(cpu)
    mem_data.append(memoria)
    disk_data.append(disco_c)
    net_up_data.append(up_mbps)
    net_down_data.append(down_mbps)
    gpu_data.append(gpu)

    # Mantener tamaño fijo
    for lista in [cpu_data, mem_data, disk_data, net_up_data, net_down_data, gpu_data]:
        if len(lista) > 20:
            lista.pop(0)

    # Limpiar y graficar cada subplot
    ax1.clear(); ax2.clear(); ax3.clear(); ax4.clear(); ax5.clear()
    ax1.plot(cpu_data, label="CPU %", color="cyan", linewidth=1.2)
    ax2.plot(mem_data, label="Memoria %", color="lime", linewidth=1.2)
    ax3.plot(disk_data, label="Disco C %", color="orange", linewidth=1.2)
    ax4.plot(net_up_data, label="Red Subida (Mbps)", color="magenta", linewidth=1.2)
    ax4.plot(net_down_data, label="Red Bajada (Mbps)", color="blue", linewidth=1.2)
    ax5.plot(gpu_data, label="GPU %", color="red", linewidth=1.2)

    for ax in [ax1, ax2, ax3, ax4, ax5]:
        ax.legend()
        ax.grid(True, color="gray", alpha=0.3)

    # Escala uniforme para % y dinámica para red
    ax1.set_ylim(0, 100)
    ax2.set_ylim(0, 100)
    ax3.set_ylim(0, 100)
    ax5.set_ylim(0, 100)

    canvas.draw()
    ventana.after(1000, actualizar_graficas)

# -------------------------
# Ventana principal
# -------------------------
ventana = ctk.CTk()
ventana.title("Administrador de Tareas Moderno")
ventana.geometry("900x600")

# Manejo de cierre limpio
def on_closing():
    try:
        ventana.destroy()
    except:
        pass

ventana.protocol("WM_DELETE_WINDOW", on_closing)

# -------------------------
# Popup de bienvenida moderno
# -------------------------
def popup_bienvenida():
    ventana_popup = ctk.CTkToplevel(ventana)
    ventana_popup.title("Bienvenida")
    ventana_popup.geometry("650x280+400+200")
    ventana_popup.grab_set()

    # Etiqueta animada con estilo azul elegante
    titulo = ctk.CTkLabel(
        ventana_popup,
        text="",  
        font=("Segoe UI", 28, "bold"),   # Fuente moderna, legible
        text_color="#1E90FF",            # Azul elegante estilo Windows
        justify="center",
        wraplength=600                   # Ajusta el texto dentro del popup
    )
    titulo.pack(pady=30)

    # Texto animado (aparece letra por letra)
    animar_texto(
        titulo,
        "Bienvenido al panel de control de Administración \n tienes permisos totales para gestionar las tareas del sistema..."
    )

    # Botón Unico coherente con estilo
    btn = ctk.CTkButton(
        ventana_popup,
        text="Aceptar",
        command=ventana_popup.destroy,
        fg_color="#0000FF",   # Azul fuerte para resaltar
        hover_color="#00008B" # Azul más oscuro al pasar  para mejor interacción
    )
    btn.pack(pady=20)


    # Bloquear interacción con la ventana principal (modal)
    ventana_popup.grab_set()

popup_bienvenida()

# Notebook estilo moderno
notebook = ctk.CTkTabview(ventana)
notebook.pack(fill="both", expand=True)

# --- Pestaña 1: Procesos propios ---
tab1 = notebook.add("Procesos Propios")
procesos = []

btn_iniciar = ctk.CTkButton(tab1, text="Iniciar Proceso", command=iniciar_proceso, fg_color="green")
btn_iniciar.pack(pady=5)

btn_detener = ctk.CTkButton(tab1, text="Detener Proceso", command=detener_proceso, fg_color="red")
btn_detener.pack(pady=5)

# --- Pestaña 2: Procesos reales ---
tab2 = notebook.add("Procesos Reales")
columnas = ("PID", "Nombre", "CPU %", "Memoria %")
tabla = ttk.Treeview(tab2, columns=columnas, show="headings")

# Estilo para aumentar tamaño de fuente y mejorar legibilidad
style = ttk.Style()
style.configure("Treeview", font=("Segoe UI", 12))       # Filas más grandes
style.configure("Treeview.Heading", font=("Segoe UI", 13, "bold"))  # Encabezados más grandes y en negrita

tabla = ttk.Treeview(tab2, columns=columnas, show="headings")

for col in columnas:
    tabla.heading(col, text=col)
    tabla.column(col, width=150)

tabla.pack(fill="both", expand=True)

# --- Pestaña 3: Gráficas ---
tab3 = notebook.add("Gráficas")

# Listas de datos
cpu_data, mem_data, disk_data, gpu_data = [], [], [], []
net_up_data, net_down_data = [], []

# Variables para calcular velocidad de red
last_net = psutil.net_io_counters()

# Crear figura en vertical (5 filas, 1 columna)
fig, (ax1, ax2, ax3, ax4, ax5) = plt.subplots(5, 1, figsize=(15,30))
fig.tight_layout(pad=12.0)  # Separación entre gráficas

canvas = FigureCanvasTkAgg(fig, master=tab3)
canvas.get_tk_widget().pack(fill="both", expand=True)

def actualizar_graficas():
    global last_net

    # CPU y Memoria
    cpu = psutil.cpu_percent()
    memoria = psutil.virtual_memory().percent

    # Disco C
    disco_c = psutil.disk_usage('C:\\').percent

    # Red (Wifi) → velocidad subida/bajada
    net = psutil.net_io_counters()
    bytes_sent = net.bytes_sent - last_net.bytes_sent
    bytes_recv = net.bytes_recv - last_net.bytes_recv
    last_net = net

    up_mbps = (bytes_sent * 8) / (1024*1024)
    down_mbps = (bytes_recv * 8) / (1024*1024)

    # GPU
    try:
        gpu = GPUtil.getGPUs()[0].load * 100
    except:
        gpu = 0

    # Agregar datos
    cpu_data.append(cpu)
    mem_data.append(memoria)
    disk_data.append(disco_c)
    net_up_data.append(up_mbps)
    net_down_data.append(down_mbps)
    gpu_data.append(gpu)

    for lista in [cpu_data, mem_data, disk_data, net_up_data, net_down_data, gpu_data]:
        if len(lista) > 20:
            lista.pop(0)

    # Limpiar y graficar
    ax1.clear(); ax2.clear(); ax3.clear(); ax4.clear(); ax5.clear()
    ax1.plot(cpu_data, label="CPU %", color="cyan", linewidth=1.5, alpha=0.9)
    ax2.plot(mem_data, label="Memoria %", color="lime", linewidth=1.5, alpha=0.9)
    ax3.plot(disk_data, label="Disco C %", color="orange", linewidth=1.5, alpha=0.9)
    ax4.plot(net_up_data, label="Red Subida (Mbps)", color="magenta", linewidth=1.5, alpha=0.9)
    ax4.plot(net_down_data, label="Red Bajada (Mbps)", color="blue", linewidth=1.5, alpha=0.9)
    ax5.plot(gpu_data, label="GPU %", color="red", linewidth=1.5, alpha=0.9)

    # Etiquetas y escalas
    ax1.set_ylabel("Uso %"); ax1.set_ylim(0, 100)
    ax2.set_ylabel("Uso %"); ax2.set_ylim(0, 100)
    ax3.set_ylabel("Uso %"); ax3.set_ylim(0, 100)
    ax4.set_ylabel("Mbps")
    ax5.set_ylabel("Uso %"); ax5.set_ylim(0, 100)

    for ax in [ax1, ax2, ax3, ax4, ax5]:
        ax.legend()
        ax.grid(True, color="gray", alpha=0.3)

    canvas.draw()
    ventana.after(1000, actualizar_graficas)

# Iniciar actualizaciones
actualizar_tabla()
actualizar_graficas()

ventana.mainloop()










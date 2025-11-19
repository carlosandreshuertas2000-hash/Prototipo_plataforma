# plataforma_boyaca_final.py
# Prototipo completo: Plataforma Boyacá - Conexión Campesina
# Requiere: ttkbootstrap
# Ejecutar: python plataforma_boyaca_final.py

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter as tk
from tkinter import messagebox

# -------------------------
# BASE DE DATOS EN MEMORIA
# -------------------------
usuarios = []         # Cada usuario: {"nombre","rol","contacto"}
transportadores = []  # Cada transportador: {"nombre","vehiculo","placa","municipio","contacto","tarifa_km","tarifa_viaje","disponible"}
pedidos = []          # Cada pedido: {"usuario","direccion","telefono","items","total","metodo","transportador"}
# Productos: tienen id, nombre, precio, cantidad_disponible, municipio
productos_disponibles = [
    {"id": 101, "nombre": "Papa Pastusa", "precio": 1200, "cantidad": 500, "municipio": "Tunja"},
    {"id": 102, "nombre": "Papa Criolla", "precio": 1500, "cantidad": 300, "municipio": "Duitama"},
    {"id": 120, "nombre": "Tomate Chonto", "precio": 1800, "cantidad": 200, "municipio": "Sogamoso"},
    {"id": 140, "nombre": "Cebolla Larga", "precio": 900,  "cantidad": 400, "municipio": "Tunja"},
    {"id": 150, "nombre": "Arveja Verde", "precio": 2500, "cantidad": 150, "municipio": "Sogamoso"},
]

# Cantidades seleccionadas temporalmente por producto (para el carrito)
cantidades = {p["id"]: 0 for p in productos_disponibles}


# -------------------------
# APLICACIÓN PRINCIPAL
# -------------------------
class App(ttk.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Plataforma Boyacá – Conexión Campesina")
        self.geometry("1450x820")   # pantalla más grande por defecto
        self.minsize(1200, 700)

        # estado local
        self.productor_activo = None

        self.setup_ui()

    # -------------------------
    # Interfaz inicial
    # -------------------------
    def setup_ui(self):
        # Header (banner textual; puedes añadir imagen renombrada a banner.png si quieres)
        header = ttk.Frame(self, padding=10)
        header.pack(fill="x")

        ttk.Label(header,
                  text="PLATAFORMA BOYACÁ – CONEXIÓN CAMPESINA",
                  font=("Calibri", 28, "bold"),
                  bootstyle="success").pack()

        # Contenedor principal
        main = ttk.Frame(self)
        main.pack(fill="both", expand=True)

        # Sidebar
        sidebar = ttk.Frame(main, width=300, padding=20, bootstyle="secondary")
        sidebar.pack(side="left", fill="y")

        ttk.Label(sidebar, text="MENÚ", font=("Calibri", 22, "bold"), bootstyle="inverse-secondary").pack(pady=12)

        ttk.Button(sidebar, text="🧑‍🌾 Registrar Usuario", width=28, bootstyle="info",
                   command=self.registro_usuario).pack(pady=6)

        ttk.Button(sidebar, text="🚜 Registrar Transportador", width=28, bootstyle="warning",
                   command=self.registro_transportador).pack(pady=6)

        ttk.Button(sidebar, text="📦 Publicar Producto (Productor)", width=28, bootstyle="success",
                   command=self.validar_productor_para_publicar).pack(pady=6)

        # catálogo transportadores -> color WARNING (pide)
        ttk.Button(sidebar, text="🛻 Catálogo de Transportadores", width=28, bootstyle="warning",
                   command=self.catalogo_transportadores).pack(pady=6)

        # catálogo productos
        ttk.Button(sidebar, text="📦 Catálogo de Productos", width=28, bootstyle="primary",
                   command=self.mostrar_productos).pack(pady=6)

        # pedidos -> color DANGER (según pedido)
        ttk.Button(sidebar, text="🛒 Pedidos", width=28, bootstyle="danger",
                   command=self.mostrar_pedidos).pack(pady=6)

        ttk.Separator(sidebar).pack(fill="x", pady=8)
        ttk.Label(sidebar, text="Información", font=("Calibri", 12)).pack(pady=4)
        ttk.Label(sidebar, text="• Diseñado para prototipo TRL-4\n• Boyacá (ejemplo)", font=("Calibri", 10)).pack()

        ttk.Button(sidebar, text="❌ Salir", width=28, bootstyle="secondary",
                   command=self.destroy).pack(side="bottom", pady=20)

        # area principal dinámica
        self.page_area = ttk.Frame(main, padding=25)
        self.page_area.pack(fill="both", expand=True)

        # mostrar catálogo al inicio
        self.mostrar_productos()

    # -------------------------
    # limpiar página
    # -------------------------
    def clear_page(self):
        for w in self.page_area.winfo_children():
            w.destroy()

    # -------------------------
    # Registro usuario (Productor o Comprador)
    # -------------------------
    def registro_usuario(self):
        self.clear_page()
        ttk.Label(self.page_area, text="Registro de Usuario",
                  font=("Calibri", 22, "bold"), bootstyle="info").pack(pady=12)

        frame = ttk.Frame(self.page_area)
        frame.pack(pady=10)

        ttk.Label(frame, text="Nombre completo:", font=("Calibri", 14)).grid(row=0, column=0, sticky="w", pady=6)
        nombre = ttk.Entry(frame, width=48)
        nombre.grid(row=0, column=1, pady=6)

        ttk.Label(frame, text="Rol:", font=("Calibri", 14)).grid(row=1, column=0, sticky="w", pady=6)
        rol = ttk.Combobox(frame, values=["Productor", "Comprador"], width=45)
        rol.grid(row=1, column=1, pady=6)

        ttk.Label(frame, text="Teléfono / Contacto:", font=("Calibri", 14)).grid(row=2, column=0, sticky="w", pady=6)
        contacto = ttk.Entry(frame, width=48)
        contacto.grid(row=2, column=1, pady=6)

        def registrar():
            n = nombre.get().strip()
            r = rol.get().strip()
            c = contacto.get().strip()
            if not n or not r or not c:
                ttk.Label(self.page_area, text="❗ Por favor complete todos los campos.", foreground="red").pack(pady=6)
                return

            usuarios.append({"nombre": n, "rol": r, "contacto": c})
            # si es productor se marca como productor activo
            if r == "Productor":
                self.productor_activo = {"nombre": n, "contacto": c}

            # Mensaje amigable
            msg = f"¡Registro completado! Gracias por usar la plataforma 😊\nBienvenido(a), {n}."
            ttk.Label(self.page_area, text=msg, font=("Calibri", 12), bootstyle="success").pack(pady=8)
            # breve delay visual: luego volver al catálogo
            self.after(900, self.mostrar_productos)

        ttk.Button(self.page_area, text="REGISTRAR", bootstyle="success", width=18, command=registrar).pack(pady=12)

    # -------------------------
    # Registrar transportador (más datos)
    # -------------------------
    def registro_transportador(self):
        self.clear_page()
        ttk.Label(self.page_area, text="Registro de Transportador",
                  font=("Calibri", 22, "bold"), bootstyle="warning").pack(pady=12)

        frame = ttk.Frame(self.page_area)
        frame.pack(pady=6)

        ttk.Label(frame, text="Nombre completo:", font=("Calibri", 14)).grid(row=0, column=0, sticky="w", pady=6)
        nombre = ttk.Entry(frame, width=44)
        nombre.grid(row=0, column=1, pady=6)

        ttk.Label(frame, text="Tipo de vehículo:", font=("Calibri", 14)).grid(row=1, column=0, sticky="w", pady=6)
        vehiculo = ttk.Combobox(frame, values=["Camión Grande", "Camión 3 Ton", "Camioneta", "Moto Carro"], width=42)
        vehiculo.grid(row=1, column=1, pady=6)

        ttk.Label(frame, text="Placa del vehículo:", font=("Calibri", 14)).grid(row=2, column=0, sticky="w", pady=6)
        placa = ttk.Entry(frame, width=44)
        placa.grid(row=2, column=1, pady=6)

        ttk.Label(frame, text="Municipio / Ruta habitual:", font=("Calibri", 14)).grid(row=3, column=0, sticky="w", pady=6)
        municipio = ttk.Entry(frame, width=44)
        municipio.grid(row=3, column=1, pady=6)

        ttk.Label(frame, text="Contacto (teléfono):", font=("Calibri", 14)).grid(row=4, column=0, sticky="w", pady=6)
        contacto = ttk.Entry(frame, width=44)
        contacto.grid(row=4, column=1, pady=6)

        ttk.Label(frame, text="Tarifa por Km (COP):", font=("Calibri", 14)).grid(row=5, column=0, sticky="w", pady=6)
        tarifa_km = ttk.Entry(frame, width=20)
        tarifa_km.grid(row=5, column=1, sticky="w", pady=6)

        ttk.Label(frame, text="Tarifa fija por viaje (COP):", font=("Calibri", 14)).grid(row=6, column=0, sticky="w", pady=6)
        tarifa_viaje = ttk.Entry(frame, width=20)
        tarifa_viaje.grid(row=6, column=1, sticky="w", pady=6)

        ttk.Label(frame, text="Disponible ahora:", font=("Calibri", 14)).grid(row=7, column=0, sticky="w", pady=6)
        disponible_cb = ttk.Combobox(frame, values=["Sí", "No"], width=10)
        disponible_cb.grid(row=7, column=1, sticky="w", pady=6)
        disponible_cb.set("Sí")

        def registrar():
            n = nombre.get().strip()
            v = vehiculo.get().strip()
            pl = placa.get().strip()
            mun = municipio.get().strip()
            cont = contacto.get().strip()
            tkm = tarifa_km.get().strip()
            tv = tarifa_viaje.get().strip()
            disp = disponible_cb.get().strip() or "Sí"

            if not n or not v or not pl or not mun or not cont:
                ttk.Label(self.page_area, text="❗ Complete los campos obligatorios.", foreground="red").pack(pady=6)
                return

            # validar tarifas (opcionales pero si llenadas deben ser numéricas)
            try:
                tkm_val = float(tkm) if tkm else 0.0
                tv_val = float(tv) if tv else 0.0
            except:
                ttk.Label(self.page_area, text="❗ Tarifa debe ser numérica (sin símbolos).", foreground="red").pack(pady=6)
                return

            transportadores.append({
                "nombre": n,
                "vehiculo": v,
                "placa": pl,
                "municipio": mun,
                "contacto": cont,
                "tarifa_km": tkm_val,
                "tarifa_viaje": tv_val,
                "disponible": True if disp == "Sí" else False
            })

            ttk.Label(self.page_area, text="🟢 ¡Registro completado! Transportador disponible.", bootstyle="success").pack(pady=8)
            self.after(700, self.catalogo_transportadores)

        ttk.Button(self.page_area, text="REGISTRAR TRANSPORTADOR", bootstyle="success", width=28, command=registrar).pack(pady=12)

    # -------------------------
    # Catálogo de transportadores (vista)
    # -------------------------
    def catalogo_transportadores(self):
        self.clear_page()
        ttk.Label(self.page_area, text="Catálogo de Transportadores", font=("Calibri", 24, "bold"), bootstyle="warning").pack(pady=8)

        if not transportadores:
            ttk.Label(self.page_area, text="Aún no hay transportadores registrados. Regístrelos desde el menú.", font=("Calibri", 14)).pack(pady=10)
            return

        # Mostrar en lista con disponibilidad
        cont = ttk.Frame(self.page_area)
        cont.pack(fill="both", expand=True, pady=6)

        for tr in transportadores:
            frame = ttk.Frame(cont, padding=10, bootstyle="light")
            frame.pack(fill="x", pady=6)
            disp_text = "Sí" if tr["disponible"] else "No"
            ttk.Label(frame, text=f"{tr['nombre']} — {tr['vehiculo']} — Placa: {tr['placa']}", font=("Calibri", 14, "bold")).pack(anchor="w")
            ttk.Label(frame, text=f"Municipio: {tr['municipio']} | Contacto: {tr['contacto']} | Disponible: {disp_text}", font=("Calibri", 12)).pack(anchor="w")
            tarifas = f"Tarifa km: {tr['tarifa_km']} COP | Tarifa viaje: {tr['tarifa_viaje']} COP"
            ttk.Label(frame, text=tarifas, font=("Calibri", 12, "italic")).pack(anchor="w")

    # -------------------------
    # Validar que exista productor para publicar; si no, pedir registro
    # -------------------------
    def validar_productor_para_publicar(self):
        productores = [u for u in usuarios if u.get("rol") == "Productor"]
        if not productores:
            # friendly message and go to registration
            messagebox.showinfo("¡Ojo!", "Para publicar un producto debes estar registrado como Productor. Te llevamos al formulario de registro. 😊")
            self.registro_usuario()
            return
        # set productor activo al primero encontrado (puedes mejorar luego para seleccionar)
        self.productor_activo = productores[0]
        self.publicar_producto()

    # -------------------------
    # Publicar producto (solo productores)
    # -------------------------
    def publicar_producto(self):
        self.clear_page()
        ttk.Label(self.page_area, text="Publicar Producto (Productor)", font=("Calibri", 22, "bold"), bootstyle="success").pack(pady=10)

        frame = ttk.Frame(self.page_area)
        frame.pack(pady=6)

        ttk.Label(frame, text="Nombre del producto:", font=("Calibri", 14)).grid(row=0, column=0, sticky="w", pady=6)
        nombre = ttk.Entry(frame, width=48)
        nombre.grid(row=0, column=1, pady=6)

        ttk.Label(frame, text="Precio por kg (COP):", font=("Calibri", 14)).grid(row=1, column=0, sticky="w", pady=6)
        precio = ttk.Entry(frame, width=20)
        precio.grid(row=1, column=1, sticky="w", pady=6)

        ttk.Label(frame, text="Cantidad disponible (kg):", font=("Calibri", 14)).grid(row=2, column=0, sticky="w", pady=6)
        cantidad = ttk.Entry(frame, width=20)
        cantidad.grid(row=2, column=1, sticky="w", pady=6)

        ttk.Label(frame, text="Municipio del producto:", font=("Calibri", 14)).grid(row=3, column=0, sticky="w", pady=6)
        municipio = ttk.Entry(frame, width=48)
        municipio.grid(row=3, column=1, pady=6)

        def publicar():
            n = nombre.get().strip()
            pr = precio.get().strip()
            ca = cantidad.get().strip()
            mun = municipio.get().strip()

            if not n or not pr or not ca or not mun:
                ttk.Label(self.page_area, text="❗ Por favor complete todos los campos obligatorios.", foreground="red").pack(pady=6)
                return

            try:
                pr_val = int(pr)
                ca_val = int(ca)
            except:
                ttk.Label(self.page_area, text="❗ Precio y cantidad deben ser numéricos (sin símbolos).", foreground="red").pack(pady=6)
                return

            # crear ID nuevo
            max_id = max([p["id"] for p in productos_disponibles]) if productos_disponibles else 100
            nuevo_id = max_id + 1

            productos_disponibles.append({
                "id": nuevo_id,
                "nombre": n,
                "precio": pr_val,
                "cantidad": ca_val,
                "municipio": mun
            })

            cantidades[nuevo_id] = 0  # inicializa contador

            # friendly popup
            messagebox.showinfo("¡Producto publicado! 🌱", f"🧑‍🌾 {n} fue publicado con éxito por {self.productor_activo['nombre'] if self.productor_activo else 'el productor'}.\nGracias por aportar al mercado local.")
            self.mostrar_productos()

        ttk.Button(self.page_area, text="PUBLICAR PRODUCTO", bootstyle="success", width=24, command=publicar).pack(pady=12)

    # -------------------------
    # Mostrar catálogo productos (con contadores)
    # -------------------------
    def mostrar_productos(self):
        self.clear_page()
        ttk.Label(self.page_area, text="Catálogo de Productos", font=("Calibri", 24, "bold"), bootstyle="primary").pack(pady=8)

        cont = ttk.Frame(self.page_area)
        cont.pack(fill="both", expand=True, pady=8)

        # cabezales (encabezado de columnas)
        header_row = ttk.Frame(cont, padding=4)
        header_row.pack(fill="x", pady=2)
        ttk.Label(header_row, text="Producto (Municipio)", width=56, font=("Calibri", 13, "bold")).pack(side="left")
        ttk.Label(header_row, text="Disponible (kg)", width=16, font=("Calibri", 13, "bold")).pack(side="left")
        ttk.Label(header_row, text="Cantidad", width=14, font=("Calibri", 13, "bold")).pack(side="left")

        # filas de productos
        for prod in productos_disponibles:
            fila = ttk.Frame(cont, padding=8, bootstyle="light")
            fila.pack(fill="x", pady=6)

            ttk.Label(fila, text=f"{prod['nombre']} ({prod['municipio']})", width=56, font=("Calibri", 14)).pack(side="left")
            ttk.Label(fila, text=f"{prod.get('cantidad', 0)} kg", width=16, font=("Calibri", 13)).pack(side="left")

            # botones y contador
            btn_frame = ttk.Frame(fila)
            btn_frame.pack(side="left", padx=8)

            ttk.Button(btn_frame, text="-", width=3, bootstyle="danger",
                       command=lambda p=prod: self.modificar_cantidad(p, -1)).pack(side="left", padx=6)

            # etiqueta de cantidad seleccionada (dinámica)
            cantidad_label = ttk.Label(btn_frame, text=str(cantidades.get(prod["id"], 0)), font=("Calibri", 16, "bold"))
            cantidad_label.pack(side="left", padx=6)
            prod["label"] = cantidad_label  # referenciar para actualizar

            ttk.Button(btn_frame, text="+", width=3, bootstyle="success",
                       command=lambda p=prod: self.modificar_cantidad(p, 1)).pack(side="left", padx=6)

        # ver carrito
        ttk.Button(self.page_area, text="🛒 Ver Pedido", bootstyle="dark", width=18, command=self.ver_carrito).pack(pady=12)

    def modificar_cantidad(self, producto, delta):
        pid = producto["id"]
        actual = cantidades.get(pid, 0)
        nueva = max(0, actual + delta)
        # no permitir exceder la cantidad disponible
        if nueva > producto.get("cantidad", 0):
            messagebox.showinfo("Atención", "No hay suficiente stock disponible para esa cantidad.")
            return
        cantidades[pid] = nueva
        producto["label"].config(text=str(nueva))

    # -------------------------
    # Ver carrito y elegir método de entrega
    # -------------------------
    def ver_carrito(self):
        self.clear_page()
        ttk.Label(self.page_area, text="🛒 Pedido en Curso", font=("Calibri", 24, "bold"), bootstyle="dark").pack(pady=8)

        # construir lista temporal
        temp = []
        total = 0
        for p in productos_disponibles:
            c = cantidades.get(p["id"], 0)
            if c > 0:
                temp.append({"producto": p, "cantidad": c, "subtotal": c * p["precio"]})
                total += c * p["precio"]

        if not temp:
            ttk.Label(self.page_area, text="El carrito está vacío. Añade productos para crear un pedido.", font=("Calibri", 14)).pack(pady=10)
            return

        # mostrar items
        cont = ttk.Frame(self.page_area)
        cont.pack(fill="both", expand=True, pady=8)
        for item in temp:
            ttk.Label(cont, text=f"{item['producto']['nombre']} — {item['cantidad']} kg — Subtotal: ${item['subtotal']}", font=("Calibri", 14)).pack(anchor="w", pady=4)

        ttk.Label(self.page_area, text=f"TOTAL: ${total}", font=("Calibri", 20, "bold"), bootstyle="success").pack(pady=12)

        ttk.Button(self.page_area, text="Confirmar Pedido", bootstyle="success", width=22,
                   command=lambda: self.metodo_entrega(total)).pack(pady=6)
        ttk.Button(self.page_area, text="Seguir comprando", bootstyle="secondary", width=22,
                   command=self.mostrar_productos).pack(pady=6)

    # -------------------------
    # Método de entrega: retiro personal o solicitar transporte
    # -------------------------
    def metodo_entrega(self, total):
        ventana = ttk.Toplevel(self)
        ventana.title("Método de Entrega")
        ventana.geometry("420x280")
        ttk.Label(ventana, text="Seleccione el método de entrega", font=("Calibri", 16, "bold")).pack(pady=12)

        def retiro():
            ventana.destroy()
            self.confirmar_pedido(total, metodo="Retiro Personal", transportador=None)

        def solicitar():
            ventana.destroy()
            self.seleccionar_transportador(total)

        ttk.Button(ventana, text="🚶 Ir por el producto (Retiro personal)", bootstyle="success", width=36, command=retiro).pack(pady=10)
        ttk.Button(ventana, text="🚚 Solicitar transporte", bootstyle="warning", width=36, command=solicitar).pack(pady=10)

    # -------------------------
    # Seleccionar transportador disponible (si hay)
    # -------------------------
    def seleccionar_transportador(self, total):
        self.clear_page()
        ttk.Label(self.page_area, text="🚚 Seleccionar Transportador", font=("Calibri", 22, "bold"), bootstyle="warning").pack(pady=8)

        disponibles = [t for t in transportadores if t.get("disponible", True)]
        if not disponibles:
            ttk.Label(self.page_area, text="No hay transportadores disponibles en este momento. Intenta más tarde o registra uno.", font=("Calibri", 14)).pack(pady=10)
            ttk.Button(self.page_area, text="Volver al Carrito", bootstyle="secondary", command=self.ver_carrito).pack(pady=10)
            return

        # combobox para seleccionar
        opciones = [f"{t['nombre']} — {t['vehiculo']} — {t['municipio']} — Placa: {t['placa']}" for t in disponibles]
        selec = ttk.Combobox(self.page_area, values=opciones, width=80)
        selec.pack(pady=12)

        ttk.Label(self.page_area, text="Seleccione el transportador y confirme la asignación.", font=("Calibri", 12)).pack(pady=6)

        def confirmar_asignacion():
            val = selec.get().strip()
            if not val:
                ttk.Label(self.page_area, text="❗ Seleccione un transportador antes de continuar.", foreground="red").pack(pady=6)
                return
            # encontrar objeto transportador
            # compararemos por nombre+placa
            elegido = None
            for t in disponibles:
                candidate = f"{t['nombre']} — {t['vehiculo']} — {t['municipio']} — Placa: {t['placa']}"
                if candidate == val:
                    elegido = t
                    break
            if not elegido:
                ttk.Label(self.page_area, text="❗ Transportador no encontrado (intente de nuevo).", foreground="red").pack(pady=6)
                return

            # marcar no disponible
            elegido["disponible"] = False

            # Confirmar pedido con transportador asignado
            self.confirmar_pedido(total, metodo="Transporte", transportador=elegido)
            # Notificación amigable
            messagebox.showinfo("🚚 Transporte asignado", f"¡Transporte asignado con éxito! {elegido['nombre']} se encargará de la entrega. 🎉")

        ttk.Button(self.page_area, text="Asignar Transportador", bootstyle="success", command=confirmar_asignacion).pack(pady=10)
        ttk.Button(self.page_area, text="Volver al Carrito", bootstyle="secondary", command=self.ver_carrito).pack(pady=6)

    # -------------------------
    # Confirmar pedido: abrir ventana de datos del pedido
    # -------------------------
    def confirmar_pedido(self, total, metodo="Retiro Personal", transportador=None):
        # si no hay usuarios, redirigir al registro
        if not usuarios:
            messagebox.showinfo("¡Atento!", "Para confirmar un pedido debes registrarte. Te llevamos al formulario de registro. 😊")
            self.registro_usuario()
            return

        # ventana para seleccionar usuario y datos
        ventana = ttk.Toplevel(self)
        ventana.title("Confirmar Pedido - Datos de entrega")
        ventana.geometry("520x480")

        ttk.Label(ventana, text="Confirma tus datos para finalizar el pedido", font=("Calibri", 16, "bold")).pack(pady=10)
        frame = ttk.Frame(ventana, padding=12)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Seleccione usuario:", font=("Calibri", 13)).grid(row=0, column=0, sticky="w", pady=6)
        lista_nombres = [u["nombre"] for u in usuarios]
        cb_usuario = ttk.Combobox(frame, values=lista_nombres, width=45)
        cb_usuario.grid(row=0, column=1, pady=6)

        ttk.Label(frame, text="Dirección de entrega:", font=("Calibri", 13)).grid(row=1, column=0, sticky="w", pady=6)
        direccion = ttk.Entry(frame, width=47)
        direccion.grid(row=1, column=1, pady=6)

        ttk.Label(frame, text="Teléfono de contacto:", font=("Calibri", 13)).grid(row=2, column=0, sticky="w", pady=6)
        telefono = ttk.Entry(frame, width=47)
        telefono.grid(row=2, column=1, pady=6)

        # Autocompletar teléfono al seleccionar usuario
        def autocompletar(event):
            sel = cb_usuario.get()
            for u in usuarios:
                if u["nombre"] == sel:
                    telefono.delete(0, tk.END)
                    telefono.insert(0, u.get("contacto", ""))
                    break

        cb_usuario.bind("<<ComboboxSelected>>", autocompletar)

        ttk.Label(frame, text=f"Método de entrega seleccionado: {metodo}", font=("Calibri", 12, "italic")).grid(row=3, column=0, columnspan=2, sticky="w", pady=8)

        if transportador:
            ttk.Label(frame, text=f"Transportador asignado: {transportador['nombre']} ({transportador['vehiculo']})", font=("Calibri", 12)).grid(row=4, column=0, columnspan=2, sticky="w", pady=6)

        ttk.Label(frame, text=f"Total a pagar: ${total}", font=("Calibri", 14, "bold")).grid(row=5, column=0, columnspan=2, sticky="w", pady=8)

        def guardar():
            if not cb_usuario.get() or not direccion.get().strip() or not telefono.get().strip():
                ttk.Label(ventana, text="❗ Complete todos los campos obligatorios para procesar el pedido.", foreground="red").pack(pady=6)
                return

            # construir items
            items = []
            total_calc = 0
            for p in productos_disponibles:
                c = cantidades.get(p["id"], 0)
                if c > 0:
                    items.append({
                        "producto": p["nombre"],
                        "municipio": p.get("municipio", ""),
                        "precio": p["precio"],
                        "cantidad": c,
                        "subtotal": c * p["precio"]
                    })
                    total_calc += c * p["precio"]

            pedidos.append({
                "usuario": cb_usuario.get(),
                "direccion": direccion.get().strip(),
                "telefono": telefono.get().strip(),
                "items": items,
                "total": total_calc,
                "metodo": metodo,
                "transportador": transportador["nombre"] if transportador else None
            })

            # descontar stock de productos
            for it in items:
                # encontrar producto en inventario y restar
                for prod in productos_disponibles:
                    if prod["nombre"] == it["producto"]:
                        prod["cantidad"] = max(0, prod.get("cantidad", 0) - it["cantidad"])
                        break

            # reiniciar cantidades seleccionadas
            for key in list(cantidades.keys()):
                cantidades[key] = 0
            # friendly message
            messagebox.showinfo("¡Tu pedido fue registrado con éxito! 🎉",
                                "✅ Pedido registrado correctamente. Pronto recibirás información de seguimiento.\nGracias por apoyar a los productores locales. 🌱")

            ventana.destroy()
            self.mostrar_pedidos()

        ttk.Button(ventana, text="Confirmar Pedido", bootstyle="success", width=24, command=guardar).pack(pady=10)
        ttk.Button(ventana, text="Cancelar", bootstyle="secondary", width=18, command=ventana.destroy).pack()

    # -------------------------
    # Mostrar pedidos (historial)
    # -------------------------
    def mostrar_pedidos(self):
        self.clear_page()
        ttk.Label(self.page_area, text="Historial de Pedidos", font=("Calibri", 24, "bold"), bootstyle="danger").pack(pady=8)

        if not pedidos:
            ttk.Label(self.page_area, text="Aún no hay pedidos registrados.", font=("Calibri", 14)).pack(pady=12)
            return

        cont = ttk.Frame(self.page_area)
        cont.pack(fill="both", expand=True, pady=6)

        for i, ped in enumerate(pedidos, start=1):
            frame = ttk.Frame(cont, padding=10, bootstyle="secondary")
            frame.pack(fill="x", pady=6)

            ttk.Label(frame, text=f"Pedido #{i} — Usuario: {ped['usuario']}", font=("Calibri", 15, "bold")).pack(anchor="w")
            ttk.Label(frame, text=f"Dirección: {ped['direccion']}  |  Tel: {ped['telefono']}", font=("Calibri", 12)).pack(anchor="w")
            ttk.Label(frame, text=f"Método: {ped['metodo']}  {'| Transportador: ' + ped['transportador'] if ped.get('transportador') else ''}", font=("Calibri", 12)).pack(anchor="w")

            ttk.Label(frame, text=f"Total: ${ped['total']}", font=("Calibri", 12, "bold")).pack(anchor="w", pady=6)
            ttk.Label(frame, text="Productos incluidos:", font=("Calibri", 12, "italic")).pack(anchor="w")
            for it in ped["items"]:
                ttk.Label(frame, text=f" - {it['producto']} ({it.get('municipio','')}) x {it['cantidad']} kg — Subtotal: ${it['subtotal']}", font=("Calibri", 12)).pack(anchor="w", padx=18)

            # si transportador existe, show a friendly badge
            if ped.get("transportador"):
                ttk.Label(frame, text="🚚 Entrega con transportador asignado", foreground="#0b6623", font=("Calibri", 11, "bold")).pack(anchor="w", pady=4)

# -------------------------
# ejecutar app
# -------------------------
if __name__ == "__main__":
    app = App()
    app.mainloop()
import flet as ft
from database import crear_tablas, crear_tabla_productos, conectar
from datetime import datetime, date


def main(page: ft.Page):
    page.title = "Punto de Venta"
    page.window.width = 430
    page.window.height = 850
    page.padding = 20
    page.theme_mode = ft.ThemeMode.LIGHT

    carrito = []
    contenido = ft.Column()

    crear_tablas()
    crear_tabla_productos()

    # =========================
    # CAMBIO DE VISTA
    # =========================
    def cambiar_vista(vista_func):
        contenido.controls = vista_func()
        page.update()

    # =========================
    # DASHBOARD
    # =========================
    def vista_inicio():

        conn = conectar()
        cursor = conn.cursor()

        hoy = date.today().strftime("%Y-%m-%d")

        cursor.execute("SELECT total, fecha FROM ventas")
        ventas = cursor.fetchall()

        ventas_hoy = [v for v in ventas if v[1].startswith(hoy)]
        total_hoy = sum(v[0] for v in ventas_hoy)
        cantidad = len(ventas_hoy)

        cursor.execute("SELECT COUNT(*) FROM productos")
        total_productos = cursor.fetchone()[0]

        conn.close()

        return [

            ft.Text("📊 Dashboard", size=28, weight=ft.FontWeight.BOLD),

            ft.Container(
                content=ft.Text(f"💰 Ventas hoy: ${total_hoy:.2f}", size=18),
                padding=15,
                bgcolor=ft.Colors.GREEN_100,
                border_radius=10
            ),

            ft.Container(
                content=ft.Text(f"🧾 Ventas registradas: {cantidad}", size=18),
                padding=15,
                bgcolor=ft.Colors.BLUE_100,
                border_radius=10
            ),

            ft.Container(
                content=ft.Text(f"📦 Productos: {total_productos}", size=18),
                padding=15,
                bgcolor=ft.Colors.ORANGE_100,
                border_radius=10
            ),

            ft.Divider(),

            ft.ElevatedButton("🛒 Nueva venta",
                on_click=lambda e: cambiar_vista(vista_venta)),

            ft.ElevatedButton("📦 Productos",
                on_click=lambda e: cambiar_vista(vista_productos)),

            ft.ElevatedButton("📊 Reporte diario",
                on_click=lambda e: cambiar_vista(vista_reporte_diario)),

            ft.ElevatedButton("⚙️ Configuración",
                on_click=lambda e: cambiar_vista(vista_config)),
        ]

    # =========================
    # VENTA
    # =========================
    def vista_venta():

        lista = ft.Column()
        total_text = ft.Text("Total: $0")

        def actualizar():
            total = sum(p["precio"] for p in carrito)
            total_text.value = f"Total: ${total:.2f}"
            page.update()

        def agregar(nombre, precio, costo):
            carrito.append({
                "nombre": nombre,
                "precio": float(precio),
                "costo": float(costo)
            })

            lista.controls.append(ft.Text(f"{nombre} - ${precio}"))
            actualizar()

        def guardar_venta(e):
            conn = conectar()
            cursor = conn.cursor()

            total = sum(p["precio"] for p in carrito)
            fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                "INSERT INTO ventas (total, fecha) VALUES (?, ?)",
                (total, fecha)
            )

            conn.commit()
            conn.close()

            carrito.clear()
            cambiar_vista(vista_venta)

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT nombre, precio, costo FROM productos")
        productos = cursor.fetchall()
        conn.close()

        botones = []
        for nombre, precio, costo in productos:
            botones.append(
                ft.ElevatedButton(
                    f"{nombre} ${precio}",
                    on_click=lambda e, n=nombre, p=precio, c=costo:
                        agregar(n, p, c)
                )
            )

        return [
            ft.Text("🛒 Nueva Venta", size=24, weight=ft.FontWeight.BOLD),

            ft.Column(botones),

            ft.Divider(),

            lista,
            total_text,

            ft.ElevatedButton("💾 Guardar venta", on_click=guardar_venta),

            ft.ElevatedButton(
                "⬅️ Regresar",
                on_click=lambda e: cambiar_vista(vista_inicio)
            ),
        ]

    # =========================
    # PRODUCTOS
    # =========================
    def vista_productos():

        nombre = ft.TextField(label="Nombre")
        precio = ft.TextField(label="Precio")
        costo = ft.TextField(label="Costo")
        imagen = ft.TextField(label="Ruta imagen")

        lista = ft.Column()

        def eliminar_producto(pid):
            conn = conectar()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM productos WHERE id = ?", (pid,))

            conn.commit()
            conn.close()

            cargar()

        def cargar():
            lista.controls.clear()

            conn = conectar()
            cursor = conn.cursor()

            cursor.execute("SELECT id, nombre, precio, costo FROM productos")
            datos = cursor.fetchall()

            conn.close()

            for d in datos:
                pid = d[0]
                n = d[1]
                p = d[2]
                c = d[3]

                lista.controls.append(
                    ft.Row(
                        controls=[
                            ft.Text(f"{n} - ${p} - costo ${c}"),

                            ft.TextButton(
                                "Eliminar",
                                style=ft.ButtonStyle(color="red"),
                                on_click=lambda e, pid=pid: eliminar_producto(pid)
                            )
                        ]
                    )
                )

            page.update()

        def guardar(e):
            conn = conectar()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO productos (nombre, precio, costo, imagen)
                VALUES (?, ?, ?, ?)
            """, (nombre.value, precio.value, costo.value, imagen.value))

            conn.commit()
            conn.close()

            nombre.value = ""
            precio.value = ""
            costo.value = ""
            imagen.value = ""

            cargar()

        cargar()

        return [
            ft.Text("📦 Productos", size=24, weight=ft.FontWeight.BOLD),

            nombre,
            precio,
            costo,
            imagen,

            ft.ElevatedButton("Guardar producto", on_click=guardar),

            ft.Divider(),

            lista,

            ft.ElevatedButton(
                "⬅️ Regresar",
                on_click=lambda e: cambiar_vista(vista_inicio)
            ),
        ]

    # =========================
    # REPORTE DIARIO
    # =========================
    def vista_reporte_diario():

        conn = conectar()
        cursor = conn.cursor()

        hoy = date.today().strftime("%Y-%m-%d")

        cursor.execute("SELECT total, fecha FROM ventas")
        ventas = cursor.fetchall()

        conn.close()

        ventas_hoy = [v for v in ventas if v[1].startswith(hoy)]

        total_hoy = sum(v[0] for v in ventas_hoy)
        cantidad = len(ventas_hoy)

        return [
            ft.Text("📊 Reporte Diario", size=24, weight=ft.FontWeight.BOLD),

            ft.Text(f"Ventas de hoy: {cantidad}"),
            ft.Text(f"Total vendido: ${total_hoy:.2f}"),

            ft.Divider(),

            ft.ElevatedButton(
                "⬅️ Regresar",
                on_click=lambda e: cambiar_vista(vista_inicio)
            ),
        ]

    # =========================
    # CONFIGURACIÓN
    # =========================
    def vista_config():

        nombre_tienda = ft.TextField(label="Nombre de la tienda")
        moneda = ft.Dropdown(
            options=[
                ft.dropdown.Option("$ MXN"),
                ft.dropdown.Option("$ USD"),
            ],
            value="$ MXN"
        )

        def guardar(e):
            print("Configuración:", nombre_tienda.value, moneda.value)

        return [
            ft.Text("⚙️ Configuración", size=24, weight=ft.FontWeight.BOLD),

            nombre_tienda,
            moneda,

            ft.ElevatedButton("Guardar", on_click=guardar),

            ft.Divider(),

            ft.Text("Sistema POS v1.0"),

            ft.ElevatedButton(
                "⬅️ Regresar",
                on_click=lambda e: cambiar_vista(vista_inicio)
            ),
        ]

    # =========================
    # INICIO APP
    # =========================
    contenido.controls = vista_inicio()
    page.add(contenido)


ft.app(target=main) 
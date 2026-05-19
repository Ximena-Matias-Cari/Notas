import flet as ft

class HistorialView(ft.Container):
    def __init__(self, page, data_manager):
        super().__init__(expand=True, padding=30)
        self.main_page = page
        self.dm = data_manager
        # Inicializamos la lista como un control que persistirá
        self.lista = ft.ListView(expand=True, spacing=6)
        self.content = self._build_ui()

    def did_mount(self):
        # Se ejecuta cuando la vista se carga en pantalla
        self._cargar_historial()

    def _build_ui(self):
        return ft.Column([
            # CABECERA
            ft.Row([
                ft.Row([
                    ft.Icon(ft.Icons.HISTORY, color="#38bdf8", size=30),
                    ft.Text("Historial de Ventas – Hoy", size=26, weight="bold", color="#38bdf8"),
                ]),
                ft.Row([
                    ft.IconButton(
                        icon=ft.Icons.REFRESH,
                        icon_color="#38bdf8",
                        tooltip="Actualizar",
                        on_click=lambda e: self._cargar_historial()
                    ),
                    ft.IconButton(
                        icon=ft.Icons.DELETE,
                        icon_color="#f87171",
                        tooltip="Borrar historial de hoy",
                        on_click=self._borrar_historial
                    ),
                ]),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),

            ft.Container(height=10),

            # TABLA DE DATOS
            ft.Container(
                expand=True,
                bgcolor="#1e293b",
                border_radius=12,
                padding=20,
                content=ft.Column([
                    ft.Row([
                        ft.Container(ft.Text("HORA", size=13, weight="bold", color="#64748b"), width=80),
                        ft.Container(ft.Text("PRODUCTOS", size=13, weight="bold", color="#64748b"), expand=True),
                        ft.Text("TOTAL", size=13, weight="bold", color="#64748b"),
                    ]),
                    ft.Divider(color="#334155"),
                    self.lista, # Aquí se inyectan las filas
                ], expand=True)
            ),
        ], expand=True)

    def _borrar_historial(self, e):
        def confirmar(ev):
            # 1. Borrar datos en el DataManager
            self.dm.limpiar_historial_hoy()
            
            # 2. Cerrar el diálogo
            dialog.open = False
            
            # 3. Forzar la recarga de los controles visuales
            self._cargar_historial()
            
            # 4. Actualizar la página completa para refrescar la UI
            self.main_page.update()

        def cancelar(ev):
            dialog.open = False
            self.main_page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar Acción"),
            content=ft.Text("¿Seguro que quieres borrar todas las ventas de hoy?"),
            actions=[
                ft.TextButton("Cancelar", on_click=cancelar),
                ft.TextButton("Borrar Todo", on_click=confirmar, style=ft.ButtonStyle(color="#f87171")),
            ],
            actions_alignment=ft.MainAxisAlignment.END
        )

        self.main_page.dialog = dialog
        dialog.open = True
        self.main_page.update()

    def _cargar_historial(self):
        # Limpiar controles actuales
        self.lista.controls.clear()
        
        # Obtener ventas filtradas desde el DataManager
        ventas = self.dm.get_historial_hoy()

        if not ventas:
            self.lista.controls.append(
                ft.Container(
                    content=ft.Text("Sin ventas registradas hoy.", color="#64748b", size=15),
                    padding=ft.padding.only(top=20),
                    alignment=ft.MainAxisAlignment.CENTER
                )
            )
        else:
            # Mostramos las ventas más recientes primero (reversed)
            for i, v in enumerate(reversed(ventas), 1):
                hora = v.get("hora", "--:--")
                total = v.get("total", 0)
                productos = v.get("productos", {})
                
                # Formatear el texto de productos
                detalle = ", ".join(f"{c}x {p}" for p, c in productos.items())

                self.lista.controls.append(
                    ft.Container(
                        bgcolor="#0f172a" if i % 2 == 0 else "#1e293b",
                        border_radius=8,
                        padding=ft.padding.symmetric(horizontal=10, vertical=8),
                        content=ft.Row([
                            ft.Container(
                                content=ft.Text(hora, size=14, color="#38bdf8", weight="bold"),
                                width=80
                            ),
                            ft.Text(
                                detalle if detalle else "—",
                                size=13,
                                color="#cbd5e1",
                                expand=True,
                                overflow=ft.TextOverflow.ELLIPSIS
                            ),
                            ft.Text(
                                f"${total:.2f}",
                                size=15,
                                weight="bold",
                                color="white"
                            ),
                        ], vertical_alignment=ft.CrossAxisAlignment.CENTER)
                    )
                )
        
        # Actualizar solo la lista si ya está montada
        self.lista.update()
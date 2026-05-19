import flet as ft
from flet.controls.material.icons import Icons
from datetime import datetime
import json
import os


class CierreDiaView(ft.Container):
    """
    Vista de cierre de ventas con lógica funcional.
    - Calcula ventas, gastos y ganancia neta
    - Guarda el cierre en archivo JSON
    - Muestra mensajes de éxito/error
    """

    def __init__(self, ventas=None, gastos=None):
        super().__init__(expand=True, padding=30)

        # La página se obtiene automáticamente desde el control

        # =========================
        # DATOS
        # =========================

        # Lista de ventas
        # Ejemplo:
        # [{"producto": "Pastel", "total": 250}]
        self.ventas = ventas if ventas else []

        # Lista de gastos
        # Ejemplo:
        # [{"concepto": "Harina", "monto": 80}]
        self.gastos = gastos if gastos else []

        fecha_actual = datetime.now()
        self.fecha_str = fecha_actual.strftime("%d/%m/%Y")
        self.fecha_archivo = fecha_actual.strftime("%Y-%m-%d")

        # =========================
        # CÁLCULOS
        # =========================

        self.total_ventas = sum(v["total"] for v in self.ventas)
        self.total_gastos = sum(g["monto"] for g in self.gastos)
        self.ganancia_neta = self.total_ventas - self.total_gastos

        # =========================
        # TARJETAS
        # =========================

        resumen = [
            {
                "titulo": "Ventas del Día",
                "valor": f"${self.total_ventas:,.2f}",
                "icono": Icons.TRENDING_UP,
                "color": "#4ade80"
            },
            {
                "titulo": "Gastos del Día",
                "valor": f"${self.total_gastos:,.2f}",
                "icono": Icons.TRENDING_DOWN,
                "color": "#f87171"
            },
            {
                "titulo": "Ganancia Neta",
                "valor": f"${self.ganancia_neta:,.2f}",
                "icono": Icons.ACCOUNT_BALANCE_WALLET,
                "color": "#38bdf8"
            },
        ]

        tarjetas = ft.Row(
            [
                ft.Container(
                    expand=1,
                    bgcolor="#1e293b",
                    border_radius=12,
                    padding=20,
                    content=ft.Row(
                        [
                            ft.Icon(r["icono"], size=38, color=r["color"]),
                            ft.Column(
                                [
                                    ft.Text(
                                        r["titulo"],
                                        size=13,
                                        color="#64748b"
                                    ),
                                    ft.Text(
                                        r["valor"],
                                        size=24,
                                        weight="bold",
                                        color="white"
                                    ),
                                ],
                                spacing=2
                            )
                        ],
                        alignment="center"
                    )
                )
                for r in resumen
            ],
            alignment="spaceEvenly"
        )

        # =========================
        # MENSAJE
        # =========================

        self.estado_texto = ft.Text(
            "",
            size=13,
            color="#94a3b8"
        )

        # =========================
        # BOTÓN CERRAR DÍA
        # =========================

        self.btn_cerrar = ft.ElevatedButton(
            "🌙  Cerrar Día",
            bgcolor="#f59e0b",
            color="#0f172a",
            height=55,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=10)
            ),
            on_click=self.cerrar_dia
        )

        # =========================
        # ZONA DE CIERRE
        # =========================

        zona_cierre = ft.Container(
            bgcolor="#1e293b",
            border_radius=12,
            padding=30,
            content=ft.Column(
                [
                    ft.Text(
                        "Presiona el botón para guardar el cierre del día.",
                        size=14,
                        color="#94a3b8",
                    ),

                    ft.Container(height=16),

                    self.btn_cerrar,

                    ft.Container(height=12),

                    ft.Text(
                        f"El archivo se guardará en: data/cierres/{self.fecha_archivo}.json",
                        size=12,
                        color="#475569",
                        italic=True
                    ),

                    ft.Container(height=12),

                    self.estado_texto
                ],
                horizontal_alignment="start"
            )
        )

        # =========================
        # CONTENIDO PRINCIPAL
        # =========================

        self.content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(
                            Icons.NIGHTLIGHT,
                            color="#f59e0b",
                            size=30
                        ),
                        ft.Text(
                            "Cerrar Día",
                            size=26,
                            weight="bold",
                            color="#f59e0b"
                        ),
                    ],
                    vertical_alignment="center"
                ),

                ft.Text(
                    self.fecha_str,
                    size=14,
                    color="#64748b"
                ),

                ft.Container(height=20),

                tarjetas,

                ft.Container(height=30),

                zona_cierre,
            ],
            expand=True
        )

    # ====================================
    # FUNCIÓN PARA CERRAR EL DÍA
    # ====================================

    def cerrar_dia(self, e):

        try:
            # Crear carpeta si no existe
            os.makedirs("data/cierres", exist_ok=True)

            # Datos del cierre
            datos_cierre = {
                "fecha": self.fecha_str,
                "ventas_totales": self.total_ventas,
                "gastos_totales": self.total_gastos,
                "ganancia_neta": self.ganancia_neta,
                "cantidad_ventas": len(self.ventas),
                "cantidad_gastos": len(self.gastos),
                "ventas": self.ventas,
                "gastos": self.gastos
            }

            ruta_archivo = f"data/cierres/{self.fecha_archivo}.json"

            # Guardar JSON
            with open(ruta_archivo, "w", encoding="utf-8") as archivo:
                json.dump(datos_cierre, archivo, indent=4, ensure_ascii=False)

            # Mensaje de éxito
            self.estado_texto.value = "✅ Cierre del día guardado correctamente"
            self.estado_texto.color = "#4ade80"

            # SnackBar
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text("Cierre guardado exitosamente")
            )

            self.page.snack_bar.open = True

            # Desactivar botón
            self.btn_cerrar.disabled = True
            self.btn_cerrar.text = "✔ Día Cerrado"

            self.page.update()

        except Exception as error:

            self.estado_texto.value = f"❌ Error al guardar: {error}"
            self.estado_texto.color = "#f87171"

            self.page.update()


# ====================================
# EJEMPLO DE USO
# ====================================


def main(page: ft.Page):

    page.title = "Sistema de Ventas"
    page.bgcolor = "#0f172a"
    page.scroll = "auto"

    # Ventas de ejemplo
    ventas = [
        {"producto": "Pastel de Chocolate", "total": 350},
        {"producto": "Gelatina", "total": 120},
        {"producto": "Flan", "total": 180},
    ]

    # Gastos de ejemplo
    gastos = [
        {"concepto": "Harina", "monto": 90},
        {"concepto": "Leche", "monto": 60},
    ]

    vista = CierreDiaView(
        ventas=ventas,
        gastos=gastos
    )

    page.add(vista)


ft.app(target=main)

import flet as ft
from flet import Border
from api_connect import list_certificates
from cert_handler import install_certificate


def main(page: ft.Page):
    page.title = "Gerenciador de Certificados"
    page.window.width = 900
    page.window.height = 700
    page.padding = 20

    # Status message
    status_text = ft.Text("", size=14, color="green")
    
    # Certificate list
    cert_list = ft.ListView(expand=True, spacing=10, padding=10)
    
    def load_certificates():
        try:
            status_text.value = "🔄 Carregando certificados..."
            page.update()
            
            certificates = list_certificates()
            cert_list.controls.clear()
            
            if not certificates:
                cert_list.controls.append(
                    ft.Text("Nenhum certificado encontrado", size=16, color="grey")
                )
            else:
                for cert in certificates:
                    cert_id = cert.get("id")
                    cert_name = cert.get("nome_certificado") or f"Certificado #{cert_id}"
                    cert_cnpj = cert.get("cpf_cnpj", "")
                    
                    def make_install_handler(cert_id):
                        def install_handler(e):
                            try:
                                status_text.value = f"📥 Instalando certificado {cert_id}..."
                                status_text.color = "blue"
                                page.update()
                                
                                install_certificate(cert_id)
                                
                                status_text.value = f"✅ Certificado {cert_id} instalado com sucesso!"
                                status_text.color = "green"
                                page.update()
                            except PermissionError as pe:
                                status_text.value = f"❌ {str(pe)}"
                                status_text.color = "red"
                                page.update()
                            except Exception as ex:
                                status_text.value = f"❌ Erro ao instalar: {str(ex)}"
                                status_text.color = "red"
                                page.update()
                        return install_handler
                    
                    cert_card = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Column(
                                    controls=[
                                        ft.Text(f"{cert_name}", size=16, weight=ft.FontWeight.BOLD),
                                        ft.Text(f"ID: {cert_id} | {cert_cnpj}", size=12, color="grey"),
                                    ],
                                    expand=True,
                                ),
                                ft.Button(
                                    "Instalar",
                                    icon=ft.Icons.DOWNLOAD,
                                    on_click=make_install_handler(cert_id),
                                ),
                            ],
                        ),
                        padding=15,
                        border=Border.all(1, "grey"),
                        border_radius=10,
                        bgcolor="#2a2a2a",
                    )
                    cert_list.controls.append(cert_card)
            
            status_text.value = f"✅ {len(certificates)} certificados carregados"
            status_text.color = "green"
            page.update()
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            status_text.value = f"❌ Erro ao carregar certificados: {str(e)}"
            status_text.color = "red"
            page.update()
    
    # Refresh button
    refresh_button = ft.Button(
        "Atualizar Lista",
        icon=ft.Icons.REFRESH,
        on_click=lambda e: load_certificates(),
    )
    
    # Layout
    page.add(
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Certificados Disponíveis", size=24, weight=ft.FontWeight.BOLD),
                        refresh_button,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                status_text,
                ft.Divider(),
                cert_list,
            ],
            expand=True,
        )
    )
    
    # Load certificates on startup
    load_certificates()


ft.run(main)
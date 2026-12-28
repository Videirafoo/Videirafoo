"""Smoke de navegador opcional; requer Playwright + Chromium."""
import tempfile
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from conteudos.engenharia.api import criar_servidor
from conteudos.engenharia.repositorios import RepositorioSQLite
from conteudos.engenharia.servico import ServicoBiblioteca


def main():
    with tempfile.TemporaryDirectory() as d:
        servidor = criar_servidor(ServicoBiblioteca(
            RepositorioSQLite(Path(d) / "smoke.sqlite3")), 0)
        thread = threading.Thread(target=servidor.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                for largura, altura in [(390, 844), (1280, 800)]:
                    pagina = browser.new_page(viewport={"width": largura, "height": altura})
                    erros = []
                    pagina.on("pageerror", lambda erro: erros.append(str(erro)))
                    pagina.goto(f"http://127.0.0.1:{servidor.server_port}/")
                    def aguardar(texto):
                        pagina.wait_for_function(
                            "texto => document.querySelector('#status').textContent === texto", arg=texto)
                    aguardar("Catálogo atualizado.")
                    codigo = f"L{largura}"
                    pagina.locator("#code").fill(codigo)
                    pagina.locator("#title").fill("Lógica <script>teste</script>")
                    pagina.locator("#register button").click()
                    aguardar("Item cadastrado.")
                    pagina.locator("#borrowCode").select_option(codigo)
                    pagina.locator("#reader").fill("Aluno fictício")
                    pagina.locator("#start").fill("2027-03-01")
                    pagina.locator("#borrow button").click()
                    aguardar("Empréstimo registrado.")
                    assert "2027-03-15" in pagina.locator("#loans").inner_text()
                    pagina.locator("#returnCode").select_option(codigo)
                    pagina.locator("#return button").click()
                    aguardar("Devolução registrada.")
                    assert pagina.locator("#active").inner_text() == "0"
                    assert pagina.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                    assert not erros, erros
                    print(f"BROWSER PASS {largura}x{altura}: cadastro, empréstimo, devolução")
                    pagina.close()
                browser.close()
        finally:
            servidor.shutdown()
            servidor.server_close()
            thread.join(5)


if __name__ == "__main__":
    main()

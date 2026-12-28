"""API HTTP de estudo, sem dependências externas. Somente loopback."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit

from conteudos.poo.python.biblioteca import ConflitoBiblioteca, ItemNaoEncontrado
from .repositorios import RepositorioSQLite
from .servico import ServicoBiblioteca

BASE = Path(__file__).parent
LIMITE = 8192


def criar_servidor(servico, porta=8000):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(5)

        def responder(self, status, corpo, mime="application/json; charset=utf-8"):
            if mime.startswith("application/json"):
                corpo = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(corpo)

        def erro(self, status, mensagem):
            self.responder(status, {"erro": mensagem})

        def host_valido(self):
            porta_real = self.server.server_port
            if self.headers.get("Host", "") not in {f"127.0.0.1:{porta_real}", f"localhost:{porta_real}"}:
                self.erro(403, "Acesso apenas pelo endereço local autorizado")
                return False
            return True

        def do_GET(self):
            if not self.host_valido():
                return
            caminho = urlsplit(self.path).path
            try:
                if caminho == "/":
                    self.responder(200, (BASE / "index.html").read_bytes(), "text/html; charset=utf-8")
                elif caminho == "/app.js":
                    self.responder(200, (BASE / "app.js").read_bytes(), "text/javascript; charset=utf-8")
                elif caminho == "/api/estado":
                    self.responder(200, servico.estado())
                elif caminho == "/healthz":
                    self.responder(200, {"status": "ok", "escopo": "processo local"})
                else:
                    self.erro(404, "Rota não encontrada")
            except (sqlite3.Error, RuntimeError, OSError):
                self.erro(503, "Serviço temporariamente indisponível")

        def do_POST(self):
            if not self.host_valido():
                return
            rotas = {
                "/api/itens": (servico.cadastrar, {"codigo", "titulo", "tipo"}, 201),
                "/api/emprestimos": (servico.emprestar, {"codigo", "leitor", "inicio"}, 201),
                "/api/devolucoes": (servico.devolver, {"codigo"}, 200),
            }
            rota = rotas.get(urlsplit(self.path).path)
            if rota is None:
                self.erro(404, "Rota não encontrada")
                return
            if self.headers.get_content_type() != "application/json":
                self.erro(415, "Envie application/json")
                return
            try:
                tamanho = int(self.headers.get("Content-Length", ""))
            except ValueError:
                self.erro(400, "Content-Length inválido")
                return
            if tamanho < 1 or tamanho > LIMITE:
                self.erro(413, "Corpo vazio ou acima de 8 KiB")
                return
            try:
                dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError, TimeoutError):
                self.erro(400, "JSON inválido")
                return
            funcao, campos, status = rota
            if not isinstance(dados, dict) or set(dados) != campos:
                self.erro(422, "Campos esperados: " + ", ".join(sorted(campos)))
                return
            try:
                resultado = funcao(**dados)
            except ItemNaoEncontrado as exc:
                self.erro(404, str(exc))
            except ConflitoBiblioteca as exc:
                self.erro(409, str(exc))
            except (ValueError, TypeError) as exc:
                self.erro(422, str(exc))
            except (sqlite3.Error, RuntimeError, OSError):
                self.erro(503, "Serviço temporariamente indisponível")
            else:
                self.responder(status, resultado)

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(BASE / "biblioteca-vf07.sqlite3"))
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    servico = ServicoBiblioteca(RepositorioSQLite(args.db))
    with criar_servidor(servico, args.port) as servidor:
        print(f"Biblioteca local: http://127.0.0.1:{servidor.server_port}", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

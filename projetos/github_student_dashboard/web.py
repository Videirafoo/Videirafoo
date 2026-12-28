from flask import Flask, Response, jsonify, render_template, request

from projetos.github_student_dashboard.ai_explainer import explicar_repositorio_remoto
from projetos.github_student_dashboard.comparison import comparar_repositorios_remotos
from projetos.github_student_dashboard.competency_matrix import gerar_matriz_competencias
from projetos.github_student_dashboard.engine import (
    analisar_perfil_remoto,
    analisar_repositorio_remoto,
)
from projetos.github_student_dashboard.evolution_plan import gerar_plano_evolucao
from projetos.github_student_dashboard.github_client import GitHubApiError
from projetos.github_student_dashboard.history import analisar_historico_remoto
from projetos.github_student_dashboard.lab_web import register_lab_routes
from projetos.github_student_dashboard.learning_path import resumo_trilha
from projetos.github_student_dashboard.readme_quality import analisar_readme_remoto


PUBLIC_BASE_URL = "https://github-student-dashboard-videirafoo.onrender.com"
PUBLIC_HOST = "github-student-dashboard-videirafoo.onrender.com"
PUBLIC_PAGES = [
    "/",
    "/trilha",
    "/competencias",
    "/laboratorio",
    "/algoritmos",
    "/readme",
    "/comparar",
    "/historico",
    "/explicar",
]
INTERACTIONS_STYLESHEET = '<link rel="stylesheet" href="/static/interactions.css">'
LAB_REAL_SCRIPT = (
    '<script src="/static/laboratorio_systems_real.js" defer></script>'
    '<script src="/static/laboratorio_business_real.js" defer></script>'
    '<script src="/static/laboratorio_api_real.js" defer></script>'
)
HOME_NAV_MARKER = '<nav class="quick-nav" aria-label="Navegação principal">'
HOME_EDUCATION_LINKS = (
    '<a href="/trilha">Trilha</a>'
    '<a href="/competencias">Competências</a>'
    '<a href="/laboratorio">Laboratório</a>'
    '<a href="/algoritmos">Algoritmos</a>'
)
LAB_NAV_MARKER = '<nav aria-label="Navegação do laboratório">'
LAB_EDUCATION_LINKS = (
    '<a href="/trilha">Trilha Educacional</a>'
    '<a href="/competencias">Matriz de Competências</a>'
    '<a href="/algoritmos">Algoritmos</a>'
)


def _status_para_erro_github(erro):
    if erro.status == 404:
        return 404
    if erro.status in {401, 403, 429}:
        return 429
    return 502


def _evidencia_runtime_publico():
    """Usa a própria requisição como prova de runtime sem chamar o serviço contra si mesmo.

    Um Gunicorn sync com um único worker pode bloquear se `/api/competencias`
    fizer HTTP para o próprio `/healthz`. Quando a chamada já chegou ao host
    público canônico, o atendimento da própria API é evidência suficiente de
    que o runtime está respondendo naquele instante.

    A comparação usa somente o host, e não o esquema, porque proxies reversos
    podem entregar a requisição ao processo Python como HTTP mesmo quando o
    visitante acessou HTTPS externamente.
    """
    host_atual = request.host.partition(":")[0].lower()
    if host_atual == PUBLIC_HOST:
        return True, "A Matriz está sendo executada e respondida pelo host público de produção."
    return False, "Execução fora do host público canônico; produção não é inferida a partir do ambiente local."


def create_app(
    analisador=analisar_repositorio_remoto,
    analisador_perfil=analisar_perfil_remoto,
    analisador_readme=analisar_readme_remoto,
    comparador=comparar_repositorios_remotos,
    analisador_historico=analisar_historico_remoto,
    explicador=explicar_repositorio_remoto,
    gerador_competencias=None,
    gerador_plano=None,
):
    app = Flask(__name__)
    app.json.ensure_ascii = False

    @app.after_request
    def aplicar_microinteracoes(response):
        """Carrega recursos compartilhados e atalhos educacionais em HTML."""
        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            return response

        html = response.get_data(as_text=True)
        if INTERACTIONS_STYLESHEET not in html and "</head>" in html:
            html = html.replace(
                "</head>",
                f"  {INTERACTIONS_STYLESHEET}\n</head>",
                1,
            )
        if request.path == "/" and '/competencias' not in html and HOME_NAV_MARKER in html:
            html = html.replace(
                HOME_NAV_MARKER,
                f"{HOME_NAV_MARKER}{HOME_EDUCATION_LINKS}",
                1,
            )
        if request.path == "/laboratorio":
            if '/competencias' not in html and LAB_NAV_MARKER in html:
                html = html.replace(
                    LAB_NAV_MARKER,
                    f"{LAB_NAV_MARKER}{LAB_EDUCATION_LINKS}",
                    1,
                )
            if LAB_REAL_SCRIPT not in html and "</body>" in html:
                html = html.replace(
                    "</body>",
                    f"  {LAB_REAL_SCRIPT}\n</body>",
                    1,
                )
        response.set_data(html)
        return response

    @app.get("/")
    def inicio():
        return render_template("index.html")

    @app.get("/trilha")
    def pagina_trilha():
        trilha = resumo_trilha()
        return render_template(
            "trilha.html",
            niveis=trilha["niveis"],
            total_missoes=trilha["total_missoes"],
        )

    @app.get("/competencias")
    def pagina_competencias():
        return render_template("competencias.html")

    @app.get("/laboratorio")
    def pagina_laboratorio():
        return render_template("laboratorio.html")

    @app.get("/algoritmos")
    def pagina_algoritmos():
        return render_template("algoritmos.html")

    @app.get("/readme")
    def pagina_readme():
        return render_template("readme.html")

    @app.get("/comparar")
    def pagina_comparar():
        return render_template("comparar.html")

    @app.get("/historico")
    def pagina_historico():
        return render_template("historico.html")

    @app.get("/explicar")
    def pagina_explicar():
        return render_template("explicar.html")

    @app.get("/favicon.ico")
    def favicon():
        return "", 204

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "ok", "service": "github-student-dashboard"}), 200

    @app.get("/robots.txt")
    def robots():
        conteudo = (
            "User-agent: *\n"
            "Allow: /\n"
            f"Sitemap: {PUBLIC_BASE_URL}/sitemap.xml\n"
        )
        return Response(conteudo, mimetype="text/plain")

    @app.get("/sitemap.xml")
    def sitemap():
        urls = "".join(
            f"<url><loc>{PUBLIC_BASE_URL}{path}</loc></url>" for path in PUBLIC_PAGES
        )
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f"{urls}"
            "</urlset>"
        )
        return Response(xml, mimetype="application/xml")

    @app.get("/api/trilha")
    def api_trilha():
        return jsonify(resumo_trilha()), 200

    @app.get("/api/competencias")
    def api_competencias():
        if gerador_competencias is not None:
            relatorio = gerador_competencias()
        else:
            relatorio = gerar_matriz_competencias(health_checker=_evidencia_runtime_publico)
        return jsonify(relatorio), 200

    @app.get("/api/plano-evolucao")
    def api_plano_evolucao():
        if gerador_plano is not None:
            plano = gerador_plano()
        else:
            if gerador_competencias is not None:
                matriz = gerador_competencias()
            else:
                matriz = gerar_matriz_competencias(health_checker=_evidencia_runtime_publico)
            plano = gerar_plano_evolucao(matriz)
        return jsonify(plano), 200

    @app.get("/api/analisar")
    def analisar():
        repositorio = (request.args.get("repo") or "").strip()
        if not repositorio:
            return jsonify({"erro": "Informe um repositório no formato usuario/repositorio."}), 400
        try:
            relatorio = analisador(repositorio)
        except ValueError as erro:
            return jsonify({"erro": str(erro)}), 400
        except GitHubApiError as erro:
            return jsonify({"erro": str(erro)}), _status_para_erro_github(erro)
        return jsonify(relatorio), 200

    @app.get("/api/perfil")
    def analisar_perfil():
        usuario = (request.args.get("usuario") or "").strip()
        if not usuario:
            return jsonify({"erro": "Informe um usuário do GitHub."}), 400
        try:
            relatorio = analisador_perfil(usuario)
        except ValueError as erro:
            return jsonify({"erro": str(erro)}), 400
        except GitHubApiError as erro:
            return jsonify({"erro": str(erro)}), _status_para_erro_github(erro)
        return jsonify(relatorio), 200

    @app.get("/api/readme")
    def analisar_readme():
        repositorio = (request.args.get("repo") or "").strip()
        if not repositorio:
            return jsonify({"erro": "Informe um repositório no formato usuario/repositorio."}), 400
        try:
            relatorio = analisador_readme(repositorio)
        except ValueError as erro:
            return jsonify({"erro": str(erro)}), 400
        except GitHubApiError as erro:
            return jsonify({"erro": str(erro)}), _status_para_erro_github(erro)
        return jsonify(relatorio), 200

    @app.get("/api/comparar")
    def comparar():
        repositorio_a = (request.args.get("a") or "").strip()
        repositorio_b = (request.args.get("b") or "").strip()
        if not repositorio_a or not repositorio_b:
            return jsonify({"erro": "Informe os dois repositórios para comparação."}), 400
        try:
            relatorio = comparador(repositorio_a, repositorio_b)
        except ValueError as erro:
            return jsonify({"erro": str(erro)}), 400
        except GitHubApiError as erro:
            return jsonify({"erro": str(erro)}), _status_para_erro_github(erro)
        return jsonify(relatorio), 200

    @app.get("/api/historico")
    def historico():
        repositorio = (request.args.get("repo") or "").strip()
        limite_texto = (request.args.get("limite") or "5").strip()
        if not repositorio:
            return jsonify({"erro": "Informe um repositório no formato usuario/repositorio."}), 400
        try:
            limite = int(limite_texto)
        except ValueError:
            return jsonify({"erro": "O limite precisa ser um número inteiro entre 2 e 10."}), 400
        try:
            relatorio = analisador_historico(repositorio, limite=limite)
        except ValueError as erro:
            return jsonify({"erro": str(erro)}), 400
        except GitHubApiError as erro:
            return jsonify({"erro": str(erro)}), _status_para_erro_github(erro)
        return jsonify(relatorio), 200

    @app.get("/api/explicar")
    def explicar():
        repositorio = (request.args.get("repo") or "").strip()
        if not repositorio:
            return jsonify({"erro": "Informe um repositório no formato usuario/repositorio."}), 400
        try:
            relatorio = explicador(repositorio)
        except ValueError as erro:
            return jsonify({"erro": str(erro)}), 400
        except GitHubApiError as erro:
            return jsonify({"erro": str(erro)}), _status_para_erro_github(erro)
        return jsonify(relatorio), 200

    register_lab_routes(app)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)

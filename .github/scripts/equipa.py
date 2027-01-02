import os, json, urllib.request, subprocess

TOKEN = os.environ["GITHUB_TOKEN"]
PEDIDO = os.environ["PEDIDO"]
HOST = "models." + "inference." + "ai." + "azure.com"
URL = f"https://{HOST}/chat/completions"

def chamar_agente(papel, instrucao, contexto):
    print(f"\n>>> [{papel}] A processar...")
    dados = json.dumps({
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": instrucao},
            {"role": "user", "content": contexto}
        ],
        "temperature": 0.2
    }).encode("utf-8")
    req = urllib.request.Request(URL, data=dados, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    })
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]

# Mapeamento do repositorio atual (Analise estrutural)
arvore = []
for root, dirs, files in os.walk("."):
    if ".git" in dirs: dirs.remove(".git")
    for f in files:
        arvore.append(os.path.join(root, f))

# Agente 1: Arquiteto & Engenharia de Software
plano = chamar_agente(
    "1. Arquiteto (Eng. Software & Sistemas)",
    "Analisa a estrutura do repositorio e cria um plano tecnico modular aplicando arquitetura limpa, automacao, seguranca defensiva e analise estrutural.",
    f"Pedido: {PEDIDO}\nFicheiros atuais: {arvore}"
)

# Agente 2: Coder (Implementacao Modular)
codigo_bruto = chamar_agente(
    "2. Coder (Eng. Informatica & Automacao)",
    "Implementa a solucao completa e modular. Retorna APENAS um JSON valido no formato {\"ficheiros\": {\"caminho/nome.ext\": \"conteudo completo\"}}. Sem markdown.",
    f"Pedido: {PEDIDO}\nPlano: {plano}"
)

# Agente 3 & 4: Reviewer + Tester (Analise Estatica, Seguranca & QA)
codigo_final = chamar_agente(
    "3. Reviewer & 4. Tester (Analise Estatica & QA)",
    "Faz auditoria estatica ao JSON, corrige falhas de logica/seguranca, inclui testes automatizados e README.md atualizado. Retorna APENAS JSON valido {\"ficheiros\": {...}}.",
    codigo_bruto
)

limpo = codigo_final.strip()
if limpo.startswith("```"):
    limpo = limpo.split("\n", 1)[1].rsplit("```", 1)[0].strip()

dados_ficheiros = json.loads(limpo)["ficheiros"]

for caminho, conteudo in dados_ficheiros.items():
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"[OK] Ficheiro gravado: {caminho}")

# Agente 5: GitOps (Publicacao)
print("\n>>> [5. GitOps] A publicar no GitHub...")
subprocess.run(["git", "add", "."], check=True)
subprocess.run(["git", "commit", "-m", f"feat(ia): {PEDIDO[:55]}"], check=True)
subprocess.run(["git", "push"], check=True)
print("Concluido com sucesso!")

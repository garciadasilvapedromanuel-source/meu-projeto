import os, json, urllib.request, subprocess

TOKEN = os.environ["GITHUB_TOKEN"]
PEDIDO = os.environ["PEDIDO"]
URL = "https://" + "models." + "github.ai" + "/inference/chat/completions"

def chamar_agente(papel, instrucao, contexto):
    print(f"\n>>> [{papel}] A processar em {URL}...")
    dados = json.dumps({
        "model": "openai/gpt-4o-mini",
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

arvore = []
for root, dirs, files in os.walk("."):
    if ".git" in dirs: dirs.remove(".git")
    for f in files:
        arvore.append(os.path.join(root, f))

plano = chamar_agente(
    "1. Arquiteto (Eng. Software & Sistemas)",
    "Analisa o repositorio e cria um plano tecnico modular aplicando arquitetura limpa, automacao, seguranca defensiva e analise estrutural.",
    f"Pedido: {PEDIDO}\nFicheiros atuais: {arvore}"
)

codigo_bruto = chamar_agente(
    "2. Coder (Eng. Informatica & Automacao)",
    "Implementa a solucao completa. Retorna APENAS JSON valido no formato {\"ficheiros\": {\"caminho/nome.ext\": \"conteudo completo\"}}. Sem markdown.",
    f"Pedido: {PEDIDO}\nPlano: {plano}"
)

codigo_final = chamar_agente(
    "3. Reviewer & 4. Tester (Analise Estatica & QA)",
    "Audita o JSON, corrige falhas, inclui testes automatizados e README.md. Retorna APENAS JSON valido {\"ficheiros\": {...}}.",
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

print("\n>>> [5. GitOps] A publicar no GitHub...")
subprocess.run(["git", "add", "."], check=True)
subprocess.run(["git", "commit", "-m", f"feat(ia): {PEDIDO[:55]}"], check=True)
subprocess.run(["git", "push"], check=True)
print("Concluido com sucesso!")

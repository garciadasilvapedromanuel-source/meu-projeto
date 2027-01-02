import os, json, urllib.request, subprocess

TOKEN = os.environ["GITHUB_TOKEN"]
PEDIDO = os.environ["PEDIDO"]
URL = "https://" + "models.inference." + "azure.com"

def chamar_agente(papel, instrucao, contexto):
    print(f"\n>>> A executar agente: {papel}...")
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

plano = chamar_agente("1. Arquiteto", "Cria um plano tecnico curto com a lista de ficheiros necessarios.", PEDIDO)
codigo_bruto = chamar_agente(
    "2. Coder",
    "Retorna APENAS um JSON valido no formato {\"ficheiros\": {\"caminho/nome.ext\": \"conteudo completo\"}}. Sem markdown, sem blocos ```.",
    f"Pedido: {PEDIDO}\nPlano: {plano}"
)
codigo_revisado = chamar_agente(
    "3. Reviewer & 4. Tester",
    "Corrige eventuais bugs no JSON recebido, adiciona um ficheiro de teste e retorna APENAS o JSON final valido {\"ficheiros\": {...}}.",
    codigo_bruto
)

limpo = codigo_revisado.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
dados_ficheiros = json.loads(limpo)["ficheiros"]

for caminho, conteudo in dados_ficheiros.items():
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"Ficheiro criado: {caminho}")

print("\n>>> A executar agente: 5. GitOps...")
subprocess.run(["git", "add", "."], check=True)
subprocess.run(["git", "commit", "-m", f"feat: {PEDIDO[:50]}"], check=True)
subprocess.run(["git", "push"], check=True)
print("Concluido e publicado no GitHub!")

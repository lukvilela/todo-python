import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).parent
ARQUIVO_TAREFAS = BASE_DIR / "tasks.json"


def carregar_tarefas():
    """Lê o arquivo JSON e retorna a lista de tarefas."""
    if not ARQUIVO_TAREFAS.exists():
        return []

    try:
        with ARQUIVO_TAREFAS.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        # Garante compatibilidade com versões antigas do JSON
        tarefas = []
        for item in dados:
            if isinstance(item, dict):
                tarefas.append({
                    "titulo": item.get("titulo", "").strip(),
                    "concluida": bool(item.get("concluida", False)),
                    "criada_em": item.get("criada_em", datetime.now().strftime("%d/%m/%Y %H:%M"))
                })
        return tarefas
    except (json.JSONDecodeError, OSError) as erro:
        print(f"Erro ao carregar tarefas: {erro}")
        print("Um novo arquivo será usado.\n")
        return []


def salvar_tarefas(tarefas):
    """Salva a lista de tarefas no arquivo JSON."""
    try:
        with ARQUIVO_TAREFAS.open("w", encoding="utf-8") as arquivo:
            json.dump(tarefas, arquivo, ensure_ascii=False, indent=2)
    except OSError as erro:
        print(f"Erro ao salvar tarefas: {erro}")
        input("Pressione Enter para continuar...")


def pausar():
    input("Pressione Enter para continuar...")


def listar_tarefas(tarefas, titulo_lista="\nSuas tarefas:"):
    if not tarefas:
        print("\nNenhuma tarefa para exibir.\n")
        return

    print(titulo_lista)
    for i, tarefa in enumerate(tarefas, start=1):
        status = "X" if tarefa["concluida"] else " "
        criada_em = tarefa.get("criada_em", "-")
        print(f"{i}. [{status}] {tarefa['titulo']}  (criada em: {criada_em})")
    print()


def listar_tarefas_filtradas(tarefas):
    print("Filtro de visualização:")
    print("1. Todas")
    print("2. Pendentes")
    print("3. Concluídas")
    escolha = input("Escolha o filtro: ").strip()
    print()

    if escolha == "1":
        listar_tarefas(tarefas, "\nTodas as tarefas:")
    elif escolha == "2":
        pendentes = [t for t in tarefas if not t["concluida"]]
        listar_tarefas(pendentes, "\nTarefas pendentes:")
    elif escolha == "3":
        concluidas = [t for t in tarefas if t["concluida"]]
        listar_tarefas(concluidas, "\nTarefas concluídas:")
    else:
        print("Filtro inválido.\n")


def adicionar_tarefa(tarefas):
    titulo = input("Digite o nome da tarefa: ").strip()
    if not titulo:
        print("Tarefa vazia não foi adicionada.\n")
        return

    tarefas.append({
        "titulo": titulo,
        "concluida": False,
        "criada_em": datetime.now().strftime("%d/%m/%Y %H:%M")
    })
    salvar_tarefas(tarefas)
    print("Tarefa adicionada com sucesso.\n")


def escolher_indice(tarefas, mensagem):
    listar_tarefas(tarefas)
    if not tarefas:
        return None

    try:
        indice = int(input(mensagem)) - 1
        if indice < 0 or indice >= len(tarefas):
            print("Número inválido.\n")
            return None
        return indice
    except ValueError:
        print("Digite um número válido.\n")
        return None


def marcar_concluida(tarefas):
    indice = escolher_indice(tarefas, "Número da tarefa concluída: ")
    if indice is None:
        return

    tarefas[indice]["concluida"] = True
    salvar_tarefas(tarefas)
    print("Tarefa marcada como concluída.\n")


def desmarcar_concluida(tarefas):
    indice = escolher_indice(tarefas, "Número da tarefa para marcar como pendente: ")
    if indice is None:
        return

    tarefas[indice]["concluida"] = False
    salvar_tarefas(tarefas)
    print("Tarefa marcada como pendente.\n")


def remover_tarefa(tarefas):
    indice = escolher_indice(tarefas, "Número da tarefa para remover: ")
    if indice is None:
        return

    removida = tarefas.pop(indice)
    salvar_tarefas(tarefas)
    print(f"Tarefa removida: {removida['titulo']}\n")


def editar_tarefa(tarefas):
    indice = escolher_indice(tarefas, "Número da tarefa para editar: ")
    if indice is None:
        return

    novo_titulo = input("Novo título da tarefa: ").strip()
    if not novo_titulo:
        print("Título vazio. Nenhuma alteração foi feita.\n")
        return

    antigo_titulo = tarefas[indice]["titulo"]
    tarefas[indice]["titulo"] = novo_titulo
    salvar_tarefas(tarefas)
    print(f"Tarefa editada: '{antigo_titulo}' -> '{novo_titulo}'\n")


def limpar_concluidas(tarefas):
    antes = len(tarefas)
    tarefas[:] = [t for t in tarefas if not t["concluida"]]
    removidas = antes - len(tarefas)
    salvar_tarefas(tarefas)
    print(f"{removidas} tarefa(s) concluída(s) removida(s).\n")


def buscar_tarefas(tarefas):
    termo = input("Digite um termo para buscar: ").strip().lower()
    if not termo:
        print("Busca vazia.\n")
        return

    resultados = [t for t in tarefas if termo in t["titulo"].lower()]
    listar_tarefas(resultados, f"\nResultados para '{termo}':")


def mostrar_resumo(tarefas):
    total = len(tarefas)
    concluidas = sum(1 for t in tarefas if t["concluida"])
    pendentes = total - concluidas
    print("=== Resumo ===")
    print(f"Total: {total}")
    print(f"Pendentes: {pendentes}")
    print(f"Concluídas: {concluidas}\n")


def mostrar_menu():
    print("=== Lista de Tarefas ===")
    print("1. Listar tarefas")
    print("2. Adicionar tarefa")
    print("3. Marcar tarefa como concluída")
    print("4. Remover tarefa")
    print("5. Editar tarefa")
    print("6. Desmarcar tarefa concluída")
    print("7. Buscar tarefa")
    print("8. Limpar tarefas concluídas")
    print("9. Resumo")
    print("0. Sair")


def main():
    tarefas = carregar_tarefas()

    while True:
        try:
            mostrar_menu()
            opcao = input("Escolha uma opção: ").strip()
            print()

            if opcao == "1":
                listar_tarefas_filtradas(tarefas)
                pausar()
            elif opcao == "2":
                adicionar_tarefa(tarefas)
                pausar()
            elif opcao == "3":
                marcar_concluida(tarefas)
                pausar()
            elif opcao == "4":
                remover_tarefa(tarefas)
                pausar()
            elif opcao == "5":
                editar_tarefa(tarefas)
                pausar()
            elif opcao == "6":
                desmarcar_concluida(tarefas)
                pausar()
            elif opcao == "7":
                buscar_tarefas(tarefas)
                pausar()
            elif opcao == "8":
                limpar_concluidas(tarefas)
                pausar()
            elif opcao == "9":
                mostrar_resumo(tarefas)
                pausar()
            elif opcao == "0":
                print("Até mais!")
                break
            else:
                print("Opção inválida. Tente novamente.\n")
                pausar()

            print()

        except KeyboardInterrupt:
            print("\n\nPrograma encerrado pelo usuário.")
            break
        except Exception as erro:
            print(f"\nO programa encontrou um erro inesperado: {erro}\n")
            pausar()


if __name__ == "__main__":
    main()

import json
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


BASE_DIR = Path(__file__).parent
ARQUIVO_TAREFAS = BASE_DIR / "tasks.json"


def carregar_tarefas():
    if not ARQUIVO_TAREFAS.exists():
        return []

    try:
        with ARQUIVO_TAREFAS.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        tarefas = []
        for item in dados:
            if isinstance(item, dict):
                tarefas.append({
                    "titulo": item.get("titulo", "").strip(),
                    "concluida": bool(item.get("concluida", False)),
                    "criada_em": item.get("criada_em", datetime.now().strftime("%d/%m/%Y %H:%M"))
                })
        return tarefas
    except Exception:
        return []


def salvar_tarefas(tarefas):
    with ARQUIVO_TAREFAS.open("w", encoding="utf-8") as arquivo:
        json.dump(tarefas, arquivo, ensure_ascii=False, indent=2)


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Lista de Tarefas")
        self.root.geometry("720x480")
        self.tarefas = carregar_tarefas()

        self.frame_top = ttk.Frame(root, padding=10)
        self.frame_top.pack(fill="x")

        self.entry_tarefa = ttk.Entry(self.frame_top)
        self.entry_tarefa.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.btn_add = ttk.Button(self.frame_top, text="Adicionar", command=self.adicionar_tarefa)
        self.btn_add.pack(side="left")

        self.frame_lista = ttk.Frame(root, padding=(10, 0, 10, 10))
        self.frame_lista.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(self.frame_lista, columns=("status", "criada_em"), show="tree headings")
        self.tree.heading("#0", text="Tarefa")
        self.tree.heading("status", text="Status")
        self.tree.heading("criada_em", text="Criada em")
        self.tree.column("#0", width=360)
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("criada_em", width=180, anchor="center")
        self.tree.pack(fill="both", expand=True)

        self.frame_buttons = ttk.Frame(root, padding=10)
        self.frame_buttons.pack(fill="x")

        ttk.Button(self.frame_buttons, text="Concluir", command=self.concluir_tarefa).pack(side="left", padx=4)
        ttk.Button(self.frame_buttons, text="Pendente", command=self.desmarcar_tarefa).pack(side="left", padx=4)
        ttk.Button(self.frame_buttons, text="Editar", command=self.editar_tarefa).pack(side="left", padx=4)
        ttk.Button(self.frame_buttons, text="Remover", command=self.remover_tarefa).pack(side="left", padx=4)
        ttk.Button(self.frame_buttons, text="Atualizar", command=self.atualizar_lista).pack(side="right", padx=4)

        self.atualizar_lista()

    def atualizar_lista(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for i, tarefa in enumerate(self.tarefas):
            status = "Concluída" if tarefa["concluida"] else "Pendente"
            self.tree.insert("", "end", iid=str(i), text=tarefa["titulo"], values=(status, tarefa.get("criada_em", "-")))

    def adicionar_tarefa(self):
        titulo = self.entry_tarefa.get().strip()
        if not titulo:
            messagebox.showwarning("Aviso", "Digite um nome para a tarefa.")
            return

        self.tarefas.append({
            "titulo": titulo,
            "concluida": False,
            "criada_em": datetime.now().strftime("%d/%m/%Y %H:%M")
        })
        salvar_tarefas(self.tarefas)
        self.entry_tarefa.delete(0, tk.END)
        self.atualizar_lista()

    def obter_indice_selecionado(self):
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showinfo("Informação", "Selecione uma tarefa.")
            return None
        return int(selecionado[0])

    def concluir_tarefa(self):
        indice = self.obter_indice_selecionado()
        if indice is None:
            return
        self.tarefas[indice]["concluida"] = True
        salvar_tarefas(self.tarefas)
        self.atualizar_lista()

    def desmarcar_tarefa(self):
        indice = self.obter_indice_selecionado()
        if indice is None:
            return
        self.tarefas[indice]["concluida"] = False
        salvar_tarefas(self.tarefas)
        self.atualizar_lista()

    def editar_tarefa(self):
        indice = self.obter_indice_selecionado()
        if indice is None:
            return
        atual = self.tarefas[indice]["titulo"]
        novo_titulo = simpledialog.askstring("Editar tarefa", "Novo título:", initialvalue=atual)
        if not novo_titulo:
            return
        self.tarefas[indice]["titulo"] = novo_titulo.strip()
        salvar_tarefas(self.tarefas)
        self.atualizar_lista()

    def remover_tarefa(self):
        indice = self.obter_indice_selecionado()
        if indice is None:
            return
        titulo = self.tarefas[indice]["titulo"]
        confirmar = messagebox.askyesno("Remover", f"Deseja remover '{titulo}'?")
        if confirmar:
            self.tarefas.pop(indice)
            salvar_tarefas(self.tarefas)
            self.atualizar_lista()


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()

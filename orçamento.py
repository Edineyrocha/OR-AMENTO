import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class SistemaOficinaGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Oficina Video Games - Sistema de Gestão")
        self.root.geometry("950x750") 
        self.root.configure(padx=10, pady=10)

        self.conectar_banco()
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        self.tab_cadastro = ttk.Frame(self.notebook)
        self.tab_busca = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_cadastro, text="Cadastrar Nova OS")
        self.notebook.add(self.tab_busca, text="Buscar e Editar OS")

        self.criar_aba_cadastro()
        self.criar_aba_busca()

    def conectar_banco(self):
        self.conn = sqlite3.connect('oficina_games.db')
        self.cursor = self.conn.cursor()
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS ordens_servico (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                telefone TEXT,
                equipamento TEXT NOT NULL,
                modelo TEXT,
                numero_serie TEXT,
                defeito TEXT,
                status TEXT DEFAULT 'Aguardando Avaliação',
                reparo TEXT DEFAULT '',
                componentes TEXT DEFAULT '',
                preco REAL DEFAULT 0.0,
                garantia TEXT DEFAULT '',
                observacao TEXT DEFAULT ''
            )
        ''')
        self.conn.commit()

    # ==========================================
    # ABA 1: CADASTRO DE OS
    # ==========================================
    def criar_aba_cadastro(self):
        frame_form = tk.LabelFrame(self.tab_cadastro, text="Dados de Entrada", padx=10, pady=10)
        frame_form.pack(fill="x", padx=10, pady=10)

        tk.Label(frame_form, text="Nome do Cliente:").grid(row=0, column=0, sticky="w")
        self.ent_cliente = tk.Entry(frame_form, width=40)
        self.ent_cliente.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Telefone:").grid(row=0, column=2, sticky="w", padx=(15, 0))
        self.ent_telefone = tk.Entry(frame_form, width=20)
        self.ent_telefone.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(frame_form, text="Equipamento (Ex: PS5):").grid(row=1, column=0, sticky="w")
        self.ent_equip = tk.Entry(frame_form, width=40)
        self.ent_equip.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Modelo:").grid(row=1, column=2, sticky="w", padx=(15, 0))
        self.ent_modelo = tk.Entry(frame_form, width=20)
        self.ent_modelo.grid(row=1, column=3, padx=5, pady=5)

        tk.Label(frame_form, text="Nº de Série:").grid(row=2, column=0, sticky="w")
        self.ent_serie = tk.Entry(frame_form, width=40)
        self.ent_serie.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Defeito Relatado:").grid(row=2, column=2, sticky="w", padx=(15, 0))
        self.ent_defeito = tk.Entry(frame_form, width=40)
        self.ent_defeito.grid(row=2, column=3, padx=5, pady=5, sticky="w")

        btn_salvar = tk.Button(frame_form, text="Salvar Ordem de Serviço", command=self.salvar_os, bg="#0052cc", fg="white", font=("Arial", 10, "bold"))
        btn_salvar.grid(row=3, column=0, columnspan=4, pady=(20, 5))

    def salvar_os(self):
        cliente = self.ent_cliente.get().strip()
        telefone = self.ent_telefone.get().strip()
        equipamento = self.ent_equip.get().strip()
        modelo = self.ent_modelo.get().strip()
        serie = self.ent_serie.get().strip()
        defeito = self.ent_defeito.get().strip()

        if not cliente or not equipamento:
            messagebox.showwarning("Aviso", "Preencha o Nome do Cliente e o Equipamento.")
            return

        try:
            self.cursor.execute('''
                INSERT INTO ordens_servico (cliente, telefone, equipamento, modelo, numero_serie, defeito)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (cliente, telefone, equipamento, modelo, serie, defeito))
            self.conn.commit()
            
            for entry in (self.ent_cliente, self.ent_telefone, self.ent_equip, self.ent_modelo, self.ent_serie, self.ent_defeito):
                entry.delete(0, tk.END)
                
            messagebox.showinfo("Sucesso", "OS gerada com sucesso!")
            self.buscar_os("")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {e}")

    # ==========================================
    # ABA 2: BUSCA E EDIÇÃO DE OS
    # ==========================================
    def criar_aba_busca(self):
        frame_busca = tk.Frame(self.tab_busca, padx=10, pady=10)
        frame_busca.pack(fill="x")

        tk.Label(frame_busca, text="Buscar por Nome do Cliente:").pack(side="left")
        self.ent_busca = tk.Entry(frame_busca, width=40)
        self.ent_busca.pack(side="left", padx=10)
        
        btn_buscar = tk.Button(frame_busca, text="Buscar", command=lambda: self.buscar_os(self.ent_busca.get()))
        btn_buscar.pack(side="left")
        
        btn_limpar = tk.Button(frame_busca, text="Listar Todas", command=lambda: self.buscar_os(""))
        btn_limpar.pack(side="left", padx=5)

        frame_tabela = tk.Frame(self.tab_busca, padx=10)
        frame_tabela.pack(fill="both", expand=True)

        colunas = ("ID", "Cliente", "Equipamento", "Status")
        self.tabela = ttk.Treeview(frame_tabela, columns=colunas, show="headings", height=5)
        
        larguras = [40, 300, 200, 150]
        for col, larg in zip(colunas, larguras):
            self.tabela.heading(col, text=col)
            self.tabela.column(col, width=larg, anchor="center")
            
        self.tabela.pack(side="left", fill="both", expand=True)
        
        # MUDANÇA AQUI: De <Double-1> para <<TreeviewSelect>> (Clique simples)
        self.tabela.bind("<<TreeviewSelect>>", self.carregar_os_selecionada)

        frame_edicao = tk.LabelFrame(self.tab_busca, text="Painel do Técnico (Edição)", padx=10, pady=10)
        frame_edicao.pack(fill="both", expand=True, padx=10, pady=10)

        self.id_os_editando = tk.StringVar()

        tk.Label(frame_edicao, text="ID da OS:").grid(row=0, column=0, sticky="w")
        tk.Label(frame_edicao, textvariable=self.id_os_editando, fg="red", font=("Arial", 10, "bold")).grid(row=0, column=1, sticky="w")

        tk.Label(frame_edicao, text="Status:").grid(row=0, column=2, sticky="w", padx=(15, 0))
        self.combo_status = ttk.Combobox(frame_edicao, values=["Aguardando Avaliação", "Orçamento Reprovado", "Aguardando Peças", "Em Manutenção", "Concluído", "Entregue"], width=25)
        self.combo_status.grid(row=0, column=3, sticky="w", padx=5)

        tk.Label(frame_edicao, text="Preço do Serviço (R$):").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_preco = tk.Entry(frame_edicao, width=20)
        self.ent_preco.grid(row=1, column=1, sticky="w", padx=5)

        tk.Label(frame_edicao, text="Garantia (Ex: 3 Meses):").grid(row=1, column=2, sticky="w", padx=(15, 0))
        self.ent_garantia = tk.Entry(frame_edicao, width=20)
        self.ent_garantia.grid(row=1, column=3, sticky="w", padx=5)

        tk.Label(frame_edicao, text="Descrição do Reparo:").grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))
        tk.Label(frame_edicao, text="Componentes Utilizados:").grid(row=2, column=2, columnspan=2, sticky="w", padx=(15, 0), pady=(10, 0))

        self.txt_reparo = tk.Text(frame_edicao, width=40, height=4, wrap="word")
        self.txt_reparo.grid(row=3, column=0, columnspan=2, sticky="w", padx=5)

        self.txt_componentes = tk.Text(frame_edicao, width=40, height=4, wrap="word")
        self.txt_componentes.grid(row=3, column=2, columnspan=2, sticky="w", padx=(15, 5))

        tk.Label(frame_edicao, text="Observações Gerais / Internas:").grid(row=4, column=0, columnspan=4, sticky="w", pady=(10, 0))
        self.txt_observacao = tk.Text(frame_edicao, width=85, height=3, wrap="word")
        self.txt_observacao.grid(row=5, column=0, columnspan=4, sticky="w", padx=5)

        btn_atualizar = tk.Button(frame_edicao, text="Salvar Atualizações da OS", command=self.atualizar_os, bg="#28a745", fg="white", font=("Arial", 10, "bold"))
        btn_atualizar.grid(row=6, column=0, columnspan=4, pady=(15, 0))

        self.buscar_os("")

    def buscar_os(self, nome_busca):
        for linha in self.tabela.get_children():
            self.tabela.delete(linha)
            
        pesquisa = f"%{nome_busca}%"
        self.cursor.execute("SELECT id, cliente, equipamento, status FROM ordens_servico WHERE cliente LIKE ? ORDER BY id DESC", (pesquisa,))
        linhas = self.cursor.fetchall()
        
        for linha in linhas:
            self.tabela.insert("", tk.END, values=linha)

    def carregar_os_selecionada(self, event):
        selecionado = self.tabela.selection()
        if not selecionado: 
            return
        
        # MUDANÇA AQUI: Pegando o primeiro item da tupla de seleção
        item = self.tabela.item(selecionado[0])
        id_os = item['values'][0]
        
        self.cursor.execute("SELECT status, reparo, componentes, preco, garantia, observacao FROM ordens_servico WHERE id=?", (id_os,))
        dados = self.cursor.fetchone()
        
        if dados:
            # MUDANÇA AQUI: Proteção contra valores nulos (None) do banco de dados
            status = dados[0] if dados[0] else ""
            reparo = dados[1] if dados[1] else ""
            componentes = dados[2] if dados[2] else ""
            preco = dados[3] if dados[3] is not None else 0.0
            garantia = dados[4] if dados[4] else ""
            observacao = dados[5] if dados[5] else ""

            self.id_os_editando.set(str(id_os))
            self.combo_status.set(status)
            
            self.ent_preco.delete(0, tk.END)
            self.ent_preco.insert(0, str(preco))
            
            self.ent_garantia.delete(0, tk.END)
            self.ent_garantia.insert(0, garantia)

            self.txt_reparo.delete("1.0", tk.END)
            self.txt_reparo.insert(tk.END, reparo)
            
            self.txt_componentes.delete("1.0", tk.END)
            self.txt_componentes.insert(tk.END, componentes)

            self.txt_observacao.delete("1.0", tk.END)
            self.txt_observacao.insert(tk.END, observacao)

    def atualizar_os(self):
        id_os = self.id_os_editando.get()
        if not id_os:
            messagebox.showwarning("Aviso", "Selecione uma OS na tabela primeiro.")
            return

        status = self.combo_status.get()
        garantia = self.ent_garantia.get()
        
        reparo = self.txt_reparo.get("1.0", tk.END).strip()
        componentes = self.txt_componentes.get("1.0", tk.END).strip()
        observacao = self.txt_observacao.get("1.0", tk.END).strip()
        
        try:
            preco = float(self.ent_preco.get().replace(',', '.'))
        except ValueError:
            preco = 0.0

        try:
            self.cursor.execute('''
                UPDATE ordens_servico 
                SET status=?, reparo=?, componentes=?, preco=?, garantia=?, observacao=?
                WHERE id=?
            ''', (status, reparo, componentes, preco, garantia, observacao, id_os))
            self.conn.commit()
            
            messagebox.showinfo("Sucesso", f"OS {id_os} atualizada com sucesso!")
            self.buscar_os(self.ent_busca.get())
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar OS: {e}")

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaOficinaGUI(root)
    root.mainloop()
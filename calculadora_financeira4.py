import tkinter as tk
from tkinter import ttk, messagebox
import random
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

class CalculadoraFinanceira:
    def __init__(self):
        self.resultados = {}
        self.funcionarios_detalhes = []
        self.historico = []  # Para armazenar histórico de cálculos
    
    def calcular_tudo(self, preco_produto, custo_produto, qtd_vendida_dia, 
                     dias_uteis, comissao_percent, comissao_producao_percent,
                     folha_pagamento, custos_fixos, meta_empresa):
        
        qtd_total_mes = qtd_vendida_dia * dias_uteis
        receita_bruta = preco_produto * qtd_total_mes
        custo_produtos_total = custo_produto * qtd_total_mes
        
        # Calcular totais de vendas e produção
        total_vendas_funcionarios = sum(func['vendas_mes'] for func in self.funcionarios_detalhes)
        total_producao_funcionarios = sum(func['producao_mes'] for func in self.funcionarios_detalhes)
        
        # Verificar metas
        meta_empresa_atingida = total_vendas_funcionarios >= meta_empresa
        
        # Calcular comissões individuais
        comissoes_total = 0
        funcionarios_com_comissao = 0
        
        for funcionario in self.funcionarios_detalhes:
            comissao_func = 0
            
            if funcionario['cargo'] == "Vendedor":
                # Vendedor: comissão se atingir meta individual
                if funcionario['vendas_mes'] >= funcionario['meta_individual']:
                    comissao_func = funcionario['vendas_mes'] * (comissao_percent / 100)
                    funcionarios_com_comissao += 1
            
            elif funcionario['cargo'] == "Gerente":
                # Gerente: comissão se empresa atingir meta
                if meta_empresa_atingida and funcionario['recebe_comissao']:
                    comissao_func = total_vendas_funcionarios * (comissao_percent / 100) * 0.5  # 50% da comissão normal
                    funcionarios_com_comissao += 1
            
            elif funcionario['cargo'] == "Operador de Produção":
                # Operador: comissão por produtividade se atingir meta
                if funcionario['producao_mes'] >= funcionario['meta_producao'] and funcionario['recebe_comissao']:
                    comissao_func = funcionario['producao_mes'] * (comissao_producao_percent / 100)
                    funcionarios_com_comissao += 1
            
            funcionario['comissao'] = comissao_func
            comissoes_total += comissao_func
        
        custos_totais = custo_produtos_total + folha_pagamento + comissoes_total + custos_fixos
        lucro_bruto = receita_bruta - custo_produtos_total
        lucro_liquido = receita_bruta - custos_totais
        margem_lucro = (lucro_liquido / receita_bruta * 100) if receita_bruta > 0 else 0
        
        self.resultados = {
            "Receita Bruta": receita_bruta,
            "Custo Produtos": custo_produtos_total,
            "Comissões": comissoes_total,
            "Folha Pagamento": folha_pagamento,
            "Custos Fixos": custos_fixos,
            "Lucro Bruto": lucro_bruto,
            "Lucro Líquido": lucro_liquido,
            "Margem Lucro": margem_lucro,
            "Funcionários com Comissão": funcionarios_com_comissao,
            "Total Vendas": total_vendas_funcionarios,
            "Total Produção": total_producao_funcionarios,
            "Meta Empresa Atingida": meta_empresa_atingida
        }
        
        # Adicionar ao histórico
        self.historico.append(self.resultados.copy())
    
    def obter_resultados(self):
        return self.resultados
    
    def obter_funcionarios_detalhes(self):
        return self.funcionarios_detalhes
    
    def obter_historico(self):
        return self.historico
    
    def adicionar_funcionario_detalhes(self, funcionario):
        self.funcionarios_detalhes.append(funcionario)
    
    def limpar_funcionarios_detalhes(self):
        self.funcionarios_detalhes = []

class CalculadoraFinanceiraApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Calculadora Financeira - Sistema Completo")
        self.geometry("1400x900")
        self.calculadora = CalculadoraFinanceira()
        
        # Cores
        self.cor_lucro = "#2E8B57"  # Verde
        self.cor_prejuizo = "#DC143C"  # Vermelho
        self.cor_neutra = "#000000"  # Preto
        
        self.setup_ui()
        
    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.aba_produtos = tk.Frame(self.notebook)
        self.aba_funcionarios = tk.Frame(self.notebook)
        self.aba_metas = tk.Frame(self.notebook)
        self.aba_custos = tk.Frame(self.notebook)
        self.aba_resultados = tk.Frame(self.notebook)
        self.aba_estatisticas = tk.Frame(self.notebook)
        self.aba_graficos = tk.Frame(self.notebook)
        self.aba_criadores = tk.Frame(self.notebook)
        
        self.notebook.add(self.aba_produtos, text="📦 Produtos")
        self.notebook.add(self.aba_funcionarios, text="👥 Funcionários")
        self.notebook.add(self.aba_metas, text="🎯 Metas & Vendas")
        self.notebook.add(self.aba_custos, text="💰 Custos Fixos")
        self.notebook.add(self.aba_resultados, text="📊 Resultados")
        self.notebook.add(self.aba_estatisticas, text="📈 Estatísticas")
        self.notebook.add(self.aba_graficos, text="📉 Gráficos Financeiros")
        self.notebook.add(self.aba_criadores, text="👨‍💻 Criadores")
        
        self.setup_aba_produtos()
        self.setup_aba_funcionarios()
        self.setup_aba_metas()
        self.setup_aba_custos()
        self.setup_aba_resultados()
        self.setup_aba_estatisticas()
        self.setup_aba_graficos()
        self.setup_aba_criadores()
    
    def setup_aba_produtos(self):
        frame = tk.Frame(self.aba_produtos)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="Configuração de Produtos", font=("Arial", 14, "bold")).pack(pady=10)
        
        campos = [
            ("Preço do Produto (R$):", "entry_preco"),
            ("Custo do Produto (R$):", "entry_custo"),
            ("Quantidade Vendida por Dia:", "entry_qtd_dia"),
            ("Dias Úteis no Mês:", "entry_dias_uteis")
        ]
        
        for texto, nome in campos:
            tk.Label(frame, text=texto).pack()
            entry = tk.Entry(frame, width=30)
            entry.pack(pady=2)
            setattr(self, nome, entry)
        
        self.entry_dias_uteis.insert(0, "22")
        
        tk.Label(frame, text="Percentual de Comissão Vendas (%):").pack(pady=(10,0))
        self.entry_comissao = tk.Entry(frame, width=30)
        self.entry_comissao.insert(0, "5")
        self.entry_comissao.pack(pady=2)
        
        tk.Label(frame, text="Percentual de Comissão Produção (%):").pack(pady=(10,0))
        self.entry_comissao_producao = tk.Entry(frame, width=30)
        self.entry_comissao_producao.insert(0, "3")
        self.entry_comissao_producao.pack(pady=2)
    
    def setup_aba_funcionarios(self):
        frame = tk.Frame(self.aba_funcionarios)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="Gestão de Funcionários", font=("Arial", 14, "bold")).pack(pady=10)
        
        columns = ("Nome", "Cargo", "Salário (R$)", "Comissão", "Meta Vendas", "Meta Produção")
        self.funcionarios_tree = ttk.Treeview(frame, columns=columns, show="headings", height=8)
        
        for col in columns:
            self.funcionarios_tree.heading(col, text=col)
            self.funcionarios_tree.column(col, width=120)
        
        self.funcionarios_tree.pack(pady=5, fill="both", expand=True)
        
        # Frame do formulário
        form_frame = tk.Frame(frame)
        form_frame.pack(pady=10, fill="x")
        
        # Nome
        tk.Label(form_frame, text="Nome:").grid(row=0, column=0, padx=2, pady=2)
        self.entry_nome_func = tk.Entry(form_frame, width=15)
        self.entry_nome_func.grid(row=0, column=1, padx=2, pady=2)
        
        # Cargo (Combobox)
        tk.Label(form_frame, text="Cargo:").grid(row=0, column=2, padx=2, pady=2)
        self.cargo_var = tk.StringVar()
        cargos = ["Vendedor", "Gerente", "Operador de Produção", "Contábil", "Administrativo", "TI", "RH", "Marketing", "Outros"]
        self.combo_cargo = ttk.Combobox(form_frame, textvariable=self.cargo_var, values=cargos, width=15, state="readonly")
        self.combo_cargo.grid(row=0, column=3, padx=2, pady=2)
        self.combo_cargo.bind("<<ComboboxSelected>>", self.on_cargo_selected)
        
        # Salário
        tk.Label(form_frame, text="Salário (R$):").grid(row=0, column=4, padx=2, pady=2)
        self.entry_salario = tk.Entry(form_frame, width=15)
        self.entry_salario.grid(row=0, column=5, padx=2, pady=2)
        
        # Comissão para Gerente and Operador
        self.comissao_var = tk.StringVar(value="nao")
        self.frame_comissao = tk.Frame(form_frame)
        self.frame_comissao.grid(row=1, column=3, columnspan=2, padx=2, pady=2)
        self.frame_comissao.grid_remove()
        
        tk.Label(self.frame_comissao, text="Comissão?").pack(side="left")
        tk.Radiobutton(self.frame_comissao, text="Sim", variable=self.comissao_var, value="sim").pack(side="left", padx=2)
        tk.Radiobutton(self.frame_comissao, text="Não", variable=self.comissao_var, value="nao").pack(side="left", padx=2)
        
        # Botões
        btn_add = tk.Button(form_frame, text="Adicionar", command=self.adicionar_funcionario, bg="lightblue")
        btn_add.grid(row=0, column=6, padx=5, pady=2)
        
        btn_remover = tk.Button(form_frame, text="Remover", command=self.remover_funcionario, bg="lightcoral")
        btn_remover.grid(row=0, column=7, padx=5, pady=2)
    
    def setup_aba_metas(self):
        frame = tk.Frame(self.aba_metas)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="Metas e Vendas dos Funcionários", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Meta da Empresa
        meta_frame = tk.LabelFrame(frame, text="Meta da Empresa", font=("Arial", 12, "bold"))
        meta_frame.pack(pady=10, fill="x", padx=10)
        
        tk.Label(meta_frame, text="Meta de Vendas Mensal da Empresa (R$):").pack()
        self.entry_meta_empresa = tk.Entry(meta_frame, width=30)
        self.entry_meta_empresa.pack(pady=5)
        
        # Frame para vendas e produção dos funcionários
        dados_frame = tk.LabelFrame(frame, text="Dados Mensais dos Funcionários", font=("Arial", 12, "bold"))
        dados_frame.pack(pady=10, fill="both", expand=True, padx=10)
        
        # Treeview para editar vendas e produção
        columns_dados = ("Nome", "Cargo", "Vendas no Mês (R$)", "Produção no Mês (unid.)", "Meta Vendas", "Meta Produção")
        self.dados_tree = ttk.Treeview(dados_frame, columns=columns_dados, show="headings", height=6)
        
        for col in columns_dados:
            self.dados_tree.heading(col, text=col)
            self.dados_tree.column(col, width=120)
        
        self.dados_tree.pack(pady=5, fill="both", expand=True)
        
        # Botão para carregar funcionários
        btn_carregar = tk.Button(dados_frame, text="Carregar Funcionários", command=self.carregar_funcionarios_dados, bg="lightgreen")
        btn_carregar.pack(pady=5)
        
        # Botão para editar dados
        btn_editar = tk.Button(dados_frame, text="Editar Dados", command=self.editar_dados_funcionario, bg="lightyellow")
        btn_editar.pack(pady=5)
    
    def setup_aba_custos(self):
        frame = tk.Frame(self.aba_custos)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="Custos Fixos", font=("Arial", 14, "bold")).pack(pady=10)
        
        custos = [
            ("Aluguel (R$):", "entry_aluguel"),
            ("Água (R$):", "entry_agua"),
            ("Luz (R$):", "entry_luz"),
            ("Internet/Telefone (R$):", "entry_internet"),
            ("Manutenção (R$):", "entry_manutencao"),
            ("Outros Custos (R$):", "entry_outros")
        ]
        
        for texto, nome in custos:
            tk.Label(frame, text=texto).pack()
            entry = tk.Entry(frame, width=30)
            entry.pack(pady=2)
            setattr(self, nome, entry)
    
    def setup_aba_resultados(self):
        frame = tk.Frame(self.aba_resultados)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="Resultados Financeiros", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Mensagem de lucro/prejuízo
        self.label_mensagem = tk.Label(frame, text="", font=("Arial", 18, "bold"))
        self.label_mensagem.pack(pady=10)
        
        # Botão calcular
        btn_calcular = tk.Button(frame, text="🔄 CALCULAR RESULTADOS", 
                               command=self.calcular_resultados, 
                               font=("Arial", 14, "bold"),
                               bg="#4CAF50",
                               fg="white",
                               height=2,
                               width=30)
        btn_calcular.pack(pady=20)
        
        # Frame dos resultados
        self.resultados_frame = tk.Frame(frame)
        self.resultados_frame.pack(pady=10, fill="both", expand=True)
        
        self.labels_resultados = {}
        metricas = [
            "Receita Bruta", "Custo Produtos", "Comissões", "Folha Pagamento",
            "Custos Fixos", "Lucro Bruto", "Lucro Líquido", "Margem Lucro",
            "Funcionários com Comissão", "Total Vendas", "Total Produção"
        ]
        
        for i, metrica in enumerate(metricas):
            label_frame = tk.Frame(self.resultados_frame, relief="ridge", bd=2, bg="#f0f0f0")
            label_frame.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="nsew")
            
            tk.Label(label_frame, text=f"{metrica}:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack()
            self.labels_resultados[metrica] = tk.Label(label_frame, text="R$ 0,00", font=("Arial", 11), bg="#f0f0f0")
            self.labels_resultados[metrica].pack()
    
    def setup_aba_estatisticas(self):
        frame = tk.Frame(self.aba_estatisticas)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="Estatísticas e Relatórios", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Treeview para estatísticas
        columns_estat = ("Nome", "Cargo", "Salário", "Comissão", "Total Recebido", "Meta Atingida", "Desempenho")
        self.estatisticas_tree = ttk.Treeview(frame, columns=columns_estat, show="headings", height=12)
        
        for col in columns_estat:
            self.estatisticas_tree.heading(col, text=col)
            self.estatisticas_tree.column(col, width=120)
        
        self.estatisticas_tree.pack(pady=5, fill="both", expand=True)
        
        # Frame para melhores performers
        performers_frame = tk.Frame(frame)
        performers_frame.pack(pady=10, fill="x")
        
        self.label_melhor_vendedor = tk.Label(performers_frame, text="Melhor Vendedor: -", font=("Arial", 12, "bold"))
        self.label_melhor_vendedor.pack(side="left", padx=10)
        
        self.label_melhor_operador = tk.Label(performers_frame, text="Melhor Operador: -", font=("Arial", 12, "bold"))
        self.label_melhor_operador.pack(side="left", padx=10)
        
        self.label_total_comissoes = tk.Label(performers_frame, text="Total Comissões: R$ 0,00", font=("Arial", 12, "bold"))
        self.label_total_comissoes.pack(side="left", padx=10)
        
        # Botão para exportar para Excel
        btn_exportar = tk.Button(frame, text="📊 Exportar para Excel", command=self.exportar_excel, 
                               bg="#2196F3", fg="white", font=("Arial", 12, "bold"))
        btn_exportar.pack(pady=10)
    
    def setup_aba_graficos(self):
        frame = tk.Frame(self.aba_graficos)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="Gráficos Financeiros - Análise R, C, L", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Frame para os dois gráficos
        graficos_container = tk.Frame(frame)
        graficos_container.pack(pady=10, fill="both", expand=True)
        
        # Gráfico 1: Receita, Custo, Lucro
        frame_grafico1 = tk.LabelFrame(graficos_container, text="Análise Financeira (R, C, L)", font=("Arial", 12, "bold"))
        frame_grafico1.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        frame_grafico1.grid_rowconfigure(0, weight=1)
        frame_grafico1.grid_columnconfigure(0, weight=1)
        
        self.grafico1_frame = tk.Frame(frame_grafico1, bg="white", relief="sunken", bd=2)
        self.grafico1_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        # Gráfico 2: Desempenho dos Funcionários
        frame_grafico2 = tk.LabelFrame(graficos_container, text="Desempenho dos Funcionários", font=("Arial", 12, "bold"))
        frame_grafico2.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        frame_grafico2.grid_rowconfigure(0, weight=1)
        frame_grafico2.grid_columnconfigure(0, weight=1)
        
        self.grafico2_frame = tk.Frame(frame_grafico2, bg="white", relief="sunken", bd=2)
        self.grafico2_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        # Configurar pesos das colunas
        graficos_container.grid_columnconfigure(0, weight=1)
        graficos_container.grid_columnconfigure(1, weight=1)
        graficos_container.grid_rowconfigure(0, weight=1)
        
        # Botões de controle
        controles_frame = tk.Frame(frame)
        controles_frame.pack(pady=10, fill="x")
        
        btn_gerar = tk.Button(controles_frame, text="📈 Gerar Gráficos", command=self.gerar_graficos, 
                            bg="lightgreen", font=("Arial", 12, "bold"))
        btn_gerar.pack(side="left", padx=10)
        
        btn_salvar = tk.Button(controles_frame, text="💾 Salvar Gráficos", command=self.salvar_graficos, 
                             bg="lightblue", font=("Arial", 12))
        btn_salvar.pack(side="left", padx=10)
        
        btn_limpar = tk.Button(controles_frame, text="🗑️ Limpar Gráficos", command=self.limpar_graficos, 
                             bg="lightcoral", font=("Arial", 12))
        btn_limpar.pack(side="left", padx=10)
    
    def setup_aba_criadores(self):
        frame = tk.Frame(self.aba_criadores)
        frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        tk.Label(frame, text="👨‍💻 Criadores do Projeto", font=("Arial", 20, "bold"), fg="#2C3E50").pack(pady=20)
        
        # Informações do criador
        info_frame = tk.Frame(frame, bg="#ECF0F1", relief="raised", bd=2)
        info_frame.pack(pady=20, padx=50, fill="x")
        
        tk.Label(info_frame, text="🎓 Desenvolvedor Principal", font=("Arial", 16, "bold"), 
                bg="#ECF0F1", fg="#2C3E50").pack(pady=10)
        
        tk.Label(info_frame, text="André Felippe da Silva França", 
                font=("Arial", 14), bg="#ECF0F1").pack(pady=5)
        
        tk.Label(info_frame, text="📚 Curso: Análise e Desenvolvimento de Sistemas - 1º Semestre", 
                font=("Arial", 12), bg="#ECF0F1").pack(pady=2)
        
        data_criacao = datetime.now().strftime("%d/%m/%Y")
        tk.Label(info_frame, text=f"📅 Data de Criação: {data_criacao}", 
                font=("Arial", 12), bg="#ECF0F1").pack(pady=2)
        
        tk.Label(info_frame, text="🏆 Projeto Acadêmico - Calculadora Financeira Completa", 
                font=("Arial", 12, "italic"), bg="#ECF0F1").pack(pady=10)
        
        # Frame de tecnologias
        tech_frame = tk.Frame(frame, bg="#34495E", relief="sunken", bd=2)
        tech_frame.pack(pady=20, padx=50, fill="x")
        
        tk.Label(tech_frame, text="🛠 Tecnologias Utilizadas", font=("Arial", 14, "bold"), 
                bg="#34495E", fg="white").pack(pady=10)
        
        tecnologias = [
            "🐍 Python 3.x", "📊 Tkinter GUI", "📈 Matplotlib", "📋 Pandas",
            "📉 Gráficos Interativos", "💾 Excel Integration", "🎨 Interface Moderna"
        ]
        
        for tech in tecnologias:
            tk.Label(tech_frame, text=tech, font=("Arial", 11), 
                    bg="#34495E", fg="white").pack(pady=2)
    
    def on_cargo_selected(self, event):
        cargo = self.cargo_var.get()
        if cargo in ["Gerente", "Operador de Produção"]:
            self.frame_comissao.grid()
        else:
            self.frame_comissao.grid_remove()
    
    def adicionar_funcionario(self):
        nome = self.entry_nome_func.get()
        cargo = self.cargo_var.get()
        salario = self.entry_salario.get()
        
        if not nome or not cargo or not salario:
            messagebox.showerror("Erro", "Preencha todos os campos!")
            return
        
        try:
            salario_float = float(salario)
            recebe_comissao = self.comissao_var.get() == "sim" if cargo in ["Gerente", "Operador de Produção"] else False
            
            # Valores padrão para metas
            meta_vendas = 10000 if cargo == "Vendedor" else 0
            meta_producao = 1000 if cargo == "Operador de Produção" else 0
            
            comissao_text = "Sim" if (cargo == "Vendedor" or recebe_comissao) else "Não"
            
            self.funcionarios_tree.insert("", "end", values=(
                nome, cargo, f"R$ {salario_float:,.2f}", comissao_text, 
                f"R$ {meta_vendas:,.2f}", f"{meta_producao} unid."
            ))
            
            # Adicionar aos detalhes
            funcionario_detalhes = {
                'nome': nome,
                'cargo': cargo,
                'salario': salario_float,
                'recebe_comissao': recebe_comissao,
                'meta_individual': meta_vendas,
                'meta_producao': meta_producao,
                'vendas_mes': 0,
                'producao_mes': 0,
                'comissao': 0
            }
            self.calculadora.adicionar_funcionario_detalhes(funcionario_detalhes)
            
            # Limpar campos
            self.entry_nome_func.delete(0, "end")
            self.cargo_var.set("")
            self.entry_salario.delete(0, "end")
            self.frame_comissao.grid_remove()
            
        except ValueError:
            messagebox.showerror("Erro", "Salário deve ser um número válido!")
    
    def remover_funcionario(self):
        selected = self.funcionarios_tree.selection()
        if selected:
            item = selected[0]
            nome = self.funcionarios_tree.item(item, "values")[0]
            self.funcionarios_tree.delete(item)
            
            # Remover dos detalhes
            self.calculadora.funcionarios_detalhes = [
                f for f in self.calculadora.funcionarios_detalhes if f['nome'] != nome
            ]
    
    def carregar_funcionarios_dados(self):
        # Limpar treeview
        for item in self.dados_tree.get_children():
            self.dados_tree.delete(item)
        
        # Carregar funcionários
        for funcionario in self.calculadora.funcionarios_detalhes:
            self.dados_tree.insert("", "end", values=(
                funcionario['nome'],
                funcionario['cargo'],
                f"R$ {funcionario['vendas_mes']:,.2f}",
                f"{funcionario['producao_mes']} unid.",
                f"R$ {funcionario['meta_individual']:,.2f}",
                f"{funcionario['meta_producao']} unid."
            ))
    
    def editar_dados_funcionario(self):
        selected = self.dados_tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um funcionário para editar!")
            return
        
        item = selected[0]
        valores = self.dados_tree.item(item, "values")
        nome = valores[0]
        cargo = valores[1]
        
        # Encontrar funcionário nos detalhes
        funcionario = next((f for f in self.calculadora.funcionarios_detalhes if f['nome'] == nome), None)
        if not funcionario:
            return
        
        dialog = tk.Toplevel(self)
        dialog.title(f"Dados de {nome}")
        dialog.geometry("400x300")
        dialog.transient(self)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Editar dados de {nome} ({cargo})", font=("Arial", 14, "bold")).pack(pady=10)
        
        if cargo == "Vendedor":
            tk.Label(dialog, text="Vendas no Mês (R$):").pack()
            entry_vendas = tk.Entry(dialog, width=20)
            entry_vendas.insert(0, str(funcionario['vendas_mes']))
            entry_vendas.pack(pady=5)
            
            tk.Label(dialog, text="Meta Individual (R$):").pack()
            entry_meta = tk.Entry(dialog, width=20)
            entry_meta.insert(0, str(funcionario['meta_individual']))
            entry_meta.pack(pady=5)
            
        elif cargo == "Operador de Produção":
            tk.Label(dialog, text="Produção no Mês (unid.):").pack()
            entry_producao = tk.Entry(dialog, width=20)
            entry_producao.insert(0, str(funcionario['producao_mes']))
            entry_producao.pack(pady=5)
            
            tk.Label(dialog, text="Meta de Produção (unid.):").pack()
            entry_meta = tk.Entry(dialog, width=20)
            entry_meta.insert(0, str(funcionario['meta_producao']))
            entry_meta.pack(pady=5)
        
        elif cargo == "Gerente":
            tk.Label(dialog, text="Vendas no Mês (R$):").pack()
            entry_vendas = tk.Entry(dialog, width=20)
            entry_vendas.insert(0, str(funcionario['vendas_mes']))
            entry_vendas.pack(pady=5)
        
        def confirmar():
            try:
                if cargo == "Vendedor":
                    funcionario['vendas_mes'] = float(entry_vendas.get())
                    funcionario['meta_individual'] = float(entry_meta.get())
                elif cargo == "Operador de Produção":
                    funcionario['producao_mes'] = float(entry_producao.get())
                    funcionario['meta_producao'] = float(entry_meta.get())
                elif cargo == "Gerente":
                    funcionario['vendas_mes'] = float(entry_vendas.get())
                
                self.carregar_funcionarios_dados()
                dialog.destroy()
                messagebox.showinfo("Sucesso", "Dados atualizados com sucesso!")
                
            except ValueError:
                messagebox.showerror("Erro", "Digite valores numéricos válidos!")
        
        tk.Button(dialog, text="Confirmar", command=confirmar, bg="lightgreen").pack(pady=10)
    
    def calcular_resultados(self):
        try:
            # Dados dos produtos
            preco = float(self.entry_preco.get() or 0)
            custo = float(self.entry_custo.get() or 0)
            qtd_dia = int(self.entry_qtd_dia.get() or 0)
            dias_uteis = int(self.entry_dias_uteis.get() or 22)
            comissao_percent = float(self.entry_comissao.get() or 0)
            comissao_producao_percent = float(self.entry_comissao_producao.get() or 0)
            meta_empresa = float(self.entry_meta_empresa.get() or 0)
            
            # Calcular folha de pagamento
            folha_pagamento = sum(func['salario'] for func in self.calculadora.funcionarios_detalhes)
            
            # Custos fixos
            custos = [
                float(self.entry_aluguel.get() or 0),
                float(self.entry_agua.get() or 0),
                float(self.entry_luz.get() or 0),
                float(self.entry_internet.get() or 0),
                float(self.entry_manutencao.get() or 0),
                float(self.entry_outros.get() or 0)
            ]
            custos_fixos = sum(custos)
            
            # Calcular resultados
            self.calculadora.calcular_tudo(
                preco_produto=preco,
                custo_produto=custo,
                qtd_vendida_dia=qtd_dia,
                dias_uteis=dias_uteis,
                comissao_percent=comissao_percent,
                comissao_producao_percent=comissao_producao_percent,
                folha_pagamento=folha_pagamento,
                custos_fixos=custos_fixos,
                meta_empresa=meta_empresa
            )
            
            self.mostrar_resultados()
            self.mostrar_estatisticas()
            
        except ValueError as e:
            messagebox.showerror("Erro", f"Verifique os dados inseridos!\n{str(e)}")
    
    def mostrar_resultados(self):
        resultados = self.calculadora.obter_resultados()
        lucro_liquido = resultados["Lucro Líquido"]
        
        # Definir cores baseadas no lucro
        cor_texto = self.cor_lucro if lucro_liquido >= 0 else self.cor_prejuizo
        
        for metrica, valor in resultados.items():
            if metrica in self.labels_resultados:
                if "%" in metrica:
                    texto = f"{valor:.2f}%"
                    self.labels_resultados[metrica].configure(text=texto, fg=cor_texto)
                elif "Funcionários" in metrica:
                    texto = f"{int(valor)} funcionários"
                    self.labels_resultados[metrica].configure(text=texto, fg=self.cor_neutra)
                elif "Produção" in metrica:
                    texto = f"{int(valor)} unid."
                    self.labels_resultados[metrica].configure(text=texto, fg=self.cor_neutra)
                else:
                    texto = f"R$ {valor:,.2f}"
                    self.labels_resultados[metrica].configure(text=texto, fg=cor_texto)
        
        # Mensagem de lucro/prejuízo
        if lucro_liquido > 0:
            self.label_mensagem.configure(
                text="🎉 A EMPRESA ESTÁ LUCRANDO! 🎉",
                fg=self.cor_lucro,
                bg="#f0fff0"
            )
            self.criar_confetes()
        elif lucro_liquido < 0:
            self.label_mensagem.configure(
                text="⚠️ A EMPRESA ESTÁ COM PREJUÍZO! ⚠️",
                fg=self.cor_prejuizo,
                bg="#fff0f0"
            )
        else:
            self.label_mensagem.configure(
                text="⚖️ A EMPRESA ESTÁ NO ZERO A ZERO! ⚖️",
                fg="orange",
                bg="#fff8f0"
            )
    
    def mostrar_estatisticas(self):
        # Limpar treeview
        for item in self.estatisticas_tree.get_children():
            self.estatisticas_tree.delete(item)
        
        funcionarios = self.calculadora.obter_funcionarios_detalhes()
        total_comissoes = 0
        
        melhor_vendedor = None
        melhor_operador = None
        
        for func in funcionarios:
            total_recebido = func['salario'] + func['comissao']
            total_comissoes += func['comissao']
            
            # Verificar meta atingida
            if func['cargo'] == "Vendedor":
                meta_atingida = "Sim" if func['vendas_mes'] >= func['meta_individual'] else "Não"
                desempenho = f"{func['vendas_mes']/func['meta_individual']*100:.1f}%" if func['meta_individual'] > 0 else "N/A"
                
                # Verificar melhor vendedor
                if not melhor_vendedor or func['vendas_mes'] > melhor_vendedor['vendas_mes']:
                    melhor_vendedor = func
                    
            elif func['cargo'] == "Operador de Produção":
                meta_atingida = "Sim" if func['producao_mes'] >= func['meta_producao'] else "Não"
                desempenho = f"{func['producao_mes']/func['meta_producao']*100:.1f}%" if func['meta_producao'] > 0 else "N/A"
                
                # Verificar melhor operador
                if not melhor_operador or func['producao_mes'] > melhor_operador['producao_mes']:
                    melhor_operador = func
                    
            else:
                meta_atingida = "N/A"
                desempenho = "N/A"
            
            self.estatisticas_tree.insert("", "end", values=(
                func['nome'],
                func['cargo'],
                f"R$ {func['salario']:,.2f}",
                f"R$ {func['comissao']:,.2f}",
                f"R$ {total_recebido:,.2f}",
                meta_atingida,
                desempenho
            ))
        
        # Atualizar labels de melhores performers
        if melhor_vendedor:
            self.label_melhor_vendedor.configure(
                text=f"Melhor Vendedor: {melhor_vendedor['nome']} (R$ {melhor_vendedor['vendas_mes']:,.2f})"
            )
        
        if melhor_operador:
            self.label_melhor_operador.configure(
                text=f"Melhor Operador: {melhor_operador['nome']} ({melhor_operador['producao_mes']} unid.)"
            )
        
        self.label_total_comissoes.configure(
            text=f"Total Comissões: R$ {total_comissoes:,.2f}"
        )
    
    def exportar_excel(self):
        try:
            # Criar DataFrame com os dados
            dados = []
            for func in self.calculadora.obter_funcionarios_detalhes():
                dados.append({
                    'Nome': func['nome'],
                    'Cargo': func['cargo'],
                    'Salário': func['salario'],
                    'Comissão': func['comissao'],
                    'Total Recebido': func['salario'] + func['comissao'],
                    'Vendas Mês': func['vendas_mes'],
                    'Produção Mês': func['producao_mes'],
                    'Meta Vendas': func['meta_individual'],
                    'Meta Produção': func['meta_producao']
                })
            
            df = pd.DataFrame(dados)
            
            # Adicionar resultados financeiros
            resultados = self.calculadora.obter_resultados()
            df_resultados = pd.DataFrame([resultados])
            
            # Salvar em Excel
            with pd.ExcelWriter('relatorio_financeiro.xlsx') as writer:
                df.to_excel(writer, sheet_name='Funcionários', index=False)
                df_resultados.to_excel(writer, sheet_name='Resultados', index=False)
            
            messagebox.showinfo("Sucesso", "Relatório exportado para 'relatorio_financeiro.xlsx'")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
    
    def gerar_graficos(self):
        try:
            # Limpar frames anteriores
            for widget in self.grafico1_frame.winfo_children():
                widget.destroy()
            for widget in self.grafico2_frame.winfo_children():
                widget.destroy()
            
            resultados = self.calculadora.obter_resultados()
            funcionarios = self.calculadora.obter_funcionarios_detalhes()
            
            if not resultados:
                messagebox.showinfo("Info", "Calcule os resultados primeiro!")
                return
            
            # GRÁFICO 1: Análise R, C, L (Receita, Custo, Lucro)
            fig1 = Figure(figsize=(8, 6), dpi=100)
            ax1 = fig1.add_subplot(111)
            
            categorias = ['Receita', 'Custo Total', 'Lucro']
            valores = [
                resultados['Receita Bruta'],
                resultados['Custo Produtos'] + resultados['Custos Fixos'] + resultados['Folha Pagamento'] + resultados['Comissões'],
                resultados['Lucro Líquido']
            ]
            
            cores = ['#2E8B57', '#DC143C', '#FFA500']  # Verde, Vermelho, Laranja
            bars = ax1.bar(categorias, valores, color=cores, alpha=0.7)
            
            # Adicionar valores nas barras
            for bar, valor in zip(bars, valores):
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + max(valores)*0.01,
                        f'R$ {valor:,.2f}', ha='center', va='bottom', fontweight='bold')
            
            ax1.set_title('Análise Financeira: Receita, Custo e Lucro', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Valores (R$)', fontweight='bold')
            ax1.grid(True, alpha=0.3)
            
            # GRÁFICO 2: Desempenho dos Funcionários
            fig2 = Figure(figsize=(8, 6), dpi=100)
            ax2 = fig2.add_subplot(111)
            
            # Agrupar funcionários por cargo
            cargos = {}
            for func in funcionarios:
                cargo = func['cargo']
                if cargo not in cargos:
                    cargos[cargo] = []
                cargos[cargo].append(func)
            
            # Calcular métricas por cargo
            categorias_cargos = []
            metricas = {'Salários': [], 'Comissões': [], 'Total': []}
            
            for cargo, funcs in cargos.items():
                categorias_cargos.append(cargo)
                metricas['Salários'].append(sum(f['salario'] for f in funcs))
                metricas['Comissões'].append(sum(f['comissao'] for f in funcs))
                metricas['Total'].append(sum(f['salario'] + f['comissao'] for f in funcs))
            
            x = np.arange(len(categorias_cargos))
            width = 0.25
            
            bars1 = ax2.bar(x - width, metricas['Salários'], width, label='Salários', alpha=0.7)
            bars2 = ax2.bar(x, metricas['Comissões'], width, label='Comissões', alpha=0.7)
            bars3 = ax2.bar(x + width, metricas['Total'], width, label='Total', alpha=0.7)
            
            ax2.set_xlabel('Cargos')
            ax2.set_ylabel('Valores (R$)')
            ax2.set_title('Desempenho dos Funcionários por Cargo', fontsize=14, fontweight='bold')
            ax2.set_xticks(x)
            ax2.set_xticklabels(categorias_cargos, rotation=45, ha='right')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            
            # Ajustar layout
            fig1.tight_layout()
            fig2.tight_layout()
            
            # Embedding nos frames
            canvas1 = FigureCanvasTkAgg(fig1, self.grafico1_frame)
            canvas1.draw()
            canvas1.get_tk_widget().pack(fill="both", expand=True)
            
            canvas2 = FigureCanvasTkAgg(fig2, self.grafico2_frame)
            canvas2.draw()
            canvas2.get_tk_widget().pack(fill="both", expand=True)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar gráficos: {str(e)}")
    
    def salvar_graficos(self):
        try:
            # Salvar ambos os gráficos
            for i, widget in enumerate([self.grafico1_frame, self.grafico2_frame]):
                for child in widget.winfo_children():
                    if isinstance(child, FigureCanvasTkAgg):
                        child.figure.savefig(f'grafico_{i+1}.png')
            
            messagebox.showinfo("Sucesso", "Gráficos salvos como 'grafico_1.png' e 'grafico_2.png'")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar gráficos: {str(e)}")
    
    def limpar_graficos(self):
        for widget in self.grafico1_frame.winfo_children():
            widget.destroy()
        for widget in self.grafico2_frame.winfo_children():
            widget.destroy()
    
    def criar_confetes(self):
        try:
            for _ in range(20):
                x = random.randint(50, 1150)
                y = random.randint(50, 200)
                confete = tk.Label(self.aba_resultados, text="🎉", font=("Arial", 16))
                confete.place(x=x, y=y)
                self.after(2000, confete.destroy)
        except:
            pass

if __name__ == "__main__":
    app = CalculadoraFinanceiraApp()
    app.mainloop()
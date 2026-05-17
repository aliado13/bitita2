"""
Sistema Escolar v3.1
Requer: pip install customtkinter openpyxl reportlab pillow
"""

import tkinter as tk
from tkinter import messagebox
import tkinter.ttk as ttk
import customtkinter as ctk
import database

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
database.criar_tabela()

id_selecionado = None
pagina_atual = None
TEMA_ATUAL = "dark"

# Paletas de cores por tema
TEMAS = {
    "dark": {
        "bg":     "#0f172a",
        "card":   "#1e293b",
        "borda":  "#334155",
        "prim":   "#3b82f6",
        "ok":     "#22c55e",
        "danger": "#ef4444",
        "warn":   "#f59e0b",
        "purple": "#8b5cf6",
        "texto":  "#f1f5f9",
        "sub":    "#94a3b8",
        "tree1":  "#0f172a",
        "tree2":  "#111827",
        "sidebar":"#080f1e",
        "header": "#0a1628",
        "sombra": "#0a0f1e",
    },
    "light": {
        "bg":     "#f1f5f9",
        "card":   "#ffffff",
        "borda":  "#cbd5e1",
        "prim":   "#2563eb",
        "ok":     "#16a34a",
        "danger": "#dc2626",
        "warn":   "#d97706",
        "purple": "#7c3aed",
        "texto":  "#0f172a",
        "sub":    "#475569",
        "tree1":  "#f8fafc",
        "tree2":  "#e2e8f0",
        "sidebar":"#1e293b",
        "header": "#ffffff",
        "sombra": "#cbd5e1",
    }
}

C = dict(TEMAS["dark"])
CORES_BARRAS = ["#3b82f6","#22c55e","#f59e0b","#ef4444","#8b5cf6","#ec4899","#14b8a6","#f97316"]

# Lista completa de nacionalidades pré-definidas
NACIONALIDADES_PADRAO = [
    "Angolana", "Argentina", "Boliviana", "Brasileira", "Cabo-verdiana",
    "Chilena", "Chinesa", "Colombiana", "Congolesa", "Cubana",
    "Equatoriana", "Espanhola", "Francesa", "Guineense", "Haitiana",
    "Indiana", "Iraniana", "Italiana", "Mexicana", "Moçambicana",
    "Nigeriana", "Paraguaia", "Peruana", "Portuguesa", "Russa",
    "Senegalesa", "Síria", "Sul-africana", "Ucraniana", "Uruguaia",
    "Venezuelana", "Zimbabuana",
]

# ══════════════════════════════════════════════════════════
#  TEMA — atualiza TUDO ao trocar
# ══════════════════════════════════════════════════════════

def aplicar_tema():
    global C
    C = dict(TEMAS[TEMA_ATUAL])

    # Canvas gráfico
    canvas_dash.configure(bg=C["card"])

    # Treeviews
    style_dash.configure("Dash.Treeview",
        background=C["tree1"], foreground=C["texto"],
        fieldbackground=C["tree1"])
    style_cad.configure("Cad.Treeview",
        background=C["tree1"], foreground=C["texto"],
        fieldbackground=C["tree1"])
    dash_tree.tag_configure("par",   background=C["tree1"])
    dash_tree.tag_configure("impar", background=C["tree2"])
    tree.tag_configure("par",        background=C["tree1"])
    tree.tag_configure("impar",      background=C["tree2"])

    # Frames das treeviews
    dash_tree_frame.configure(fg_color=C["tree1"])
    tree_wrap.configure(fg_color=C["tree1"])

    # Cards e frames principais
    for w in [card_graf, card_top, card_form, card_lista,
              frame_dashboard, frame_cadastro, main]:
        try: w.configure(fg_color=C["bg"])
        except: pass
    for w in [card_graf, card_top, card_form, card_lista]:
        try: w.configure(fg_color=C["card"])
        except: pass

    header.configure(fg_color=C["header"])
    sidebar.configure(fg_color=C["sidebar"])

    # Redesenha gráfico com novas cores
    atualizar_dashboard()

def toggle_tema():
    global TEMA_ATUAL
    TEMA_ATUAL = "light" if TEMA_ATUAL == "dark" else "dark"
    ctk.set_appearance_mode("light" if TEMA_ATUAL == "light" else "dark")
    aplicar_tema()

# ══════════════════════════════════════════════════════════
#  FUNÇÕES DE DADOS
# ══════════════════════════════════════════════════════════

def _montar_lista_nacionalidades():
    """Une a lista padrao com as do banco, sem duplicatas (ignora maiusculas)."""
    do_banco = database.listar_nacionalidades()
    mapa = {n.lower(): n for n in do_banco}
    for n in NACIONALIDADES_PADRAO:
        if n.lower() not in mapa:
            mapa[n.lower()] = n
    return sorted(mapa.values(), key=lambda x: x.lower())

def atualizar_combo_nacionalidade():
    combo_nacionalidade.configure(values=_montar_lista_nacionalidades())

def limpar_campos():
    entry_nome.delete(0, tk.END)
    combo_nacionalidade.set("")
    combo_geracao.set("Selecione...")
    combo_acolhimento.set("Selecione...")
    set_status("Campos limpos ✓", C["sub"])

def salvar():
    global id_selecionado
    nome        = entry_nome.get().strip()
    nac         = combo_nacionalidade.get().strip()
    geracao     = combo_geracao.get()
    acolhimento = combo_acolhimento.get()

    if not nome:
        set_status("⚠ Preencha o nome do aluno!", C["warn"]); return
    if geracao == "Selecione...":
        set_status("⚠ Selecione a geração!", C["warn"]); return
    if acolhimento == "Selecione...":
        set_status("⚠ Selecione o acolhimento!", C["warn"]); return

    if id_selecionado is None:
        database.inserir(nome, nac, geracao, acolhimento)
        set_status(f"✅ '{nome}' cadastrado!", C["ok"])
    else:
        database.atualizar(id_selecionado, nome, nac, geracao, acolhimento)
        set_status(f"✅ '{nome}' atualizado!", C["ok"])
        id_selecionado = None
        btn_salvar.configure(text="➕  Cadastrar Aluno")

    atualizar_lista()
    atualizar_combo_nacionalidade()
    atualizar_dashboard()
    limpar_campos()

def excluir():
    global id_selecionado
    if id_selecionado is None:
        set_status("⚠ Selecione um aluno na tabela primeiro!", C["warn"]); return
    nome = entry_nome.get()
    if messagebox.askyesno("Confirmar Exclusão", f"Deseja realmente excluir '{nome}'?"):
        database.deletar(id_selecionado)
        id_selecionado = None
        btn_salvar.configure(text="➕  Cadastrar Aluno")
        atualizar_lista()
        atualizar_dashboard()
        limpar_campos()
        set_status(f"🗑 '{nome}' excluído.", C["danger"])

def buscar():
    nome = entry_busca.get()
    dados = database.buscar(nome)
    _popular_tabela(dados)
    lbl_contador.configure(text=f"{len(dados)} resultado(s)")

def atualizar_lista():
    dados = database.listar()
    _popular_tabela(dados)
    lbl_contador.configure(text=f"{len(dados)} aluno(s)")

def _popular_tabela(dados):
    for item in tree.get_children():
        tree.delete(item)
    for i, linha in enumerate(dados):
        tree.insert("", tk.END, values=linha, tags=("par" if i%2==0 else "impar",))

def selecionar_item(event):
    global id_selecionado
    item  = tree.focus()
    dados = tree.item(item, "values")
    if dados:
        id_selecionado = dados[0]
        entry_nome.delete(0, tk.END)
        entry_nome.insert(0, dados[1])
        combo_nacionalidade.set(dados[2])
        combo_geracao.set(dados[3])
        combo_acolhimento.set(dados[4])
        btn_salvar.configure(text="💾  Salvar Alterações")
        set_status(f"✏ Editando: {dados[1]}", C["prim"])

def set_status(msg, cor):
    lbl_status.configure(text=msg, text_color=cor)

# ══════════════════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════════════════

def atualizar_dashboard():
    dados  = database.listar()
    total  = len(dados)
    ger1   = sum(1 for d in dados if d[3] == "1ª geração")
    ger2   = sum(1 for d in dados if d[3] == "2ª geração")
    acolh  = sum(1 for d in dados if d[4] == "Sim")
    nacs   = len(set(d[2] for d in dados if d[2]))

    pct_ger1  = f"{round(ger1/total*100)}%" if total else "0%"
    pct_ger2  = f"{round(ger2/total*100)}%" if total else "0%"
    pct_acolh = f"{round(acolh/total*100)}%" if total else "0%"

    for lbl, val in zip(dash_stat_lbls, [str(total), str(nacs), pct_ger1, pct_ger2, pct_acolh]):
        lbl.configure(text=val)

    _desenhar_grafico_dash(dados)

    # Tabela últimos 5
    recentes = dados[:5]
    for item in dash_tree.get_children():
        dash_tree.delete(item)
    for i, d in enumerate(recentes):
        dash_tree.insert("", tk.END, values=(d[1],d[2],d[3],d[4]),
                         tags=("par" if i%2==0 else "impar",))
    lbl_contador.configure(text=f"{total} aluno(s)")

def _desenhar_grafico_dash(dados):
    canvas_dash.delete("all")
    nac_count = {}
    for d in dados:
        n = d[2] if d[2] else "Não inf."
        nac_count[n] = nac_count.get(n, 0) + 1

    bg_canvas = C["card"]
    canvas_dash.configure(bg=bg_canvas)

    if not nac_count:
        canvas_dash.create_text(340, 120, text="Nenhum dado ainda",
                                fill=C["sub"], font=("Segoe UI", 13))
        return

    nomes  = list(nac_count.keys())
    valores= list(nac_count.values())
    max_v  = max(valores)
    W, H   = 680, 220
    pl, pr, pt, pb = 55, 20, 20, 50
    aw, ah = W-pl-pr, H-pt-pb
    gap    = aw / len(nomes)
    bw     = max(24, int(gap * 0.55))

    for i in range(6):
        y = pt + ah - int(ah * i / 5)
        v = round(max_v * i / 5)
        canvas_dash.create_line(pl, y, W-pr, y, fill=C["borda"], dash=(3,3))
        canvas_dash.create_text(pl-6, y, text=str(v), anchor="e",
                                fill=C["sub"], font=("Segoe UI", 8))

    for i, (nome, val) in enumerate(zip(nomes, valores)):
        xc  = pl + gap*i + gap/2
        bh  = int(ah * val / max_v)
        x0, x1 = xc-bw/2, xc+bw/2
        y0, y1 = pt+ah-bh, pt+ah
        cor = CORES_BARRAS[i % len(CORES_BARRAS)]
        canvas_dash.create_rectangle(x0+2,y0+2,x1+2,y1+2, fill=C["sombra"], outline="")
        canvas_dash.create_rectangle(x0,y0,x1,y1, fill=cor, outline="")
        canvas_dash.create_text(xc, y0-9, text=str(val),
                                fill=C["texto"], font=("Segoe UI",9,"bold"))
        nc = nome[:10]+"…" if len(nome)>10 else nome
        canvas_dash.create_text(xc, y1+14, text=nc,
                                fill=C["sub"], font=("Segoe UI",8))

# ══════════════════════════════════════════════════════════
#  EXPORTAR EXCEL
# ══════════════════════════════════════════════════════════

def exportar_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from tkinter import filedialog

    dados = database.listar()
    if not dados:
        messagebox.showinfo("Aviso", "Nenhum dado para exportar."); return

    caminho = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Arquivo Excel", "*.xlsx")],
        initialfile="relatorio_estudantes.xlsx",
        title="Salvar relatório Excel como..."
    )
    if not caminho: return

    wb = Workbook(); ws = wb.active; ws.title = "Estudantes"
    hdrs = ["ID","Nome","Nacionalidade","Geração","Acolhimento"]
    hfill = PatternFill("solid", fgColor="1E40AF")
    hfont = Font(color="FFFFFF", bold=True, size=12)
    thin  = Side(style="thin", color="CBD5E1")
    brd   = Border(left=thin, right=thin, top=thin, bottom=thin)

    for col, h in enumerate(hdrs, 1):
        c = ws.cell(row=1, column=col, value=h)
        c.fill=hfill; c.font=hfont
        c.alignment=Alignment(horizontal="center"); c.border=brd

    fp = PatternFill("solid", fgColor="EFF6FF")
    fi = PatternFill("solid", fgColor="DBEAFE")
    for ri, linha in enumerate(dados, 2):
        for ci, val in enumerate(linha, 1):
            c = ws.cell(row=ri, column=ci, value=val)
            c.fill = fp if ri%2==0 else fi
            c.alignment=Alignment(horizontal="center"); c.border=brd

    for col, w in zip("ABCDE", [6,28,20,15,15]):
        ws.column_dimensions[col].width = w

    wb.save(caminho)
    set_status(f"📊 Excel salvo: {caminho}", C["ok"])
    messagebox.showinfo("Exportado!", f"Arquivo salvo!\n{caminho}")

# ══════════════════════════════════════════════════════════
#  EXPORTAR PDF
# ══════════════════════════════════════════════════════════

def exportar_pdf():
    from tkinter import filedialog
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        import datetime
    except ImportError:
        messagebox.showerror("Erro", "Instale o reportlab:\npy -m pip install reportlab"); return

    dados = database.listar()
    if not dados:
        messagebox.showinfo("Aviso", "Nenhum dado para exportar."); return

    caminho = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("Arquivo PDF", "*.pdf")],
        initialfile="relatorio_estudantes.pdf",
        title="Salvar relatório PDF como..."
    )
    if not caminho: return

    doc = SimpleDocTemplate(caminho, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    azul   = colors.HexColor("#1e40af")
    azul_l = colors.HexColor("#eff6ff")
    azul_l2= colors.HexColor("#dbeafe")
    cinza  = colors.HexColor("#64748b")

    titulo_s = ParagraphStyle("t", parent=styles["Title"], fontSize=20,
                               textColor=azul, spaceAfter=4, alignment=TA_CENTER)
    sub_s    = ParagraphStyle("s", parent=styles["Normal"], fontSize=10,
                               textColor=cinza, spaceAfter=2, alignment=TA_CENTER)
    story = []
    story.append(Paragraph("Sistema Escolar", titulo_s))
    story.append(Paragraph("Relatório de Estudantes Cadastrados", sub_s))
    hoje = datetime.datetime.now().strftime("%d/%m/%Y às %H:%M")
    story.append(Paragraph(f"Gerado em: {hoje}", sub_s))
    story.append(Spacer(1, 0.5*cm))

    total = len(dados)
    ger1  = sum(1 for d in dados if d[3]=="1ª geração")
    ger2  = sum(1 for d in dados if d[3]=="2ª geração")
    acolh = sum(1 for d in dados if d[4]=="Sim")
    nacs  = len(set(d[2] for d in dados if d[2]))

    res_data = [["Total","Nacionalidades","1ª Geração","2ª Geração","Acolhimento"],
                [str(total), str(nacs), str(ger1), str(ger2), str(acolh)]]
    res_t = Table(res_data, colWidths=[3.3*cm]*5)
    res_t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),azul),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,0),9),
        ("BACKGROUND",(0,1),(-1,1),azul_l),("FONTNAME",(0,1),(-1,1),"Helvetica-Bold"),
        ("FONTSIZE",(0,1),(-1,1),16),("TEXTCOLOR",(0,1),(-1,1),azul),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#cbd5e1")),
        ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
    ]))
    story.append(res_t)
    story.append(Spacer(1, 0.6*cm))

    hdr = ["ID","Nome Completo","Nacionalidade","Geração","Acolhimento"]
    tab_data = [hdr] + [list(d) for d in dados]
    row_bg = [("BACKGROUND",(0,i),(-1,i), azul_l if i%2==0 else azul_l2)
              for i in range(1, len(tab_data))]
    tab = Table(tab_data, colWidths=[1.2*cm,6.5*cm,4*cm,3*cm,3*cm], repeatRows=1)
    tab.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),azul),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,0),10),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("FONTNAME",(0,1),(-1,-1),"Helvetica"),("FONTSIZE",(0,1),(-1,-1),9),
        ("TEXTCOLOR",(0,1),(-1,-1),colors.HexColor("#1e293b")),
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#cbd5e1")),
        ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
        ("ALIGN",(1,1),(2,-1),"LEFT"),
    ] + row_bg))
    story.append(tab)
    story.append(Spacer(1,0.5*cm))
    story.append(Paragraph(
        f"<font color='#94a3b8' size='8'>Sistema Escolar v3.1 · {total} estudante(s) · {hoje}</font>",
        ParagraphStyle("rod", alignment=TA_CENTER)))
    doc.build(story)
    set_status(f"📄 PDF salvo: {caminho}", C["ok"])
    messagebox.showinfo("PDF Exportado!", f"Relatório PDF salvo!\n{caminho}")

# ══════════════════════════════════════════════════════════
#  NAVEGAÇÃO
# ══════════════════════════════════════════════════════════

def mostrar_pagina(pagina):
    global pagina_atual
    pagina_atual = pagina
    frame_dashboard.pack_forget()
    frame_cadastro.pack_forget()
    if pagina == "dashboard":
        frame_dashboard.pack(fill="both", expand=True)
        lbl_header_titulo.configure(text="📊  Dashboard")
        atualizar_dashboard()
    else:
        frame_cadastro.pack(fill="both", expand=True)
        lbl_header_titulo.configure(text="📋  Cadastro de Estudantes")
        atualizar_lista()

# ══════════════════════════════════════════════════════════
#  JANELA PRINCIPAL
# ══════════════════════════════════════════════════════════

root = ctk.CTk()
root.title("Sistema Escolar 🎓")
root.geometry("1180x740")
root.minsize(900, 600)

# ── SIDEBAR ──────────────────────────────────────────────
sidebar = ctk.CTkFrame(root, width=230, corner_radius=0, fg_color=TEMAS["dark"]["sidebar"])
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

ctk.CTkLabel(sidebar, text="🎓", font=("Segoe UI Emoji", 38)).pack(pady=(28,2))
ctk.CTkLabel(sidebar, text="Sistema Escolar",
             font=ctk.CTkFont(size=16, weight="bold"), text_color="white").pack()
ctk.CTkLabel(sidebar, text="Gestão de Alunos",
             font=ctk.CTkFont(size=10), text_color="#475569").pack(pady=(0,24))

ctk.CTkFrame(sidebar, height=1, fg_color="#1e293b").pack(fill="x", padx=18, pady=4)
ctk.CTkLabel(sidebar, text="MENU", font=ctk.CTkFont(size=9),
             text_color="#334155").pack(anchor="w", padx=22, pady=(10,2))

def snav(txt, pagina):
    ctk.CTkButton(sidebar, text=txt, command=lambda: mostrar_pagina(pagina),
                  anchor="w", height=44, corner_radius=10,
                  fg_color="transparent", hover_color="#1e293b",
                  font=ctk.CTkFont(size=13), text_color="#cbd5e1").pack(fill="x", padx=14, pady=2)

snav("📊   Dashboard", "dashboard")
snav("📋   Cadastro",  "cadastro")

ctk.CTkFrame(sidebar, height=1, fg_color="#1e293b").pack(fill="x", padx=18, pady=12)
ctk.CTkLabel(sidebar, text="EXPORTAR", font=ctk.CTkFont(size=9),
             text_color="#334155").pack(anchor="w", padx=22, pady=(0,2))

ctk.CTkButton(sidebar, text="📥   Excel", command=exportar_excel,
              anchor="w", height=44, corner_radius=10,
              fg_color="transparent", hover_color="#1e293b",
              font=ctk.CTkFont(size=13), text_color="#cbd5e1").pack(fill="x", padx=14, pady=2)

ctk.CTkButton(sidebar, text="📄   PDF", command=exportar_pdf,
              anchor="w", height=44, corner_radius=10,
              fg_color="transparent", hover_color="#1e293b",
              font=ctk.CTkFont(size=13), text_color="#cbd5e1").pack(fill="x", padx=14, pady=2)

ctk.CTkFrame(sidebar, height=1, fg_color="#1e293b").pack(fill="x", padx=18, pady=12)

ctk.CTkButton(sidebar, text="🌙  Alternar Tema", command=toggle_tema,
              height=38, corner_radius=10, fg_color="#1e293b",
              hover_color="#334155", font=ctk.CTkFont(size=12)).pack(fill="x", padx=14, pady=2)

ctk.CTkLabel(sidebar, text="v3.1", font=ctk.CTkFont(size=9),
             text_color="#1e293b").pack(side="bottom", pady=12)

# ── ÁREA PRINCIPAL ───────────────────────────────────────
main = ctk.CTkFrame(root, corner_radius=0, fg_color=C["bg"])
main.pack(side="left", fill="both", expand=True)

header = ctk.CTkFrame(main, fg_color=C["header"], corner_radius=0, height=60)
header.pack(fill="x")
header.pack_propagate(False)

lbl_header_titulo = ctk.CTkLabel(header, text="📊  Dashboard",
    font=ctk.CTkFont(size=19, weight="bold"), text_color="white")
lbl_header_titulo.pack(side="left", padx=26, pady=16)

lbl_contador = ctk.CTkLabel(header, text="", font=ctk.CTkFont(size=12), text_color=C["sub"])
lbl_contador.pack(side="right", padx=26)

# ══════════════════════════════════════════════════════════
#  FRAME DASHBOARD
# ══════════════════════════════════════════════════════════
frame_dashboard = ctk.CTkScrollableFrame(main, fg_color=C["bg"])

stats_row = ctk.CTkFrame(frame_dashboard, fg_color="transparent")
stats_row.pack(fill="x", padx=24, pady=(20,10))

STAT_DEFS = [
    ("Total de Alunos", "0", C["prim"],   "👥"),
    ("Nacionalidades",  "0", C["purple"], "🌍"),
    ("1ª Geração",      "0%",C["ok"],     "🌱"),
    ("2ª Geração",      "0%",C["warn"],   "🌿"),
    ("Com Acolhimento", "0%",C["danger"], "🏠"),
]
dash_stat_lbls = []

for i, (titulo, val, cor, emoji) in enumerate(STAT_DEFS):
    card = ctk.CTkFrame(stats_row, fg_color=C["card"], corner_radius=14)
    card.grid(row=0, column=i, padx=6, pady=4, sticky="nsew")
    stats_row.columnconfigure(i, weight=1)
    ctk.CTkLabel(card, text=emoji, font=("Segoe UI Emoji", 22)).pack(pady=(16,2))
    lv = ctk.CTkLabel(card, text=val, font=ctk.CTkFont(size=26, weight="bold"), text_color=cor)
    lv.pack()
    ctk.CTkLabel(card, text=titulo, font=ctk.CTkFont(size=10), text_color=C["sub"]).pack(pady=(2,14))
    dash_stat_lbls.append(lv)

card_graf = ctk.CTkFrame(frame_dashboard, fg_color=C["card"], corner_radius=14)
card_graf.pack(fill="x", padx=24, pady=(0,16))
ctk.CTkLabel(card_graf, text="Distribuição por Nacionalidade",
             font=ctk.CTkFont(size=14, weight="bold"), text_color=C["sub"]
             ).pack(anchor="w", padx=20, pady=(16,8))
canvas_dash = tk.Canvas(card_graf, bg=C["card"], highlightthickness=0, width=680, height=240)
canvas_dash.pack(padx=20, pady=(0,20))

card_top = ctk.CTkFrame(frame_dashboard, fg_color=C["card"], corner_radius=14)
card_top.pack(fill="x", padx=24, pady=(0,24))
ctk.CTkLabel(card_top, text="Últimos Cadastros",
             font=ctk.CTkFont(size=14, weight="bold"), text_color=C["sub"]
             ).pack(anchor="w", padx=20, pady=(16,8))

style_dash = ttk.Style()
style_dash.theme_use("clam")
style_dash.configure("Dash.Treeview",
    background=C["tree1"], foreground=C["texto"], fieldbackground=C["tree1"],
    rowheight=34, font=("Segoe UI",10), borderwidth=0)
style_dash.configure("Dash.Treeview.Heading",
    background="#1e40af", foreground="white", font=("Segoe UI",10,"bold"), relief="flat")
style_dash.map("Dash.Treeview",
    background=[("selected","#3b82f6")], foreground=[("selected","white")])

dash_tree_frame = ctk.CTkFrame(card_top, fg_color=C["tree1"], corner_radius=8)
dash_tree_frame.pack(fill="x", padx=20, pady=(0,16))

dash_cols = ("Nome","Nacionalidade","Geração","Acolhimento")
dash_tree = ttk.Treeview(dash_tree_frame, columns=dash_cols,
                          show="headings", style="Dash.Treeview", height=5)
for col, w in zip(dash_cols, [220,160,120,110]):
    dash_tree.heading(col, text=col)
    dash_tree.column(col, width=w, anchor="w")
dash_tree.tag_configure("par",   background=C["tree1"])
dash_tree.tag_configure("impar", background=C["tree2"])
dash_tree.pack(fill="x")

# ══════════════════════════════════════════════════════════
#  FRAME CADASTRO
# ══════════════════════════════════════════════════════════
frame_cadastro = ctk.CTkScrollableFrame(main, fg_color=C["bg"])

card_form = ctk.CTkFrame(frame_cadastro, fg_color=C["card"], corner_radius=14)
card_form.pack(fill="x", padx=24, pady=(20,10))

ctk.CTkLabel(card_form, text="Dados do Aluno",
             font=ctk.CTkFont(size=14, weight="bold"), text_color=C["sub"]
             ).grid(row=0, column=0, columnspan=4, padx=20, pady=(16,8), sticky="w")

for col, txt in enumerate(["Nome Completo *","Nacionalidade","Geração *","Acolhimento *"]):
    ctk.CTkLabel(card_form, text=txt, font=ctk.CTkFont(size=11),
                 text_color=C["sub"]).grid(row=1, column=col,
                 padx=(20 if col==0 else 6, 6), pady=4, sticky="w")

entry_nome = ctk.CTkEntry(card_form, placeholder_text="Nome do aluno",
                           width=270, height=40, corner_radius=8)
entry_nome.grid(row=2, column=0, padx=(20,8), pady=(0,14), sticky="w")

combo_nacionalidade = ctk.CTkComboBox(card_form, values=[], width=210, height=40, corner_radius=8)
combo_nacionalidade.set("")
combo_nacionalidade.grid(row=2, column=1, padx=8, pady=(0,14), sticky="w")

combo_geracao = ctk.CTkComboBox(card_form,
    values=["Selecione...","1ª geração","2ª geração"],
    width=170, height=40, corner_radius=8)
combo_geracao.set("Selecione...")
combo_geracao.grid(row=2, column=2, padx=8, pady=(0,14), sticky="w")

combo_acolhimento = ctk.CTkComboBox(card_form,
    values=["Selecione...","Sim","Não"],
    width=145, height=40, corner_radius=8)
combo_acolhimento.set("Selecione...")
combo_acolhimento.grid(row=2, column=3, padx=(8,20), pady=(0,14), sticky="w")

btn_row = ctk.CTkFrame(card_form, fg_color="transparent")
btn_row.grid(row=3, column=0, columnspan=4, padx=20, pady=(0,16), sticky="w")

btn_salvar = ctk.CTkButton(btn_row, text="➕  Cadastrar Aluno", command=salvar,
    height=42, width=200, corner_radius=10,
    fg_color=C["prim"], hover_color="#2563eb",
    font=ctk.CTkFont(size=13, weight="bold"))
btn_salvar.pack(side="left", padx=(0,8))

ctk.CTkButton(btn_row, text="🗑  Excluir", command=excluir,
    height=42, width=125, corner_radius=10,
    fg_color=C["danger"], hover_color="#dc2626",
    font=ctk.CTkFont(size=13)).pack(side="left", padx=(0,8))

ctk.CTkButton(btn_row, text="🔄  Limpar", command=limpar_campos,
    height=42, width=125, corner_radius=10,
    fg_color="#475569", hover_color="#334155",
    font=ctk.CTkFont(size=13)).pack(side="left")

lbl_status = ctk.CTkLabel(card_form, text="", font=ctk.CTkFont(size=12), text_color=C["sub"])
lbl_status.grid(row=4, column=0, columnspan=4, padx=20, pady=(0,10), sticky="w")

card_lista = ctk.CTkFrame(frame_cadastro, fg_color=C["card"], corner_radius=14)
card_lista.pack(fill="both", expand=True, padx=24, pady=(0,24))

busca_row = ctk.CTkFrame(card_lista, fg_color="transparent")
busca_row.pack(fill="x", padx=20, pady=(16,8))

ctk.CTkLabel(busca_row, text="Lista de Alunos",
             font=ctk.CTkFont(size=14, weight="bold"), text_color=C["sub"]).pack(side="left")

entry_busca = ctk.CTkEntry(busca_row, placeholder_text="🔍  Buscar por nome...",
                            width=230, height=36, corner_radius=8)
entry_busca.pack(side="right", padx=(8,0))

ctk.CTkButton(busca_row, text="Buscar", command=buscar,
    height=36, width=85, corner_radius=8,
    fg_color=C["prim"], hover_color="#2563eb").pack(side="right", padx=5)

ctk.CTkButton(busca_row, text="Ver todos", command=atualizar_lista,
    height=36, width=90, corner_radius=8,
    fg_color="#475569", hover_color="#334155").pack(side="right")

style_cad = ttk.Style()
style_cad.configure("Cad.Treeview",
    background=C["tree1"], foreground=C["texto"], fieldbackground=C["tree1"],
    rowheight=38, font=("Segoe UI",11), borderwidth=0)
style_cad.configure("Cad.Treeview.Heading",
    background="#1e40af", foreground="white",
    font=("Segoe UI",11,"bold"), relief="flat")
style_cad.map("Cad.Treeview",
    background=[("selected","#3b82f6")], foreground=[("selected","white")])

tree_wrap = ctk.CTkFrame(card_lista, fg_color=C["tree1"], corner_radius=10)
tree_wrap.pack(fill="both", expand=True, padx=20, pady=(0,20))

cols = ("ID","Nome","Nacionalidade","Geração","Acolhimento")
tree = ttk.Treeview(tree_wrap, columns=cols, show="headings",
                    style="Cad.Treeview", height=12)
for col, w in zip(cols, [50,270,180,130,120]):
    tree.heading(col, text=col)
    tree.column(col, width=w, anchor="center" if col=="ID" else "w")
tree.tag_configure("par",   background=C["tree1"])
tree.tag_configure("impar", background=C["tree2"])

sb = ttk.Scrollbar(tree_wrap, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=sb.set)
tree.pack(side="left", fill="both", expand=True)
sb.pack(side="right", fill="y")
tree.bind("<ButtonRelease-1>", selecionar_item)

# ══════════════════════════════════════════════════════════
#  START
# ══════════════════════════════════════════════════════════
mostrar_pagina("dashboard")
atualizar_combo_nacionalidade()
root.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
sys.path.append(BASE_DIR)
sys.path.append(PARENT_DIR)
sys.path.append(os.path.join(PARENT_DIR, 'metodosDeSolucao'))
from models.Professor import Professor
from models.Turma import Turma
from models.Slot import Slot, DIAS_DA_SEMANA
from models.Disciplina import Disciplina
from models.Alocacao import Alocacao
from models.SlotTurma import SlotTurma
from models.SlotProfessor import SlotProfessor
from ProblemaTimetabling import ProblemaTimetabling
from SolverManager import SolverManager

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Timetabling - Dashboard")
        self.geometry("800x600")
        self.state("zoomed")
        
        self.container = ttk.Frame(self)
        self.container.pack(fill=tk.BOTH, expand=True)
        
        # Dashboard Frame
        self.dashboard_frame = ttk.Frame(self.container)
        
        # Modules Frame container
        self.modules_frame = ttk.Frame(self.container)
        
        self.module_frames = {}
        
        self.module_frames["Professores"] = self.create_crud_tab("Professor", Professor, ["nome", "apelido"])
        self.module_frames["Turmas"] = self.create_crud_tab("Turma", Turma, ["nome"])
        self.module_frames["Slots"] = self.create_slot_crud_tab()
        self.module_frames["Disciplinas"] = self.create_crud_tab("Disciplina", Disciplina, ["nome", "apelido"])
        self.module_frames["Alocações"] = self.create_alocacao_tab()
        self.module_frames["Slots das Turmas"] = self.create_slot_turma_tab()
        self.module_frames["Disponibilidade"] = self.create_slot_prof_tab()
        self.module_frames["Gerar Horário"] = self.create_solver_tab()
        
        self.create_dashboard()
        self.show_dashboard()
        
    def show_dashboard(self):
        for f in self.module_frames.values():
            f.pack_forget()
        self.modules_frame.pack_forget()
        self.dashboard_frame.pack(fill=tk.BOTH, expand=True)
        
    def show_module(self, name):
        self.dashboard_frame.pack_forget()
        self.modules_frame.pack(fill=tk.BOTH, expand=True)
        for f in self.module_frames.values():
            f.pack_forget()
        target_frame = self.module_frames[name]
        if hasattr(target_frame, "refresh"):
            target_frame.refresh()
        target_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def create_dashboard(self):
        lbl_title = ttk.Label(self.dashboard_frame, text="Dashboard do Sistema", font=("Arial", 20, "bold"))
        lbl_title.pack(pady=20)
        
        btn_frame = ttk.Frame(self.dashboard_frame)
        btn_frame.pack(pady=30)
        
        modules = [
            "Professores", "Turmas", "Slots",
            "Disciplinas", "Alocações", "Slots das Turmas",
            "Disponibilidade", "Gerar Horário"
        ]
        
        for idx, name in enumerate(modules):
            btn = ttk.Button(btn_frame, text=name, width=20, command=lambda n=name: self.show_module(n))
            btn.grid(row=idx//3, column=idx%3, padx=10, pady=10, ipady=10)
        
    def _add_back_btn(self, parent):
        btn = ttk.Button(parent, text="Voltar ao Dashboard", command=self.show_dashboard)
        btn.pack(pady=5, anchor="nw")
        
    def create_crud_tab(self, name, model_class, fields):
        frame = ttk.Frame(self.modules_frame)
        self._add_back_btn(frame)
        
        lbl_title = ttk.Label(frame, text=f"Gerenciar {name}s", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)
        
        tree = ttk.Treeview(frame, columns=fields, show='headings')
        for field in fields:
            tree.heading(field, text=field.capitalize())
        tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        entries = {}
        form_frame = ttk.Frame(frame)
        form_frame.pack(fill=tk.X, padx=5, pady=5)
        
        for idx, field in enumerate(fields):
            ttk.Label(form_frame, text=field.capitalize()).grid(row=0, column=idx*2)
            ent = ttk.Entry(form_frame)
            ent.grid(row=0, column=idx*2+1, padx=5)
            entries[field] = ent
            
        item_ids = []
        def load_data():
            for i in tree.get_children():
                tree.delete(i)
            item_ids.clear()
            for item in model_class.get_all():
                vals = [str(getattr(item, f)) for f in fields]
                tree.insert("", tk.END, values=vals)
                item_ids.append(item.id)
                
        def add_item():
            kwargs = {f: entries[f].get() for f in fields}
            try:
                new_item = model_class(**kwargs)
                new_item.save()
                load_data()
            except Exception as e:
                messagebox.showerror("Erro de Validação", str(e))
            
        def del_item():
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                item_id = item_ids[idx]
                item = model_class.get_by_id(item_id)
                if item:
                    try:
                        item.delete()
                        load_data()
                    except Exception as e:
                        messagebox.showerror("Erro de Integridade", str(e))
                    
        def edit_item():
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                item_id = item_ids[idx]
                item = model_class.get_by_id(item_id)
                if item:
                    for f in fields:
                        setattr(item, f, entries[f].get())
                    try:
                        item.save()
                        load_data()
                    except Exception as e:
                        messagebox.showerror("Erro de Validação", str(e))
                    
        def on_select(event):
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                item_id = item_ids[idx]
                item = model_class.get_by_id(item_id)
                if item:
                    for f in fields:
                        entries[f].delete(0, tk.END)
                        entries[f].insert(0, str(getattr(item, f)))
                        
        tree.bind('<<TreeviewSelect>>', on_select)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Adicionar", command=add_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Alterar", command=edit_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Remover", command=del_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Atualizar Lista", command=load_data).pack(side=tk.LEFT, padx=5)
        
        load_data()
        frame.refresh = load_data
        return frame

    def get_slot_grid_data(self):
        slots = sorted(Slot.get_all())
        horarios = sorted(list(set(s.horario for s in slots)))
        dias = DIAS_DA_SEMANA
        slot_map = {(s.dia, s.horario): s for s in slots}
        return slots, horarios, dias, slot_map

    def create_slot_crud_tab(self):
        frame = ttk.Frame(self.modules_frame)
        self._add_back_btn(frame)
        
        lbl_title = ttk.Label(frame, text="Gerenciar Slots (Grade)", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)

        form_frame = ttk.Frame(frame)
        form_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(form_frame, text="Novo Horário (ex: 08:00 - 09:00):").pack(side=tk.LEFT, padx=5)
        ent_horario = ttk.Entry(form_frame)
        ent_horario.pack(side=tk.LEFT, padx=5)
        
        def add_horario():
            h = ent_horario.get().strip()
            if h:
                _, _, _, slot_map = self.get_slot_grid_data()
                for d in DIAS_DA_SEMANA:
                    if (d, h) not in slot_map:
                        Slot(dia=d, horario=h).save()
                ent_horario.delete(0, tk.END)
                load_grid()

        ttk.Button(form_frame, text="Adicionar Linha de Horário", command=add_horario).pack(side=tk.LEFT, padx=5)
        
        grid_frame = ttk.Frame(frame)
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.slot_vars = {}

        def toggle_slot(dia, horario):
            var = self.slot_vars[(dia, horario)]
            _, _, _, slot_map = self.get_slot_grid_data()
            s = slot_map.get((dia, horario))
            if var.get():
                if not s:
                    Slot(dia=dia, horario=horario).save()
            else:
                if s:
                    s.delete()

        def load_grid():
            for widget in grid_frame.winfo_children():
                widget.destroy()

            _, horarios, dias, slot_map = self.get_slot_grid_data()
            self.slot_vars.clear()

            ttk.Label(grid_frame, text="Horário", font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=0, sticky="nsew")
            for col, dia in enumerate(dias):
                ttk.Label(grid_frame, text=dia, font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=col+1, sticky="nsew")

            for row, h in enumerate(horarios):
                ttk.Label(grid_frame, text=h, borderwidth=1, relief="solid").grid(row=row+1, column=0, sticky="nsew")
                for col, dia in enumerate(dias):
                    var = tk.BooleanVar(value=(dia, h) in slot_map)
                    self.slot_vars[(dia, h)] = var
                    cb = ttk.Checkbutton(grid_frame, variable=var, command=lambda d=dia, ho=h: toggle_slot(d, ho))
                    cb.grid(row=row+1, column=col+1, sticky="nsew", padx=10)

        ttk.Button(frame, text="Atualizar Grade", command=load_grid).pack(pady=5)
        load_grid()
        frame.refresh = load_grid
        return frame

    def create_alocacao_tab(self):
        frame = ttk.Frame(self.modules_frame)
        self._add_back_btn(frame)
        
        lbl_title = ttk.Label(frame, text="Gerenciar Alocações", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)
        
        cols = ("Turma", "Disciplina", "Professor", "Aulas", "Min Unidas", "Max Unidas")
        tree = ttk.Treeview(frame, columns=cols, show='headings')
        for col in cols:
            tree.heading(col, text=col)
        tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        form_frame = ttk.Frame(frame)
        form_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Turma").grid(row=0, column=0)
        t_id = ttk.Combobox(form_frame, state="readonly")
        t_id.grid(row=0, column=1)
        
        ttk.Label(form_frame, text="Disciplina").grid(row=0, column=2)
        d_id = ttk.Combobox(form_frame, state="readonly")
        d_id.grid(row=0, column=3)
        
        ttk.Label(form_frame, text="Professor").grid(row=0, column=4)
        p_id = ttk.Combobox(form_frame, state="readonly")
        p_id.grid(row=0, column=5)
        
        ttk.Label(form_frame, text="Qtd Aulas").grid(row=1, column=0)
        q_aulas = ttk.Entry(form_frame)
        q_aulas.grid(row=1, column=1)
        
        ttk.Label(form_frame, text="Min Unidas").grid(row=1, column=2)
        min_aulas = ttk.Entry(form_frame)
        min_aulas.grid(row=1, column=3)
        
        ttk.Label(form_frame, text="Max Unidas").grid(row=1, column=4)
        max_aulas = ttk.Entry(form_frame)
        max_aulas.grid(row=1, column=5)
        
        item_ids = []
        def load_data():
            for i in tree.get_children():
                tree.delete(i)
            item_ids.clear()
            turmas_list = Turma.get_all()
            discs_list = Disciplina.get_all()
            profs_list = Professor.get_all()
            
            t_id['values'] = [t.nome for t in turmas_list]
            d_id['values'] = [d.nome for d in discs_list]
            p_id['values'] = [p.nome for p in profs_list]
            
            turmas = {t.id: t.nome for t in turmas_list}
            discs = {d.id: d.nome for d in discs_list}
            profs = {p.id: p.nome for p in profs_list}
            for item in Alocacao.get_all():
                t_n = turmas.get(item.turma_id, item.turma_id)
                d_n = discs.get(item.disciplina_id, item.disciplina_id)
                p_n = profs.get(item.professor_id, item.professor_id)
                tree.insert("", tk.END, values=(t_n, d_n, p_n, item.qtd_aulas, getattr(item, 'min_aulas_unidas', 1), getattr(item, 'max_aulas_unidas', 4)))
                item_ids.append(item.id)
                
        def add_item():
            if not t_id.get() or not d_id.get() or not p_id.get(): return
            t_obj = next((t for t in Turma.get_all() if t.nome == t_id.get()), None)
            d_obj = next((d for d in Disciplina.get_all() if d.nome == d_id.get()), None)
            p_obj = next((p for p in Professor.get_all() if p.nome == p_id.get()), None)
            if not t_obj or not d_obj or not p_obj: return
            
            try:
                item = Alocacao(
                    turma_id=t_obj.id, 
                    disciplina_id=d_obj.id, 
                    professor_id=p_obj.id, 
                    qtd_aulas=q_aulas.get() or 1,
                    min_aulas_unidas=min_aulas.get() or 1,
                    max_aulas_unidas=max_aulas.get() or 4
                )
                item.save()
                load_data()
            except Exception as e:
                messagebox.showerror("Erro de Validação", str(e))
            
        def del_item():
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                item_id = item_ids[idx]
                item = Alocacao.get_by_id(item_id)
                if item:
                    try:
                        item.delete()
                        load_data()
                    except Exception as e:
                        messagebox.showerror("Erro de Integridade", str(e))
                        
        def edit_item():
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                item_id = item_ids[idx]
                item = Alocacao.get_by_id(item_id)
                if item:
                    t_obj = next((t for t in Turma.get_all() if t.nome == t_id.get()), None)
                    d_obj = next((d for d in Disciplina.get_all() if d.nome == d_id.get()), None)
                    p_obj = next((p for p in Professor.get_all() if p.nome == p_id.get()), None)
                    if not t_obj or not d_obj or not p_obj: return
                    
                    try:
                        item.turma_id = t_obj.id
                        item.disciplina_id = d_obj.id
                        item.professor_id = p_obj.id
                        item.qtd_aulas = q_aulas.get() or 1
                        item.min_aulas_unidas = min_aulas.get() or 1
                        item.max_aulas_unidas = max_aulas.get() or 4
                        item.save()
                        load_data()
                    except Exception as e:
                        messagebox.showerror("Erro de Validação", str(e))
                    
        def on_select(event):
            sel = tree.selection()
            if sel:
                idx = tree.index(sel[0])
                item_id = item_ids[idx]
                item = Alocacao.get_by_id(item_id)
                if item:
                    turmas = {t.id: t.nome for t in Turma.get_all()}
                    discs = {d.id: d.nome for d in Disciplina.get_all()}
                    profs = {p.id: p.nome for p in Professor.get_all()}
                    
                    t_id.set(turmas.get(item.turma_id, ''))
                    d_id.set(discs.get(item.disciplina_id, ''))
                    p_id.set(profs.get(item.professor_id, ''))
                    
                    q_aulas.delete(0, tk.END)
                    q_aulas.insert(0, str(item.qtd_aulas))
                    
                    min_aulas.delete(0, tk.END)
                    min_aulas.insert(0, str(getattr(item, 'min_aulas_unidas', 1)))
                    
                    max_aulas.delete(0, tk.END)
                    max_aulas.insert(0, str(getattr(item, 'max_aulas_unidas', 4)))
                    
        tree.bind('<<TreeviewSelect>>', on_select)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Adicionar", command=add_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Alterar", command=edit_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Remover", command=del_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Atualizar Lista", command=load_data).pack(side=tk.LEFT, padx=5)
        
        load_data()
        frame.refresh = load_data
        return frame

    def create_slot_turma_tab(self):
        frame = ttk.Frame(self.modules_frame)
        self._add_back_btn(frame)
        
        lbl_title = ttk.Label(frame, text="Slots das Turmas", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)
        
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(top_frame, text="Selecione a Turma:").pack(side=tk.LEFT)
        
        self.st_turma_cb = ttk.Combobox(top_frame, state="readonly")
        self.st_turma_cb.pack(side=tk.LEFT, padx=5)
        
        grid_frame = ttk.Frame(frame)
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.st_vars = {}
        
        def toggle_st(slot_id, turma_id):
            var = self.st_vars[slot_id]
            st = next((x for x in SlotTurma.get_all() if x.slot_id == slot_id and x.turma_id == turma_id), None)
            if var.get():
                if not st:
                    SlotTurma(turma_id=turma_id, slot_id=slot_id).save()
            else:
                if st:
                    try:
                        st.delete()
                    except Exception as e:
                        messagebox.showerror("Erro", str(e))

        def load_grid(event=None):
            for widget in grid_frame.winfo_children():
                widget.destroy()
            
            sel_str = self.st_turma_cb.get()
            if not sel_str: return
            t_obj = next((t for t in Turma.get_all() if t.nome == sel_str), None)
            if not t_obj: return
            turma_id = t_obj.id
            
            slots, horarios, dias, slot_map = self.get_slot_grid_data()
            st_all = [x.slot_id for x in SlotTurma.get_all() if x.turma_id == turma_id]
            self.st_vars.clear()

            ttk.Label(grid_frame, text="Horário", font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=0, sticky="nsew")
            for col, dia in enumerate(dias):
                ttk.Label(grid_frame, text=dia, font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=col+1, sticky="nsew")

            for row, h in enumerate(horarios):
                ttk.Label(grid_frame, text=h, borderwidth=1, relief="solid").grid(row=row+1, column=0, sticky="nsew")
                for col, dia in enumerate(dias):
                    s = slot_map.get((dia, h))
                    if s:
                        var = tk.BooleanVar(value=s.id in st_all)
                        self.st_vars[s.id] = var
                        cb = ttk.Checkbutton(grid_frame, variable=var, command=lambda sid=s.id, tid=turma_id: toggle_st(sid, tid))
                        cb.grid(row=row+1, column=col+1, sticky="nsew", padx=10)
                    else:
                        ttk.Label(grid_frame, text="-").grid(row=row+1, column=col+1)

        self.st_turma_cb.bind("<<ComboboxSelected>>", load_grid)
        
        def update_cb():
            current_sel = self.st_turma_cb.get()
            turmas = Turma.get_all()
            self.st_turma_cb['values'] = [t.nome for t in turmas]
            if turmas:
                if current_sel and current_sel in self.st_turma_cb['values']:
                    self.st_turma_cb.set(current_sel)
                else:
                    self.st_turma_cb.current(0)
                load_grid()
                
        ttk.Button(top_frame, text="Atualizar Turmas", command=update_cb).pack(side=tk.LEFT, padx=5)
        update_cb()
        frame.refresh = update_cb
        return frame

    def create_slot_prof_tab(self):
        frame = ttk.Frame(self.modules_frame)
        self._add_back_btn(frame)
        
        lbl_title = ttk.Label(frame, text="Disponibilidade do Professor", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)
        
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(top_frame, text="Selecione o Professor:").pack(side=tk.LEFT)
        
        self.sp_prof_cb = ttk.Combobox(top_frame, state="readonly")
        self.sp_prof_cb.pack(side=tk.LEFT, padx=5)
        
        grid_frame = ttk.Frame(frame)
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.sp_vars = {}
        
        def toggle_sp(slot_id, prof_id):
            var = self.sp_vars[slot_id]
            sp = next((x for x in SlotProfessor.get_all() if x.slot_id == slot_id and x.professor_id == prof_id), None)
            if var.get():
                if not sp:
                    SlotProfessor(professor_id=prof_id, slot_id=slot_id).save()
            else:
                if sp:
                    try:
                        sp.delete()
                    except Exception as e:
                        messagebox.showerror("Erro ao remover", str(e))

        def load_grid(event=None):
            for widget in grid_frame.winfo_children():
                widget.destroy()
            
            sel_str = self.sp_prof_cb.get()
            if not sel_str: return
            p_obj = next((p for p in Professor.get_all() if p.nome == sel_str), None)
            if not p_obj: return
            prof_id = p_obj.id
            
            slots, horarios, dias, slot_map = self.get_slot_grid_data()
            sp_all = [x.slot_id for x in SlotProfessor.get_all() if x.professor_id == prof_id]
            self.sp_vars.clear()

            ttk.Label(grid_frame, text="Horário", font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=0, sticky="nsew")
            for col, dia in enumerate(dias):
                ttk.Label(grid_frame, text=dia, font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=col+1, sticky="nsew")

            for row, h in enumerate(horarios):
                ttk.Label(grid_frame, text=h, borderwidth=1, relief="solid").grid(row=row+1, column=0, sticky="nsew")
                for col, dia in enumerate(dias):
                    s = slot_map.get((dia, h))
                    if s:
                        var = tk.BooleanVar(value=s.id in sp_all)
                        self.sp_vars[s.id] = var
                        cb = ttk.Checkbutton(grid_frame, variable=var, command=lambda sid=s.id, pid=prof_id: toggle_sp(sid, pid))
                        cb.grid(row=row+1, column=col+1, sticky="nsew", padx=10)
                    else:
                        ttk.Label(grid_frame, text="-").grid(row=row+1, column=col+1)

        self.sp_prof_cb.bind("<<ComboboxSelected>>", load_grid)
        
        def update_cb():
            current_sel = self.sp_prof_cb.get()
            profs = Professor.get_all()
            self.sp_prof_cb['values'] = [p.nome for p in profs]
            if profs:
                if current_sel and current_sel in self.sp_prof_cb['values']:
                    self.sp_prof_cb.set(current_sel)
                else:
                    self.sp_prof_cb.current(0)
                load_grid()
                
        ttk.Button(top_frame, text="Atualizar Profs", command=update_cb).pack(side=tk.LEFT, padx=5)
        update_cb()
        frame.refresh = update_cb
        return frame
        
    def create_solver_tab(self):
        frame = ttk.Frame(self.modules_frame)
        self._add_back_btn(frame)
        
        lbl_title = ttk.Label(frame, text="Geração e Visualização do Horário", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)
        
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(top_frame, text="Algoritmo:").pack(side=tk.LEFT, padx=5)
        algo_cb = ttk.Combobox(top_frame, state="readonly", values=["Hill Climbing", "Simulated Annealing", "Algoritmo Genético"])
        algo_cb.current(0)
        algo_cb.pack(side=tk.LEFT, padx=5)
        
        self.solver_text = tk.Text(frame, height=8)
        self.solver_text.pack(fill=tk.X, padx=5, pady=5)
        
        notebook_result = ttk.Notebook(frame)
        notebook_result.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        def solve():
            algo = algo_cb.get()
            self.solver_text.delete(1.0, tk.END)
            self.solver_text.insert(tk.END, f"Iniciando solução com {algo}...\n")
            self.solver_text.update()
            
            for tab in notebook_result.tabs():
                notebook_result.forget(tab)
            notebook_result.update()
                
            try:
                manager = SolverManager()
                if algo == "Hill Climbing":
                    solucao, problema = manager.resolver_com_hill_climbing()
                elif algo == "Simulated Annealing":
                    solucao, problema = manager.resolver_com_simulated_annealing()
                else:
                    solucao, problema = manager.resolver_com_genetic_algorithm()
                    
                fitness, detalhes, violacoes_slots = problema.avalia_com_detalhes(solucao)
                
                self.solver_text.insert(tk.END, f"Solução Encontrada (Fitness={fitness})\n")
                if len(detalhes) == 0:
                    self.solver_text.insert(tk.END, "Nenhuma penalidade!\n")
                for d in detalhes:
                    self.solver_text.insert(tk.END, f"- {d}\n")
                    
                turmas = {t.id: t.nome for t in Turma.get_all()}
                slots = {s.id: s for s in Slot.get_all()}
                profs = {p.id: p.apelido for p in Professor.get_all()}
                discs = {d.id: d.apelido for d in Disciplina.get_all()}
                
                _, horarios, dias, slot_map = self.get_slot_grid_data()
                
                # Agrupar solução por turma
                solucao_por_turma = {}
                for (turma_id, slot_id), aloc in solucao.items():
                    if turma_id not in solucao_por_turma:
                        solucao_por_turma[turma_id] = {}
                    solucao_por_turma[turma_id][slot_id] = aloc
                
                for t_id, t_nome in turmas.items():
                    t_frame = ttk.Frame(notebook_result)
                    notebook_result.add(t_frame, text=t_nome)
                    
                    ttk.Label(t_frame, text="Horário", font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=0, sticky="nsew")
                    for col, dia in enumerate(dias):
                        ttk.Label(t_frame, text=dia, font=("Arial", 10, "bold"), borderwidth=1, relief="solid").grid(row=0, column=col+1, sticky="nsew")

                    for row, h in enumerate(horarios):
                        ttk.Label(t_frame, text=h, borderwidth=1, relief="solid").grid(row=row+1, column=0, sticky="nsew")
                        for col, dia in enumerate(dias):
                            s = slot_map.get((dia, h))
                            cell_text = "-"
                            bg_color = "SystemButtonFace"
                            fg_color = "black"
                            
                            if s and s.id in solucao_por_turma.get(t_id, {}):
                                aloc = solucao_por_turma.get(t_id, {}).get(s.id)
                                if aloc:
                                    p_n = profs.get(aloc.professor_id, getattr(aloc, 'professor_id', ''))
                                    d_n = discs.get(aloc.disciplina_id, getattr(aloc, 'disciplina_id', ''))
                                    cell_text = f"{d_n}\n({p_n})"
                                else:
                                    cell_text = "VAZIO"
                                    
                                violacao = violacoes_slots.get((t_id, s.id))
                                if violacao == "Forte":
                                    bg_color = "red"
                                    fg_color = "white"
                                elif violacao == "Fraca":
                                    bg_color = "blue"
                                    fg_color = "white"
                            
                            lbl = ttk.Label(t_frame, text=cell_text, borderwidth=1, relief="solid", justify=tk.CENTER, background=bg_color, foreground=fg_color)
                            lbl.grid(row=row+1, column=col+1, sticky="nsew", ipadx=5, ipady=5)
                            
                    # Configurar pesos das colunas
                    for i in range(len(dias) + 1):
                        t_frame.columnconfigure(i, weight=1)
                        
            except Exception as e:
                self.solver_text.insert(tk.END, f"\nErro ao gerar horário: {str(e)}\n")

        ttk.Button(top_frame, text="Gerar Horário", command=solve).pack(side=tk.LEFT, padx=5)
        return frame

if __name__ == "__main__":
    app = App()
    app.mainloop()

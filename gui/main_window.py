"""Janela principal do Shipping Sweet Spot Optimizer (PySide6)."""
import json
import sys
from pathlib import Path
from typing import List, Optional
from datetime import datetime

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import (
    QEasingCurve, QPropertyAnimation, QThread, QTimer, Qt, Signal,
)
from PySide6.QtGui import QFont, QFontDatabase, QIcon
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout,
    QFrame, QGraphicsOpacityEffect, QGroupBox, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit,
    QPushButton, QSpinBox, QSplitter, QTableWidget, QTableWidgetItem,
    QTabWidget, QTextEdit, QVBoxLayout, QWidget,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from core.models import OptimizationResult, ShippingMethod, WeightTier
from core.analyzer import analyze
from gui.charts import plot_dashboard


def base_dir() -> Path:
    """Diretório base (funciona também no executável PyInstaller)."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))


def config_path() -> Path:
    """Arquivo de persistência dos métodos (ao lado do executável)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).with_name("methods.json")
    return Path(__file__).resolve().parents[1] / "methods.json"


DEFAULT_METHODS = [
    ShippingMethod(
        "China Post Sea Mail :0-20kg", 0.0, 20.0, 100.0,
        currency="USD",
        fixed_cost=25.03, cost_per_kg=4.34,
        weight_granularity=1.0, money_decimals=2,
        delivery_days_min=60, delivery_days_max=180, time_factor=6.0,
    ),
    ShippingMethod(
        "SH-SAL :3-30KG", 3.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=19.28, cost_per_kg=9.64,
        weight_granularity=1.0, money_decimals=2,
        delivery_days_min=30, delivery_days_max=60, time_factor=1.0,
    ),
    ShippingMethod(
        "China Post SAL :0-30KG", 0.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=21.39, cost_per_kg=11.30,
        weight_granularity=1.0, money_decimals=2,
        delivery_days_min=20, delivery_days_max=60, time_factor=1.0,
    ),
    ShippingMethod(
        "BR-Tariffless P:2-20kg", 2.0, 20.0, 100.0,
        currency="USD",
        fixed_cost=8.89, cost_per_kg=14.76,
        weight_granularity=0.5, money_decimals=2,
        volume_ratio=6000.0, max_dimension_cm=100.0,
        max_sum_dimensions_cm=200.0,
        delivery_days_min=10, delivery_days_max=20, time_factor=1.0,
    ),
    ShippingMethod(
        "BR-Tariffless E:2-30kg", 2.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=8.84, cost_per_kg=15.54,
        weight_granularity=0.5, money_decimals=2,
        volume_ratio=6000.0, max_dimension_cm=100.0,
        max_sum_dimensions_cm=200.0,
        delivery_days_min=10, delivery_days_max=20, time_factor=1.0,
    ),
    ShippingMethod(
        "HZ-EMS :0-30kg", 0.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=17.33, cost_per_kg=16.56,
        weight_granularity=0.5, money_decimals=2,
        delivery_days_min=12, delivery_days_max=30, time_factor=1.0,
    ),
    ShippingMethod(
        "JD-EXP-EF :3-20kg", 3.0, 20.0, 100.0,
        currency="USD",
        fixed_cost=11.01, cost_per_kg=20.18,
        weight_granularity=0.5, money_decimals=2,
        volume_ratio=8000.0, max_dimension_cm=145.0,
        max_sum_dimensions_cm=180.0,
        delivery_days_min=15, delivery_days_max=35, time_factor=1.0,
    ),
    ShippingMethod(
        "BY-GZ-BR :2-30KG", 2.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=17.04, cost_per_kg=20.10,
        weight_granularity=0.3, money_decimals=2,
        delivery_days_min=15, delivery_days_max=30, time_factor=1.0,
    ),
    ShippingMethod(
        "BJ-E-EMS :0-30KG", 0.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=21.63, cost_per_kg=19.20,
        weight_granularity=0.05, money_decimals=2,
        delivery_days_min=10, delivery_days_max=30, time_factor=1.0,
    ),
    ShippingMethod(
        "SC-EMS :0-30KG", 0.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=22.90, cost_per_kg=19.58,
        weight_granularity=0.5, money_decimals=2,
        delivery_days_min=10, delivery_days_max=15, time_factor=1.0,
    ),
    ShippingMethod(
        "China Post Big Air Mail（PUREWEIGHT） :0-30KG", 0.0, 30.0, 150.0,
        currency="USD",
        fixed_cost=24.10, cost_per_kg=22.59,
        weight_granularity=1.0, money_decimals=2,
        delivery_days_min=15, delivery_days_max=50, time_factor=1.0,
    ),
    ShippingMethod(
        "SC-EMS :E 0-20KG", 0.0, 20.0, 100.0,
        currency="USD",
        fixed_cost=30.73, cost_per_kg=23.20,
        weight_granularity=0.5, money_decimals=2,
        delivery_days_min=10, delivery_days_max=15, time_factor=1.0,
    ),
    ShippingMethod(
        "JD-EXP-EF Battery-line:0-12kg", 0.0, 12.0, 60.0,
        currency="USD",
        fixed_cost=10.70, cost_per_kg=28.60,
        weight_granularity=0.1, money_decimals=2,
        delivery_days_min=15, delivery_days_max=35, time_factor=1.0,
    ),
]


class MethodDialog(QDialog):
    """Formulário completo com validação de entrada."""

    def __init__(self, parent=None, method: Optional[ShippingMethod] = None):
        super().__init__(parent)
        self.setWindowTitle("Método de Envio")
        self.setMinimumWidth(520)
        form = QFormLayout(self)

        self.name = QLineEdit()
        self.currency = QLineEdit("R$")
        self.min_w = QDoubleSpinBox(maximum=1e6, decimals=2, value=1.0)
        self.max_w = QDoubleSpinBox(maximum=1e6, decimals=2, value=30.0)
        self.max_total = QDoubleSpinBox(maximum=1e7, decimals=2, value=500.0)
        self.fixed = QDoubleSpinBox(maximum=1e6, decimals=2)
        self.per_kg = QDoubleSpinBox(maximum=1e6, decimals=3)
        self.extra = QDoubleSpinBox(maximum=1e6, decimals=2)
        self.insurance = QDoubleSpinBox(maximum=1e6, decimals=3)
        self.max_pkgs = QSpinBox(maximum=10000, value=100)
        self.granularity = QDoubleSpinBox(maximum=1000, decimals=3)
        self.decimals = QSpinBox(minimum=0, maximum=6, value=2)

        rows = [("Nome", self.name), ("Moeda", self.currency),
                ("Peso mínimo por pacote (kg)", self.min_w),
                ("Peso máximo por pacote (kg)", self.max_w),
                ("Peso máximo total (kg)", self.max_total),
                ("Taxa fixa por pacote", self.fixed),
                ("Tarifa por kg", self.per_kg),
                ("Taxas adicionais por pacote", self.extra),
                ("Seguro por kg", self.insurance),
                ("Limite de pacotes", self.max_pkgs),
                ("Granularidade do peso (kg, 0 = livre)", self.granularity),
                ("Casas decimais do dinheiro", self.decimals)]
        for label, w in rows:
            form.addRow(label, w)

        grp = QGroupBox("Faixas de peso (opcional)")
        gl = QVBoxLayout(grp)
        self.tiers = QTableWidget(0, 3)
        self.tiers.setHorizontalHeaderLabels(
            ["Peso máximo (kg)", "Custo", "Absoluto? (sim/não)"])
        self.tiers.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tiers.setMaximumHeight(160)
        gl.addWidget(self.tiers)
        add_row = QPushButton("Adicionar faixa")
        add_row.clicked.connect(lambda: self._add_tier_row())
        rm_row = QPushButton("Remover faixa selecionada")
        rm_row.clicked.connect(lambda: self.tiers.removeRow(self.tiers.currentRow()))
        hl = QHBoxLayout()
        hl.addWidget(add_row)
        hl.addWidget(rm_row)
        hl.addStretch()
        gl.addLayout(hl)
        form.addRow(grp)

        self.error = QLabel("")
        self.error.setStyleSheet("color:#c0392b")
        self.error.setWordWrap(True)
        form.addRow(self.error)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

        if method:
            self._load(method)

    def _add_tier_row(self, t: Optional[WeightTier] = None):
        r = self.tiers.rowCount()
        self.tiers.insertRow(r)
        self.tiers.setItem(r, 0, QTableWidgetItem(str(t.max_weight if t else "")))
        self.tiers.setItem(r, 1, QTableWidgetItem(str(t.cost if t else "")))
        self.tiers.setItem(r, 2, QTableWidgetItem(
            ("sim" if t.absolute else "nao") if t else "sim"))

    def _load(self, m: ShippingMethod):
        self.name.setText(m.name)
        self.currency.setText(m.currency)
        self.min_w.setValue(m.min_weight)
        self.max_w.setValue(m.max_weight)
        self.max_total.setValue(m.max_total_weight)
        self.fixed.setValue(m.fixed_cost)
        self.per_kg.setValue(m.cost_per_kg)
        self.extra.setValue(m.extra_fees)
        self.insurance.setValue(m.insurance_per_kg)
        self.max_pkgs.setValue(m.max_packages)
        self.granularity.setValue(m.weight_granularity)
        self.decimals.setValue(m.money_decimals)
        for t in m.tiers:
            self._add_tier_row(t)

    def _accept(self):
        try:
            tiers = []
            for r in range(self.tiers.rowCount()):
                w = float(self.tiers.item(r, 0).text().replace(",", "."))
                c = float(self.tiers.item(r, 1).text().replace(",", "."))
                absolute = self.tiers.item(r, 2).text().strip().lower() != "nao"
                tiers.append(WeightTier(w, c, absolute))
            m = ShippingMethod(
                name=self.name.text().strip(),
                min_weight=self.min_w.value(),
                max_weight=self.max_w.value(),
                max_total_weight=self.max_total.value(),
                currency=self.currency.text().strip() or "R$",
                fixed_cost=self.fixed.value(),
                cost_per_kg=self.per_kg.value(),
                extra_fees=self.extra.value(),
                insurance_per_kg=self.insurance.value(),
                tiers=tiers,
                max_packages=self.max_pkgs.value(),
                weight_granularity=self.granularity.value(),
                money_decimals=self.decimals.value(),
            )
            errs = m.validate()
            if errs:
                self.error.setText(" ".join(errs))
                return
            self.method = m
            self.accept()
        except ValueError:
            self.error.setText("Valores numéricos inválidos nas faixas tarifárias.")


class _RatesWorker(QThread):
    """Busca as cotações fora da thread da UI para não travar o startup."""
    done = Signal(dict)

    def run(self):
        from core.rates import get_rates
        try:
            rates = get_rates() or {}
        except Exception:
            rates = {}
        self.done.emit(rates)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Shipping Sweet Spot Optimizer")
        self.resize(1180, 780)
        icon = base_dir() / "assets" / "icon.png"
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))

        # ---- fonte PT Serif (se o TTF estiver em assets/) ----
        self._serif_family = "PT Serif"
        font_file = base_dir() / "assets" / "PTSerif-Regular.ttf"
        if font_file.exists():
            QFontDatabase.addApplicationFont(str(font_file))
        self._serif_font = QFont(self._serif_family, 10)

        self.methods: List[ShippingMethod] = self._load_methods()
        self.results: List = []

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_optimize_tab(), "Otimizar")
        self.tabs.addTab(self._build_charts_tab(), "Gráficos")
        self.tabs.addTab(self._build_methods_tab(), "Métodos de Envio")
        self.tabs.addTab(self._build_inspector_tab(), "Inspecionar PD")

        central = QWidget()
        cl = QVBoxLayout(central)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)
        cl.addWidget(self._build_rates_banner())
        cl.addWidget(self.tabs)
        self.setCentralWidget(central)

        self._rates_worker: Optional[_RatesWorker] = None
        self._update_rates_banner()
        self._rates_timer = QTimer(self)
        self._rates_timer.setInterval(10 * 60 * 1000)
        self._rates_timer.timeout.connect(self._update_rates_banner)
        self._rates_timer.start()

        self._refresh_methods_table()

    # ------------------------------ persistência ---------------------- #
    def _load_methods(self) -> List[ShippingMethod]:
        p = config_path()
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                return [ShippingMethod(
                    name=d["name"], min_weight=d["min_weight"],
                    max_weight=d["max_weight"],
                    max_total_weight=d["max_total_weight"],
                    currency=d.get("currency", "R$"),
                    fixed_cost=d.get("fixed_cost", 0.0),
                    cost_per_kg=d.get("cost_per_kg", 0.0),
                    extra_fees=d.get("extra_fees", 0.0),
                    insurance_per_kg=d.get("insurance_per_kg", 0.0),
                    tiers=[WeightTier(**t) for t in d.get("tiers", [])],
                    max_packages=d.get("max_packages", 100),
                    weight_granularity=d.get("weight_granularity", 0.0),
                    money_decimals=d.get("money_decimals", 2),
                    volume_ratio=d.get("volume_ratio", 0.0),
                    max_dimension_cm=d.get("max_dimension_cm", 0.0),
                    max_sum_dimensions_cm=d.get("max_sum_dimensions_cm", 0.0),
                    delivery_days_min=d.get("delivery_days_min", 0),
                    delivery_days_max=d.get("delivery_days_max", 0),
                ) for d in data]
            except (KeyError, ValueError, json.JSONDecodeError):
                pass
        return list(DEFAULT_METHODS)

    def _save_methods(self):
        import dataclasses
        try:
            config_path().write_text(
                json.dumps([dataclasses.asdict(m) for m in self.methods],
                           ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass

    # ------------------------------ abas ------------------------------ #
    def _build_optimize_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)

        top = QHBoxLayout()
        top.addWidget(QLabel("Peso (kg):"))
        self.weight_input = QLineEdit("15.0")
        self.weight_input.setMaximumWidth(80)
        top.addWidget(self.weight_input)

        top.addWidget(QLabel("Dimensões (cm) L×A×P:"))
        self.dim_l = QDoubleSpinBox(maximum=1000, decimals=1, value=0.0)
        self.dim_a = QDoubleSpinBox(maximum=1000, decimals=1, value=0.0)
        self.dim_p = QDoubleSpinBox(maximum=1000, decimals=1, value=0.0)
        for spin in (self.dim_l, self.dim_a, self.dim_p):
            spin.setMaximumWidth(70)
            top.addWidget(spin)

        btn = QPushButton("Analisar")
        btn.clicked.connect(self.run_optimization)
        top.addWidget(btn)
        top.addStretch()
        v.addLayout(top)

        splitter = QSplitter(Qt.Horizontal)

        self.results_table = QTableWidget()
        self.results_table.setColumnCount(9)
        self.results_table.setHorizontalHeaderLabels([
            "Método", "Viável?", "Custo", "Fator tempo",
            "Custo efetivo", "Efetivo/kg", "Peso faturável", "Prazo", "Motivo"])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.results_table.setSelectionBehavior(QTableWidget.SelectRows)
        splitter.addWidget(self.results_table)

        self.analysis = QTextEdit()
        self.analysis.setReadOnly(True)
        self.analysis.setFont(self._serif_font)
        self.analysis.setMinimumWidth(340)
        splitter.addWidget(self.analysis)

        splitter.setSizes([620, 440])
        v.addWidget(splitter)
        return w

    def _build_methods_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        self.methods_table = QTableWidget()
        self.methods_table.setColumnCount(8)
        self.methods_table.setHorizontalHeaderLabels([
            "Nome", "Mín (kg)", "Máx (kg)", "Total máx (kg)", "Fixo",
            "Por kg", "Máx pacotes", "Faixas"])
        self.methods_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch)
        self.methods_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.methods_table.setSelectionBehavior(QTableWidget.SelectRows)
        v.addWidget(self.methods_table)

        btns = QHBoxLayout()
        for label, slot in [("Adicionar", self._add_method),
                            ("Editar", self._edit_method),
                            ("Remover", self._remove_method)]:
            b = QPushButton(label)
            b.clicked.connect(slot)
            btns.addWidget(b)
        btns.addStretch()
        v.addLayout(btns)
        return w

    def _build_inspector_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.addWidget(QLabel(
            "Tabela de estados da PD para a última carga calculada "
            "(linhas = nº de pacotes, colunas = peso em passos de Δ). "
            "Valores '-' = estado inatingível (custo infinito)."))
        self.dp_table = QTableWidget()
        self.dp_table.setEditTriggers(QTableWidget.NoEditTriggers)
        v.addWidget(self.dp_table)
        return w
    
    def _build_charts_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        self.figure = Figure(figsize=(10, 7), constrained_layout=True)
        self.canvas = FigureCanvas(self.figure)
        v.addWidget(self.canvas)
        return w

    def _build_rates_banner(self) -> QFrame:
        """Banner superior com live dot pulsante e cotações USD/CNY."""
        banner = QFrame()
        banner.setObjectName("ratesBanner")
        banner.setStyleSheet(
            "QFrame#ratesBanner {"
            "  background-color: #f4faf4;"
            "  border: 1px solid #d6e8d5;"
            "  border-radius: 6px;"
            "  margin: 6px;"
            "}"
        )
        h = QHBoxLayout(banner)
        h.setContentsMargins(12, 6, 12, 6)
        h.setSpacing(8)

        self.live_dot = QLabel("●")
        self.live_dot.setStyleSheet("color: #2ecc71; font-size: 16px;")
        self.live_dot.setFixedWidth(16)
        effect = QGraphicsOpacityEffect(self.live_dot)
        self.live_dot.setGraphicsEffect(effect)
        self._dot_anim = QPropertyAnimation(effect, b"opacity", self)
        self._dot_anim.setDuration(1400)
        self._dot_anim.setStartValue(1.0)
        self._dot_anim.setKeyValueAt(0.5, 0.25)
        self._dot_anim.setEndValue(1.0)
        self._dot_anim.setLoopCount(-1)
        self._dot_anim.setEasingCurve(QEasingCurve.InOutSine)
        self._dot_anim.start()

        title = QLabel("Cotação ao vivo")
        title.setStyleSheet("color: #2c3e50; font-weight: 600;")

        self.rates_banner = QLabel("Carregando...")
        self.rates_banner.setStyleSheet("color: #555;")

        self.rates_timestamp = QLabel("")
        self.rates_timestamp.setStyleSheet("color: #999; font-size: 11px;")

        h.addWidget(self.live_dot)
        h.addWidget(title)
        h.addWidget(QLabel("|"))
        h.addWidget(self.rates_banner)
        h.addStretch()
        h.addWidget(self.rates_timestamp)
        return banner

    def _update_rates_banner(self):
        """Dispara a busca em background; mantém o banner responsivo."""
        if self._rates_worker is not None and self._rates_worker.isRunning():
            return
        self.rates_banner.setText("Carregando...")
        self.rates_timestamp.setText("")
        self.live_dot.setStyleSheet("color: #f1c40f; font-size: 16px;")

        self._rates_worker = _RatesWorker(self)
        self._rates_worker.done.connect(self._on_rates_loaded)
        self._rates_worker.start()

    def _on_rates_loaded(self, rates: dict):
        if not rates:
            self.rates_banner.setText("Cotações indisponíveis")
            self.rates_timestamp.setText("")
            self.live_dot.setStyleSheet("color: #e74c3c; font-size: 16px;")
            return
        usd = rates.get("USD")
        cny = rates.get("CNY")
        parts = []
        if usd:
            parts.append(f"USD  R$ {usd:.2f}")
        if cny:
            parts.append(f"CNY  R$ {cny:.2f}")
        self.rates_banner.setText("     ·     ".join(parts) if parts else "Sem dados")
        self.rates_timestamp.setText(
            f"atualizado {datetime.now().strftime('%H:%M')}")
        self.live_dot.setStyleSheet("color: #2ecc71; font-size: 16px;")

    # ------------------------------ ações ----------------------------- #
    def _add_method(self):
        dlg = MethodDialog(self)
        if dlg.exec():
            self.methods.append(dlg.method)
            self._after_methods_change()

    def _edit_method(self):
        row = self.methods_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um método.")
            return
        dlg = MethodDialog(self, self.methods[row])
        if dlg.exec():
            self.methods[row] = dlg.method
            self._after_methods_change()

    def _remove_method(self):
        row = self.methods_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um método.")
            return
        if QMessageBox.question(self, "Confirmar",
                                f"Remover '{self.methods[row].name}'?") \
                == QMessageBox.Yes:
            del self.methods[row]
            self._after_methods_change()

    def _after_methods_change(self):
        self._refresh_methods_table()
        self._save_methods()

    def _refresh_methods_table(self):
        self.methods_table.setRowCount(0)
        for m in self.methods:
            r = self.methods_table.rowCount()
            self.methods_table.insertRow(r)
            vals = [m.name, f"{m.min_weight:g}", f"{m.max_weight:g}",
                    f"{m.max_total_weight:g}", f"{m.fixed_cost:g}",
                    f"{m.cost_per_kg:g}", str(m.max_packages),
                    str(len(m.tiers))]
            for c, v in enumerate(vals):
                self.methods_table.setItem(r, c, QTableWidgetItem(v))

    # ------------------------------ otimização ------------------------ #
    def _read_dims(self):
        L, A, P = self.dim_l.value(), self.dim_a.value(), self.dim_p.value()
        return (L, A, P) if (L > 0 and A > 0 and P > 0) else None


    def run_optimization(self):
        try:
            total = float(self.weight_input.text().replace(",", "."))
            if total <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.critical(self, "Entrada inválida",
                                "Digite um peso positivo e numérico.")
            return
        if not self.methods:
            QMessageBox.critical(self, "Sem métodos",
                                "Cadastre um método de envio primeiro.")
            return

        dims = self._read_dims()
        self.results = analyze(self.methods, total, dims)
        self._fill_results_table()
        self._fill_analysis(total)

        w_min = 0.5
        w_max = min(50.0, max(m.max_weight for m in self.methods) + 1)
        cur = self.methods[0].currency if self.methods else "USD"
        plot_dashboard(self.figure, self.methods, self.results,
                    w_min, w_max, total, currency=cur)
        self.canvas.draw_idle()


    def _fill_results_table(self):
        self.results_table.setRowCount(0)
        ordem = sorted(
            self.results,
            key=lambda r: (not r.viable, r.effective_cost_per_kg or 1e18))
        for r in ordem:
            row = self.results_table.rowCount()
            self.results_table.insertRow(row)
            if r.viable:
                vals = [
                    r.method.name, "sim",
                    f"{r.method.currency} {r.total_cost:.2f}",
                    f"×{r.time_factor:g}",
                    f"{r.method.currency} {r.effective_cost:.2f}",
                    f"{r.method.currency} {r.effective_cost_per_kg:.2f}/kg",
                    f"{r.billable_weight:.2f} kg",
                    f"{r.delivery_days_avg:g} d",
                    "",
                ]
            else:
                vals = [
                    r.method.name, "não", "-", f"×{r.time_factor:g}", "-", "-",
                    f"{r.billable_weight:.2f} kg" if r.billable_weight else "-",
                    f"{r.delivery_days_avg:g} d",
                    r.reason,
                ]
            for c, v in enumerate(vals):
                item = QTableWidgetItem(v)
                item.setTextAlignment(Qt.AlignCenter)
                self.results_table.setItem(row, c, item)


    def _fill_analysis(self, total):
        if not self.results:
            self.analysis.setHtml("<p>Sem resultados.</p>")
            return
        viáveis = [r for r in self.results if r.viable]
        inv = [r for r in self.results if not r.viable]
        if not viáveis:
            self.analysis.setHtml(
                "<h2>Nenhum método aceita esta carga</h2><ul>"
                + "".join(f"<li><b>{r.method.name}</b>: {r.reason}</li>"
                        for r in inv)
                + "</ul>")
            return

        melhor = min(viáveis, key=lambda r: r.effective_cost_per_kg)
        moeda = melhor.method.currency

        linhas = []
        linhas.append(f"<h2>Vencedor: {melhor.method.name}</h2>")
        linhas.append("<table cellspacing='4'>")
        linhas.append(f"<tr><td><b>Peso real</b></td><td>{total:g} kg</td></tr>")
        linhas.append(f"<tr><td><b>Peso faturável</b></td>"
                    f"<td>{melhor.billable_weight:.2f} kg"
                    + (f"  (volumétrico: {melhor.volume_weight:.2f} kg)"
                        if melhor.volume_weight > 0 else "")
                    + "</td></tr>")
        linhas.append(f"<tr><td><b>Custo</b></td>"
                    f"<td>{moeda} {melhor.total_cost:.2f}</td></tr>")
        linhas.append(f"<tr><td><b>Fator de tempo</b></td>"
                    f"<td>×{melhor.time_factor:g}</td></tr>")
        linhas.append(f"<tr><td><b>Custo efetivo</b></td>"
                    f"<td><b>{moeda} {melhor.effective_cost:.2f}</b></td></tr>")
        linhas.append(f"<tr><td><b>Custo efetivo/kg</b></td>"
                    f"<td>{moeda} {melhor.effective_cost_per_kg:.2f}/kg</td></tr>")
        linhas.append(f"<tr><td><b>Prazo médio</b></td>"
                    f"<td>{melhor.delivery_days_avg:g} dias</td></tr>")
        linhas.append("</table>")

        if melhor.sweet_weight:
            linhas.append(
                f"<h3>Sweet spot de {melhor.method.name}</h3>"
                f"<p>Peso ótimo: <b>{melhor.sweet_weight:g} kg</b> — "
                f"{moeda} {melhor.sweet_cost_per_kg:.2f}/kg.</p>")

        linhas.append("<h3>Ranking por custo efetivo/kg</h3><ol>")
        for r in sorted(viáveis, key=lambda r: r.effective_cost_per_kg):
            linhas.append(
                f"<li><b>{r.method.name}</b> — "
                f"{moeda} {r.effective_cost_per_kg:.2f}/kg "
                f"(custo {moeda} {r.total_cost:.2f} × {r.time_factor:g})</li>")
        linhas.append("</ol>")

        if inv:
            linhas.append("<h3>Inviáveis</h3><ul>")
            for r in inv:
                linhas.append(f"<li><b>{r.method.name}</b>: {r.reason}</li>")
            linhas.append("</ul>")

        self.analysis.setHtml("".join(linhas))
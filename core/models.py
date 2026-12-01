"""Modelos de dados do Shipping Sweet Spot Optimizer.

Este módulo define a estrutura configurável de um método de envio e a
função de custo de um único pacote. Nenhuma regra de um transportador
específico está hardcoded: tudo é parametrizável.
"""
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from math import ceil
from typing import List, Optional


def money(value: float, decimals: int = 2) -> float:
    """Arredonda valor monetário com ROUND_HALF_UP (regra contábil)."""
    if decimals < 0:
        return value
    quant = Decimal(1).scaleb(-decimals)
    return float(Decimal(str(value)).quantize(quant, rounding=ROUND_HALF_UP))


@dataclass
class WeightTier:
    """Faixa tarifária: vale para peso <= max_weight (a primeira que casar)."""
    max_weight: float
    cost: float
    absolute: bool = True  # True: preço fechado; False: adicional somado ao custo base


@dataclass
class ShippingMethod:
    """Método de envio genérico e totalmente configurável."""
    name: str
    min_weight: float              # peso mínimo por pacote (kg)
    max_weight: float              # peso máximo por pacote (kg)
    max_total_weight: float        # peso máximo total do método (kg)
    currency: str = "R$"
    fixed_cost: float = 0.0        # taxa fixa por pacote
    cost_per_kg: float = 0.0       # tarifa variável por kg
    extra_fees: float = 0.0        # taxas adicionais fixas por pacote
    insurance_per_kg: float = 0.0  # seguro/tarifa especial por kg
    tiers: List[WeightTier] = field(default_factory=list)
    max_packages: int = 100        # limite de quantidade de pacotes
    weight_granularity: float = 0.0  # arredondamento do peso (0 = livre); p/ cima
    money_decimals: int = 2        # arredondamento de valores monetários

    # --- Opção 2: peso volumétrico (todos 0 = comportamento antigo) ---
    volume_ratio: float = 0.0           # 0 = só peso real; >0 = divisor cm³/kg
    max_dimension_cm: float = 0.0       # maior lado permitido (0 = sem limite)
    max_sum_dimensions_cm: float = 0.0  # soma L+A+P (0 = sem limite)
        # --- Prazo estimado (dias). 0 em ambos = prazo desconhecido ---
    delivery_days_min: int = 0
    delivery_days_max: int = 0
        # --- Multiplicador de custo por tempo (1.0 = neutro; 6.0 = ~6x mais lento) ---
    time_factor: float = 1.0

    # ------------------------------------------------------------------ #
    # Função de custo de UM pacote: C(w)
    # ------------------------------------------------------------------ #
    def round_weight(self, weight: float) -> float:
        """Arredonda o peso para cima até a granularidade configurada."""
        g = self.weight_granularity
        if g and g > 0:
            return ceil(weight / g - 1e-9) * g
        return weight

    def package_cost(self, weight: float) -> Optional[float]:
        """Custo do pacote com peso `weight`, ou None se o peso for inválido.

        Estrutura tarifária suportada (combinável):
          * taxa fixa por pacote + tarifa por kg;
          * faixas de peso (preço absoluto ou adicional);
          * taxas adicionais fixas por pacote;
          * seguro por kg;
          * arredondamento de peso (granularidade) e de valor monetário.
        """
        eps = 1e-9
        if weight < self.min_weight - eps or weight > self.max_weight + eps:
            return None
        w = self.round_weight(weight)
        if w > self.max_weight + eps or w < self.min_weight - eps:
            return None  # arredondamento extrapola o limite da faixa

        base = self.fixed_cost + self.cost_per_kg * w
        cost = base
        if self.tiers:
            tier = next((t for t in sorted(self.tiers, key=lambda t: t.max_weight)
                         if w <= t.max_weight + eps), None)
            if tier is None:
                return None  # peso acima da maior faixa cadastrada
            cost = tier.cost if tier.absolute else base + tier.cost

        cost += self.extra_fees + self.insurance_per_kg * w
        return money(cost, self.money_decimals)

    def validate(self) -> List[str]:
        """Retorna lista de erros de configuração (vazia se válida)."""
        errs = []
        if not self.name.strip():
            errs.append("Nome é obrigatório.")
        if self.min_weight < 0:
            errs.append("Peso mínimo não pode ser negativo.")
        if self.max_weight <= self.min_weight:
            errs.append("Peso máximo deve ser maior que o mínimo.")
        if self.max_total_weight <= 0:
            errs.append("Peso máximo total deve ser positivo.")
        if self.max_packages < 1:
            errs.append("Limite de pacotes deve ser >= 1.")
        if self.weight_granularity < 0:
            errs.append("Granularidade não pode ser negativa.")
        if self.money_decimals < 0 or self.money_decimals > 6:
            errs.append("Casas decimais devem estar entre 0 e 6.")
        if self.volume_ratio < 0:
            errs.append("Volume ratio não pode ser negativo.")
        if self.time_factor <= 0:
            errs.append("Fator de tempo deve ser > 0.")
        for t in self.tiers:
            if t.max_weight <= 0:
                errs.append(f"Faixa '{t.max_weight}': peso máximo inválido.")
        return errs


@dataclass
class OptimizationResult:
    """Resultado completo da otimização de uma carga num método."""
    method: ShippingMethod
    total_weight: float
    num_packages: int
    weights: List[float]
    total_cost: float
    cost_per_kg: float
    cost_per_package: float
    marginal_next: Optional[float]
    marginal_prev: Optional[float]
    curve: List[tuple]
    dp_table: List[List[float]]
    choice_table: List[List[int]]
    step: float
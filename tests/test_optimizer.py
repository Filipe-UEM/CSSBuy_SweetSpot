"""Testes automatizados — soluções conferidas manualmente."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.models import ShippingMethod, WeightTier  # noqa: E402
from core.optimizer import SweetSpotOptimizer  # noqa: E402

OPT = SweetSpotOptimizer(weight_step=0.1)


def base(**kw):
    defaults = dict(name="T", min_weight=1.0, max_weight=20.0,
                    max_total_weight=1000.0)
    defaults.update(kw)
    return ShippingMethod(**defaults)


# --------------------- CÁLCULO DE TARIFAS --------------------- #
def test_linear_cost():
    m = base(fixed_cost=10.0, cost_per_kg=2.0)
    # 10 kg => 10 + 2*10 = 30.00
    assert m.package_cost(10.0) == 30.0
    # fora dos limites
    assert m.package_cost(0.5) is None
    assert m.package_cost(21.0) is None


def test_tiered_absolute_and_additive():
    m = base(tiers=[WeightTier(5.0, 20.0), WeightTier(20.0, 40.0)],
             fixed_cost=5.0, extra_fees=2.0)
    # faixa absoluta: preço fechado + taxas adicionais
    assert m.package_cost(4.0) == 22.0   # 20 + 2
    assert m.package_cost(10.0) == 42.0  # 40 + 2
    # adicional: base (fixo+kg) + custo da faixa
    m2 = base(cost_per_kg=1.0, fixed_cost=5.0,
              tiers=[WeightTier(5.0, 7.0, absolute=False)])
    # 3kg => (5 + 3*1) + 7 = 15.00
    assert m2.package_cost(3.0) == 15.0


def test_insurance_and_money_rounding():
    m = base(fixed_cost=1.0, insurance_per_kg=0.333, money_decimals=2)
    # 1 + 0.333*3 = 1.999 -> 2.00
    assert m.package_cost(3.0) == 2.0


def test_weight_granularity_rounds_up():
    m = base(min_weight=0.5, weight_granularity=0.5, fixed_cost=10.0)
    # 1.2 kg arredondado para cima => 1.5 (custo fixo, mesmo valor)
    assert m.round_weight(1.2) == 1.5
    m2 = base(min_weight=0.5, weight_granularity=0.5, cost_per_kg=2.0)
    assert m2.package_cost(1.2) == 3.0  # 1.5 * 2


def test_validation_errors():
    errs = base(min_weight=10.0, max_weight=5.0).validate()
    assert any("máximo" in e for e in errs)
    assert base().validate() == []


# --------------------- OTIMIZAÇÃO (PD) --------------------- #
def test_optimum_linear_single_package():
    # Fixo 10 + 2/kg, 10 kg: 1x10kg=30 < 2x5kg=40 => ótimo = 1 pacote
    m = base(fixed_cost=10.0, cost_per_kg=2.0)
    r = OPT.optimize(10.0, m)
    assert r is not None and r.num_packages == 1
    assert r.total_cost == 30.0 and r.weights == [10.0]
    assert r.cost_per_kg == 3.0 and r.cost_per_package == 30.0


def test_optimum_split_when_cheaper():
    # Fixo 20, sem custo variável: 10kg => 1x10=20 vs 2x5=40 => 1 pacote.
    # Com peso 30kg (max/pacote 20): 2x15=40 < 1x20? não cobre; mínimo 2.
    m = base(fixed_cost=20.0, max_weight=20.0)
    r = OPT.optimize(30.0, m)
    assert r is not None and r.num_packages == 2
    assert r.total_cost == 40.0
    assert math.isclose(sum(r.weights), 30.0, abs_tol=1e-6)


def test_tiered_optimum():
    # Faixas: <=5kg=20; <=20kg=40. 10kg: 1x10=40; 2x5=40 => empate
    m = base(tiers=[WeightTier(5.0, 20.0), WeightTier(20.0, 40.0)])
    r = OPT.optimize(10.0, m)
    assert r is not None and r.total_cost == 40.0
    assert r.num_packages in (1, 2)
    # Agora 12kg: 1x12=40; 3x4=60; 2x6=80 => ótimo 1 pacote
    r2 = OPT.optimize(12.0, m)
    assert r2.num_packages == 1 and r2.total_cost == 40.0


def test_infeasible_max_packages():
    m = base(max_packages=2, max_weight=20.0)
    assert OPT.optimize(50.0, m) is None  # 2*20=40 < 50


def test_infeasible_total_weight():
    m = base(max_total_weight=20.0)
    assert OPT.optimize(50.0, m) is None


def test_infeasible_single_package_too_heavy():
    m = base(min_weight=5.0, max_weight=10.0, max_packages=1)
    assert OPT.optimize(30.0, m) is None


def test_small_load():
    # Carga menor que o mínimo por pacote => inviável
    m = base(min_weight=2.0, max_weight=20.0)
    assert OPT.optimize(1.0, m) is None
    # Carga exatamente no mínimo (com tarifa fixa para haver custo)
    m2 = base(min_weight=2.0, max_weight=20.0, fixed_cost=7.0)
    r = OPT.optimize(2.0, m2)
    assert r is not None and r.num_packages == 1 and r.total_cost == 7.0


def test_large_load():
    m = base(min_weight=1.0, max_weight=20.0, max_packages=50,
             fixed_cost=5.0, cost_per_kg=1.0)
    r = OPT.optimize(500.0, m)
    assert r is not None and r.num_packages == 25  # 25 x 20kg
    assert math.isclose(sum(r.weights), 500.0, abs_tol=1e-6)
    # 25*(5 + 20*1) = 625
    assert r.total_cost == 625.0


def test_invalid_inputs():
    m = base()
    assert OPT.optimize(0.0, m) is None
    assert OPT.optimize(-5.0, m) is None
    assert OPT.optimize(float("nan"), m) is None
    assert OPT.optimize(float("inf"), m) is None
    with pytest.raises(ValueError):
        SweetSpotOptimizer(weight_step=0)


def test_marginal_costs_and_curve():
    # Fixo 10, sem variável: custo por pacote sempre 10 => curva plana
    m = base(fixed_cost=10.0, max_weight=5.0, max_packages=10)
    r = OPT.optimize(10.0, m)
    assert r is not None and r.num_packages == 2  # 2x5 (mín. nº pacotes)
    assert r.total_cost == 20.0
    # 2 pacotes ótimos: curva só tem n=2 (3 pacotes não cabem? 3*1=3<=10 ok)
    assert [n for n, _, _ in r.curve] == [2, 3, 4, 5, 6, 7, 8, 9, 10]
    # marginal_next: custo de adicionar 1 pacote = +10
    assert r.marginal_next == 10.0
    # remover 1 pacote é impossível (2 -> 1 não cobre 10kg c/ max 5kg)
    assert r.marginal_prev is None


def test_dp_tables_are_inspectable():
    m = base(fixed_cost=5.0, cost_per_kg=1.0)
    r = OPT.optimize(5.0, m)
    assert r is not None
    assert r.step == 0.1
    assert len(r.dp_table) >= r.num_packages + 1
    assert r.dp_table[0][0] == 0.0
    # choice reconstrói a solução
    s, total = int(round(5.0 / r.step)), 0.0
    for i in range(r.num_packages, 0, -1):
        k = r.choice_table[i][s]
        total += k * r.step
        s -= k
    assert s == 0 and math.isclose(total, 5.0, abs_tol=1e-6)

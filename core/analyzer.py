"""Análise de envio em UM pacote por método.

Dado um peso W e (opcionalmente) dimensões L×A×P em cm, devolve para cada
método: viabilidade, peso faturável, custo total, R$/kg, prazo médio e
sweet spot (peso em que C(w)/w é mínimo dentro da faixa viável).

Também gera:
- curva de sweet spot por método (w, C(w)/w);
- faixas de dominância (qual método é mais barato em cada peso);
- comparativo do peso atual (para gráfico de barras).
"""
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .models import ShippingMethod


@dataclass
class SingleResult:
    method: ShippingMethod
    weight: float
    billable_weight: float
    volume_weight: float
    total_cost: Optional[float]
    cost_per_kg: Optional[float]
    viable: bool
    reason: str = ""
    sweet_weight: Optional[float] = None
    sweet_cost_per_kg: Optional[float] = None
    delivery_days_avg: float = 0.0
    effective_cost: Optional[float] = None
    effective_cost_per_kg: Optional[float] = None
    time_factor: float = 1.0


def _volume_weight(dims, ratio: float) -> float:
    if dims is None or ratio <= 0:
        return 0.0
    L, A, P = dims
    if L <= 0 or A <= 0 or P <= 0:
        return 0.0
    return (L * A * P) / ratio


def _check_dims(method: ShippingMethod, dims) -> bool:
    if dims is None:
        return True
    L, A, P = dims
    if method.max_dimension_cm and max(L, A, P) > method.max_dimension_cm:
        return False
    if method.max_sum_dimensions_cm and (L + A + P) > method.max_sum_dimensions_cm:
        return False
    return True


def analyze(methods, weight, dims=None):
    out = []
    for m in methods:
        vol = _volume_weight(dims, m.volume_ratio)
        billable = max(weight, vol)
        dd_min = getattr(m, "delivery_days_min", 0) or 0
        dd_max = getattr(m, "delivery_days_max", 0) or 0
        dd_avg = (dd_min + dd_max) / 2.0
        tf = max(0.01, m.time_factor)

        reason = ""
        if not _check_dims(m, dims):
            reason = "Dimensões excedem o limite do método"
        elif weight > m.max_total_weight + 1e-9:
            reason = f"Excede o total do método ({m.max_total_weight:g} kg)"
        elif billable < m.min_weight - 1e-9:
            reason = f"Faturável abaixo do mínimo ({m.min_weight:g} kg)"
        elif billable > m.max_weight + 1e-9:
            reason = f"Faturável acima do máximo ({m.max_weight:g} kg)"

        if reason:
            out.append(SingleResult(m, weight, billable, vol, None, None,
                                    False, reason, delivery_days_avg=dd_avg,
                                    time_factor=tf))
            continue

        cost = m.package_cost(billable)
        if cost is None:
            out.append(SingleResult(m, weight, billable, vol, None, None,
                                    False, "Peso inválido na tarifa",
                                    delivery_days_avg=dd_avg, time_factor=tf))
            continue

        cpk = cost / weight if weight > 0 else None
        eff = cost * tf
        eff_pk = cpk * tf if cpk is not None else None
        sw, sc = sweet_spot(m)
        out.append(SingleResult(
            m, weight, billable, vol, cost, cpk, True, "",
            sweet_weight=sw, sweet_cost_per_kg=sc,
            delivery_days_avg=dd_avg,
            effective_cost=eff, effective_cost_per_kg=eff_pk, time_factor=tf))
    return out


def sweet_spot(method: ShippingMethod, step: float = 0.1
               ) -> Tuple[Optional[float], Optional[float]]:
    """Peso w* que minimiza C(w)/w na faixa viável do método."""
    lo = max(method.min_weight, 0.1)
    hi = min(method.max_weight, method.max_total_weight)
    if hi < lo - 1e-9:
        return None, None
    best_w, best_cpk = None, float("inf")
    w = lo
    while w <= hi + 1e-9:
        c = method.package_cost(w)
        if c is not None and w > 0:
            cpk = c / w
            if cpk < best_cpk - 1e-12:
                best_cpk, best_w = cpk, w
        w = round(w + step, 10)
    if best_w is None:
        return None, None
    return best_w, round(best_cpk, 2)


def sweet_spot_curve(method: ShippingMethod, w_min: float, w_max: float,
                     step: float = 0.1
                     ) -> List[Tuple[float, Optional[float]]]:
    """Pontos (w, C(w)/w) ao longo da faixa. None onde inviável."""
    pts, w = [], w_min
    while w <= w_max + 1e-9:
        c = method.package_cost(w)
        pts.append((w, (c / w) if c is not None and w > 0 else None))
        w = round(w + step, 10)
    return pts


def cost_curve(method: ShippingMethod, w_min: float, w_max: float,
               step: float = 0.1) -> List[Tuple[float, Optional[float]]]:
    """Pontos (w, C(w)) ao longo da faixa. None onde inviável."""
    pts, w = [], w_min
    while w <= w_max + 1e-9:
        c = method.package_cost(w)
        pts.append((w, c))
        w = round(w + step, 10)
    return pts


def dominance_bands(methods: List[ShippingMethod], w_min: float, w_max: float,
                    step: float = 0.2,
                    dims: Optional[Tuple[float, float, float]] = None,
                    by: str = "cost_per_kg"
                    ) -> List[Tuple[float, float, Optional[str]]]:
    """Faixas (w_lo, w_hi, método_vencedor) contíguas por peso."""
    winner_at: Dict[float, Optional[str]] = {}
    w = w_min
    while w <= w_max + 1e-9:
        best_m, best_v = None, float("inf")
        for m in methods:
            r = analyze([m], w, dims)[0]
            if not r.viable:
                continue
            v = r.total_cost if by == "total_cost" else r.cost_per_kg
            if v is None:
                continue
            if v < best_v - 1e-12:
                best_v, best_m = v, m
        winner_at[w] = best_m.name if best_m else None
        w = round(w + step, 10)

    bands: List[Tuple[float, float, Optional[str]]] = []
    if not winner_at:
        return bands
    keys = sorted(winner_at)
    cur_lo, cur_w = keys[0], winner_at[keys[0]]
    for i in range(1, len(keys)):
        if winner_at[keys[i]] != cur_w:
            bands.append((cur_lo, keys[i], cur_w))
            cur_lo, cur_w = keys[i], winner_at[keys[i]]
    bands.append((cur_lo, keys[-1], cur_w))
    return bands
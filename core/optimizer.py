"""Otimizador por Programação Dinâmica (PD) — versão didática.

=====================================================================
 MODELAGEM MATHÉMICA
=====================================================================
Problema: dividir uma carga de peso total W em n pacotes com pesos w_i
tal que soma(w_i) = W, minimizando o custo total  sum_i C(w_i),
sujeito a:
    w_min <= w_i <= w_max        (limites por pacote)
    1 <= n <= N_max              (limite de pacotes)
    W <= W_max_total             (limite do método)
    C(w) = custo de um pacote (função ARBITRÁRIA, não necessariamente
           linear: pode ter faixas, fixas, seguros, etc.)

Como W é contínuo, discretizamos o peso em passos de Δ (weight_step):
    S = W / Δ  (número de passos do peso total)
    k = w / Δ  (número de passos de um pacote)

---------------------------------------------------------------------
 PESO VOLUMÉTRICO (opção "volume")
---------------------------------------------------------------------
Se o método tiver volume_ratio > 0 e o chamador informar dims_cm
(L, A, P em cm), o custo de CADA pacote passa a ser calculado sobre o
peso FATURÁVEL:

    billable(k) = max(k·Δ, L·A·P / volume_ratio)

que é a regra que as transportadoras realmente usam. A PD continua
sobre o PESO REAL (soma dos k·Δ = S), mas consulta C(billable(k)).
Se volume_ratio == 0 ou dims_cm == None, comporta-se como antes.

---------------------------------------------------------------------
 SUBPROBLEMAS
---------------------------------------------------------------------
dp[i][s] = custo MÍNIMO para transportar exatamente s passos de peso
           REAL usando exatamente i pacotes.

---------------------------------------------------------------------
 CASO-BASE
---------------------------------------------------------------------
dp[0][0] = 0
dp[0][s] = +inf     (s > 0)

---------------------------------------------------------------------
 RELAÇÃO DE RECORRÊNCIA
---------------------------------------------------------------------
dp[i][s] = min over k de ( dp[i-1][s-k] + C(billable(k)) )
    onde k ∈ [k_min, k_max] (limites de peso REAL por pacote em passos),
    s >= k, e C(billable(k)) != None.

---------------------------------------------------------------------
 ORDEM DE PREENCHIMENTO
---------------------------------------------------------------------
Crescente em i (1..N_max) e, para cada i, crescente em s (0..S).

---------------------------------------------------------------------
 RECONSTRUÇÃO DA SOLUÇÃO
---------------------------------------------------------------------
choice[i][s] guarda o k que atingiu o mínimo. Retrocedemos a partir de
i* = argmin_i dp[i][S]: peso_i = k·Δ; s -= k; i -= 1 até i=0.

---------------------------------------------------------------------
 COMPLEXIDADE
---------------------------------------------------------------------
Tempo:  O(N_max · S · K)
Espaço: O(N_max · S)
"""
import math
from typing import List, Optional, Tuple

from .models import OptimizationResult, ShippingMethod

INF = float("inf")


class SweetSpotOptimizer:
    """Encontra a divisão ótima da carga por Programação Dinâmica."""

    def __init__(self, weight_step: float = 0.1):
        if weight_step <= 0:
            raise ValueError("weight_step deve ser > 0")
        self.weight_step = weight_step

    def optimize(self, total_weight: float,
                 method: ShippingMethod,
                 dims_cm: Optional[Tuple[float, float, float]] = None,
                 ) -> Optional[OptimizationResult]:
        """Retorna o resultado ótimo ou None se inviável.

        Se `dims_cm` for informado e `method.volume_ratio > 0`, o custo de
        cada pacote é calculado sobre o peso faturável:
            max(peso_real_do_pacote, (L·A·P) / volume_ratio)
        Caso contrário, comporta-se exatamente como antes (só peso real).
        """
        # ---------------- VALIDAÇÕES DE ENTRADA ----------------
        if not math.isfinite(total_weight) or total_weight <= 0:
            return None
        if total_weight > method.max_total_weight + 1e-9:
            return None  # carga excede o peso máximo do método

        # ---------------- PESO VOLUMÉTRICO (Opção 2) ----------------
        vol_weight = 0.0
        if dims_cm is not None and method.volume_ratio > 0:
            L, W, H = dims_cm
            if L > 0 and W > 0 and H > 0:
                # Limites físicos da embalagem (do método)
                if method.max_dimension_cm and max(L, W, H) > method.max_dimension_cm:
                    return None
                if (method.max_sum_dimensions_cm
                        and (L + W + H) > method.max_sum_dimensions_cm):
                    return None
                vol_weight = (L * W * H) / method.volume_ratio
                # Billable mínimo já estoura o limite do método?
                if vol_weight > method.max_weight + 1e-9:
                    return None

        step = self.weight_step
        S = int(round(total_weight / step))          # passos do total
        if S < 1 or abs(S * step - total_weight) > 1e-6:
            return None  # peso não representável na discretização

        # ---------------- LIMITES POR PACOTE (passos de peso REAL) ----------------
        k_min_real = max(1, int(math.ceil(method.min_weight / step - 1e-9)))
        k_max_real = int(math.floor(method.max_weight / step + 1e-9))

        # Se o volume já garante o mínimo faturável, o peso REAL pode ser
        # bem pequeno (billable = vol_weight >= min_weight).
        if vol_weight >= method.min_weight - 1e-9:
            k_min = 1
        else:
            k_min = k_min_real
        k_max = k_max_real

        if k_max < k_min:
            return None  # nenhum tamanho de pacote válido

        # Teto de pacotes: nem mais pacotes que passos disponíveis
        max_n = min(method.max_packages, S // max(k_min, 1))
        if max_n < 1:
            return None

        # ---------------- TABELA DE CUSTOS (Opção 2 aplicada aqui) ----------------
        def _eff_w(k: int) -> float:
            """Peso faturável do pacote = max(real, volumétrico)."""
            return max(k * step, vol_weight)

        # Única mudança de cálculo: package_cost passa a receber o
        # peso FATURÁVEL em vez do peso real. A PD em si não muda.
        costs = {k: method.package_cost(_eff_w(k))
                 for k in range(k_min, k_max + 1)}

        # ---------------- TABELAS DE ESTADO ----------------
        dp = [[INF] * (S + 1) for _ in range(max_n + 1)]
        choice = [[0] * (S + 1) for _ in range(max_n + 1)]
        dp[0][0] = 0.0

        # ---------------- PREENCHIMENTO (ordem crescente) ----------------
        for i in range(1, max_n + 1):            # nº de pacotes
            for s in range(1, S + 1):            # peso REAL alvo em passos
                best = INF
                best_k = 0
                for k in range(k_min, k_max + 1):
                    if s < k:
                        break
                    pkg_cost = costs[k]
                    if pkg_cost is None:
                        continue
                    prev = dp[i - 1][s - k]
                    if prev == INF:
                        continue
                    cand = prev + pkg_cost
                    if cand < best - 1e-12:
                        best = cand
                        best_k = k
                dp[i][s] = best
                choice[i][s] = best_k

        # ---------------- MELHOR n (solução ótima) ----------------
        best_cost, best_n = INF, -1
        for i in range(1, max_n + 1):
            if dp[i][S] < best_cost - 1e-12:
                best_cost, best_n = dp[i][S], i
        if best_n < 0:
            return None

        # ---------------- RECONSTRUÇÃO (pesos REAIS) ----------------
        weights: List[float] = []
        s = S
        for i in range(best_n, 0, -1):
            k = choice[i][s]
            if k <= 0:
                return None
            weights.append(round(k * step, 10))
            s -= k

        # ---------------- CURVA (custo por nº de pacotes) ----------------
        curve = []
        for i in range(1, max_n + 1):
            c = dp[i][S]
            if c < INF:
                curve.append((i, total_weight / i, money2(c)))

        def cost_at(n: int) -> Optional[float]:
            for nn, _, cc in curve:
                if nn == n:
                    return cc
            return None

        c_next = cost_at(best_n + 1)
        c_prev = cost_at(best_n - 1)
        marginal_next = money2(c_next - best_cost) if c_next is not None else None
        marginal_prev = money2(best_cost - c_prev) if c_prev is not None else None

        return OptimizationResult(
            method=method,
            total_weight=total_weight,
            num_packages=best_n,
            weights=weights,
            total_cost=money2(best_cost),
            cost_per_kg=money2(best_cost / total_weight),
            cost_per_package=money2(best_cost / best_n),
            marginal_next=marginal_next,
            marginal_prev=marginal_prev,
            curve=curve,
            dp_table=dp,
            choice_table=choice,
            step=step,
        )


def money2(v: float) -> float:
    return round(v + 0.0, 2)
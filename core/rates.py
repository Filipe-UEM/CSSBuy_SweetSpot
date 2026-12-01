import time
import requests
from typing import Dict, Optional

# Cache simples em memória (evita bater na API a cada cálculo)
_cache = {}
CACHE_TTL = 600  # 10 minutos


def get_rates(base: str = "BRL") -> Optional[Dict[str, float]]:
    """Retorna {moeda: taxa} com base em BRL, usando AwesomeAPI (sem chave)."""
    now = time.time()
    if "data" in _cache and now - _cache["ts"] < CACHE_TTL:
        return _cache["data"]

    # Pares que interessam: dólar e yuan contra real
    pairs = "USD-BRL,CNY-BRL"
    try:
        r = requests.get(
            f"https://economia.awesomeapi.com.br/last/{pairs}",
            timeout=10,
        )
        r.raise_for_status()
        raw = r.json()
        rates = {"BRL": 1.0}
        for key, item in raw.items():
            code = item["code"]          # "USD" ou "CNY"
            rates[code] = float(item["bid"])  # bid = compra
        _cache.update(ts=now, data=rates)
        return rates
    except (requests.RequestException, ValueError, KeyError):
        return None


def convert(amount: float, from_cur: str, to_cur: str,
            rates: Dict[str, float]) -> Optional[float]:
    """Converte um valor entre duas moedas usando as taxas base BRL."""
    if from_cur not in rates or to_cur not in rates:
        return None
    # Converte para BRL e depois para a moeda de destino
    in_brl = amount * rates[from_cur]
    return in_brl / rates[to_cur]
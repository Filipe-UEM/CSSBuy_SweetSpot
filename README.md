# CSSBuy Shipping Sweet Spot Optimizer

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-Qt%206-41CD52?logo=qt&logoColor=white)](https://pypi.org/project/PySide6/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-%23FF6F00?logo=matplotlib&logoColor=white)](https://matplotlib.org/)
[![Licença MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-2ea44f)](LICENSE)

Aplicação desktop que responde a uma pergunta simples: **para um pacote de X kg, qual método de envio sai mais barato?**

Em vez de garimpar uma tabela de tarifas, você informa peso (e, opcionalmente, dimensões) e o app ranqueia todos os métodos viáveis, já considerando:

- **custo real** — taxa fixa, tarifa por kg, faixas de peso, seguro, taxas extras;
- **peso volumétrico** — métodos "Volume" cobram o maior entre real e `L×A×P / ratio`;
- **limite de dimensões** — se o pacote não cabe, o método é descartado;
- **fator de tempo** — métodos lentos (ex.: Sea Mail) têm o custo efetivo multiplicado;
- **cotações ao vivo** — USD/BRL e CNY/BRL no topo da janela (AwesomeAPI, sem chave).

![Interface do app](sweetspot.png)

## Funcionalidades

### Análise

- Ranqueamento por **custo efetivo/kg** (custo × fator de tempo).
- Sweet spot por método: peso em que `R$/kg` é mínimo.
- Detecção automática de inviabilidade (peso faturável fora da faixa, dimensões excedidas, volume que estoura o limite do método).
- Comparação visual imediata entre métodos no peso informado.

### Visualização (aba **Gráficos**, 2×2)

1. **Custo × peso** — curva de cada método, ★ no sweet spot de R$/kg.
2. **Custo efetivo × peso** — o mesmo já com `time_factor` aplicado.
3. **Faixas de dominância** — em qual intervalo de peso cada método vence.
4. **Ranking horizontal** — R$/kg no peso atual, viáveis em verde, inviáveis em cinza com o motivo.

### Cadastro de métodos

- CRUD completo pela interface (ou editando `methods.json`).
- Campos: moeda, peso mín/máx por pacote, total, taxa fixa, tarifa por kg, faixas de peso, seguro por kg, limite de pacotes, granularidade, **volume_ratio**, **limites de dimensão**, **prazo (dias)**, **fator de tempo**.
- Persistência automática em `methods.json`.

### Extras

- Banner superior com **cotação ao vivo** (AwesomeAPI) e _live dot_ pulsante.
- Tema escuro, fonte serifada (PT Serif) na análise textual.
- Mensagens de erro claras; nada quebra com entrada inválida.

## Stack

| Tecnologia         | Papel                                               |
| ------------------ | --------------------------------------------------- |
| **Python 3.10+**   | Linguagem (math, dataclasses, tipagem)              |
| **PySide6 (Qt 6)** | Interface nativa, multiplataforma (Windows / Linux) |
| **Matplotlib**     | 4 gráficos embutidos no Qt                          |
| **Requests**       | Cotações AwesomeAPI (USD/BRL, CNY/BRL)              |
| **PyInstaller**    | Executável `.exe` (Windows) e binário Linux         |
| **pytest**         | Testes automatizados                                |

## Instalação

```bash
git clone https://github.com/SEU-USUARIO/EnvioEficiente.git
cd EnvioEficiente
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
python main.py
```

> A fonte **PT Serif** é opcional. Se quiser usá-la na análise textual, baixe em [fonts.google.com/specimen/PT+Serif](https://fonts.google.com/specimen/PT+Serif) e coloque `PTSerif-Regular.ttf` em `assets/`. Sem ela, o app usa a serifada padrão do sistema.

## Como usar

1. Abra a aba **Métodos de Envio** e ajuste/cadastre os transportadores. Os métodos já vêm pré-preenchidos com os dados do CSSBUY.
2. Na aba **Otimizar**, digite o peso do pacote (ex.: `15.0`). Se quiser, informe as dimensões `L×A×P` em cm — métodos "Volume" passam a cobrar `max(real, L·A·P/ratio)`.
3. Clique em **Analisar**.
4. Leia o **ranking** na tabela e a **análise textual** (vencedor, sweet spot do vencedor, ranking completo, inviáveis com motivo).
5. Abra a aba **Gráficos** para ver os 4 painéis e comparar curvas/faixas.

### Interpretando o resultado

- **Custo** é o valor que a transportadora cobra pelo peso faturável.
- **Custo efetivo** = `custo × time_factor`. É o que o app usa para rankear.
  - `time_factor = 1.0` → método rápido (EMS, expresso).
  - `time_factor = 6.0` → método lento (Sea Mail), pois leva ~6× mais tempo.
- **Sweet spot** de um método é o peso em que `R$/kg` é mínimo — útil para descobrir o "ponto ideal" de cada transportadora independentemente do peso que você está analisando.

## Modelo de cálculo

Para cada método configurado:

```
peso_volumétrico = (L × A × P) / volume_ratio     # 0 se ratio = 0 ou sem dims
peso_faturável   = max(peso_real, peso_volumétrico)
custo            = package_cost(peso_faturável)
custo_efetivo    = custo × time_factor
```

`package_cost(w)` avalia, nesta ordem:

1. rejeita se `w ∉ [min_weight, max_weight]` (após arredondamento para cima na granularidade configurada);
2. aplica `fixed_cost + cost_per_kg × w`;
3. se houver faixas, usa a primeira cuja `max_weight ≥ w` (preço fechado se `absolute=True`, senão soma ao base);
4. soma `extra_fees + insurance_per_kg × w`;
5. arredonda com `ROUND_HALF_UP` nas casas configuradas.

Um método é **inviável** quando o peso faturável está fora da faixa, as dimensões excedem o limite, ou nenhuma faixa tarifária o cobre. O motivo aparece na coluna "Motivo" da tabela.

> **Sobre a Programação Dinâmica**: o módulo `core/optimizer.py` (DP exata para dividir uma carga em `n` pacotes) **permanece no repositório** como material didático e é coberto pelos testes, mas o fluxo principal do app usa `core/analyzer.py` — que analisa **um pacote por método**, que é o cenário real de envio.

## Parâmetros de um método

| Campo                                         | Significado                                                  |
| --------------------------------------------- | ------------------------------------------------------------ |
| `name`                                        | Nome do método                                               |
| `currency`                                    | Moeda (`USD`, `R$`…)                                         |
| `min_weight` / `max_weight`                   | Faixa de peso aceita **por pacote** (kg)                     |
| `max_total_weight`                            | Limite de carga do método (kg)                               |
| `fixed_cost`                                  | Taxa fixa por pacote                                         |
| `cost_per_kg`                                 | Tarifa variável por kg                                       |
| `extra_fees`                                  | Taxa extra fixa por pacote                                   |
| `insurance_per_kg`                            | Seguro por kg                                                |
| `tiers`                                       | Faixas de peso (absolutas ou adicionais)                     |
| `max_packages`                                | Limite de pacotes (herança da DP)                            |
| `weight_granularity`                          | Arredondamento do peso para cima (ex.: 0.5 kg)               |
| `money_decimals`                              | Casas decimais do valor monetário                            |
| **`volume_ratio`**                            | Divisor `L×A×P / ratio`; 0 = só peso real                    |
| **`max_dimension_cm`**                        | Maior lado permitido (0 = sem limite)                        |
| **`max_sum_dimensions_cm`**                   | Soma `L+A+P` permitida (0 = sem limite)                      |
| **`delivery_days_min` / `delivery_days_max`** | Prazo estimado (dias)                                        |
| **`time_factor`**                             | Multiplicador de custo por tempo (1.0 = neutro, 6.0 = lento) |

## Estrutura

```
EnvioEficiente/
├── assets/
│   └── icon.png
├── core/
│   ├── models.py       # ShippingMethod, WeightTier, OptimizationResult
│   ├── analyzer.py     # análise de 1 pacote por método (fluxo principal)
│   ├── optimizer.py    # PD exata (didático, coberto por testes)
│   └── rates.py        # cotações AwesomeAPI (USD/BRL, CNY/BRL)
├── gui/
│   ├── main_window.py  # interface, abas, CRUD, análise, banner
│   └── charts.py       # 4 gráficos (dashboard 2×2)
├── tests/
│   └── test_optimizer.py
├── examples/
│   └── methods.json    # configuração de exemplo
├── build_linux.sh
├── build_windows.bat
├── main.py
├── requirements.txt
├── README.md
└── LICENSE
```

## Testes

```bash
python -m pytest tests/ -q
```

Cobrem: custo linear, faixas absolutas/adicionais, seguro e arredondamentos, limites de peso, nº de pacotes, soluções ótimas conferidas à mão, cargas pequenas/grandes, casos inviáveis, entradas inválidas e reconstrução das tabelas da PD.

## Compilação

### Windows

```bat
build_windows.bat
```

Gera `dist\ShippingOptimizer\ShippingOptimizer.exe`.

### Linux (CachyOS / Arch)

```bash
chmod +x build_linux.sh
./build_linux.sh
```

Gera `dist/ShippingOptimizer/ShippingOptimizer`.

> PyInstaller **não faz cross-compile**: gere o binário no sistema alvo.

## Limitações conhecidas

- Análise é feita para **um pacote** por método. Divisão em múltiplos pacotes fica no módulo legado `core/optimizer.py` (DP).
- Limites dimensionais são checados **por pacote** — não há soma entre pacotes.
- Cotações vêm do cache da AwesomeAPI (~1 min) e são atualizadas a cada 10 min; rede instável mostra aviso no banner sem quebrar o app.
- Binários são específicos por SO (sem cross-build oficial).

## Licença

MIT — veja [LICENSE](LICENSE).

## Contribuição

Issues e PRs são bem-vindos: novas estruturas tarifárias, mais transportadoras, traduções, melhorias de UI ou exemplos de configuração.

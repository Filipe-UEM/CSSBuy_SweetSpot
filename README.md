# Shipping Sweet Spot Optimizer

Aplicação desktop para calcular o **sweet spot** de peso por pacote em
diferentes métodos de envio, minimizando o custo total de transporte de uma
carga com **Programação Dinâmica (PD)** — solução exata, não heurística.

![Ícone](assets/icon.png)

## Objetivo

Encontrar a melhor distribuição de peso entre pacotes (quantidade ideal,
peso por pacote) considerando tarifas fixas, custos por kg, faixas de peso,
seguros, taxas adicionais, limites operacionais e estruturas tarifárias
arbitrárias — de forma genérica, sem regras de um transportador específico.

## Funcionalidades

- Cadastro, edição e remoção de métodos de envio (totalmente configurável).
- Otimização exata por Programação Dinâmica com reconstrução da solução.
- Comparação lado a lado de todos os métodos (custo, pacotes, marginais).
- Gráfico de custo total × peso por pacote, com destaque do ótimo e das
  alternativas próximas (≤ 10% do ótimo).
- Análise textual: custo por kg, por pacote, custo marginal de adicionar /
  remover pacote, economia %, comparação com divisões menores/maiores.
- Aba **Inspecionar PD**: visualização da tabela de estados `dp[i][s]`
  (valor didático para estudar Programação Dinâmica).
- Validação de entrada e mensagens de erro claras; tema claro; interface
  responsiva; persistência dos métodos em `methods.json`.

## Tecnologias (e justificativa)

| Tecnologia | Uso |
|---|---|
| Python 3.10+ | Linguagem: alta produtividade e excelente suporte matemático |
| PySide6 (Qt) | GUI nativa, moderna, multiplataforma (Linux/Windows) |
| Matplotlib | Gráficos embutidos no Qt |
| PyInstaller | Geração de executáveis `.exe` (Windows) e binário Linux |
| pytest | Testes automatizados |

Escolha justificada: Python+Qt equilibra qualidade de UI, manutenção,
portabilidade (o mesmo código roda em CachyOS/Arch e Windows), disponibilidade
de bibliotecas e facilidade de implementar a PD de forma didática.

## Instalação e execução

```bash
git clone https://github.com/SEU-USUARIO/envio-eficiente.git
cd envio-eficiente
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Compilação

### Linux (CachyOS/Arch)
```bash
chmod +x build_linux.sh
./build_linux.sh        # gera dist/ShippingOptimizer/ShippingOptimizer
```

### Windows
```bat
build_windows.bat       # gera dist\ShippingOptimizer\ShippingOptimizer.exe
```

> **Nota:** os binários devem ser gerados no sistema alvo (PyInstaller não
> suporta compilação cruzada oficial). O executável `.exe` deste repositório
> foi gerado em ambiente Windows; para Linux, execute `build_linux.sh`.

## Exemplo de utilização

1. Abra a aba **Métodos de Envio** e cadastre/edite os transportadores
   (pesos mín/máx, tarifa fixa, R$/kg, faixas, seguros, limites).
2. Na aba **Otimizar**, digite o **peso total da carga** (ex.: `15.0`) e
   clique em **Calcular ótimo**.
3. Compare os métodos na tabela, leia a análise (economia, marginais,
   alternativas próximas) e observe o gráfico com o ótimo destacado.
4. Para estudar a PD, abra **Inspecionar PD** e inspecione `dp[i][s]`.

### Parâmetros de um método

| Parâmetro | Significado |
|---|---|
| Peso mínimo/máximo por pacote | Limites operacionais de cada pacote |
| Peso máximo total | Limite de carga do método |
| Taxa fixa por pacote | Custo que incide por pacote (independente do peso) |
| Tarifa por kg | Custo variável proporcional ao peso |
| Faixas de peso | Preço por faixa (absoluto ou adicional ao base) |
| Taxas adicionais | Valor fixo somado a cada pacote |
| Seguro por kg | Custo variável especial por quilo |
| Granularidade do peso | Arredondamento do peso para cima (ex.: 0.5 kg) |
| Casas decimais | Arredondamento do valor monetário (ROUND_HALF_UP) |
| Limite de pacotes | Máximo de pacotes por envio |

## Modelagem matemática (PD)

**Problema:** dado peso total `W`, escolher `n` pacotes `w_i` com
`Σ w_i = W`, `w_min ≤ w_i ≤ w_max`, `1 ≤ n ≤ N_max`, minimizando `Σ C(w_i)`,
onde `C(w)` é a função de custo de um pacote — **arbitrária** (não convexa:
faixas tarifárias quebram a convexidade, por isso busca gulosa/binária não
garantiria ótimo).

Discretização: `Δ = 0.1 kg`, `S = W/Δ` passos.

- **Subproblema:** `dp[i][s]` = custo mínimo de transportar `s` passos com
  exatamente `i` pacotes.
- **Caso-base:** `dp[0][0] = 0`; `dp[0][s>0] = +∞`.
- **Recorrência:** `dp[i][s] = min_k ( dp[i-1][s-k] + C(k·Δ) )`,
  para `k ∈ [k_min, k_max]` (limites por pacote em passos).
- **Ordem de preenchimento:** crescente em `i` e `s` (subproblemas menores
  já resolvidos — optimalidade de Bellman).
- **Reconstrução:** tabela `choice[i][s]` guarda o `k` ótimo; retrocedendo
  de `i* = argmin dp[i][S]` até `i = 0`, obtém-se o peso de cada pacote.
- **Complexidade:** tempo `O(N_max · S · K)`, espaço `O(N_max · S)`.

Custo total ótimo = `min_i dp[i][S]`; a curva `dp[i][S]` para todo `i`
alimenta o gráfico, os custos marginais e as comparações.

## Estrutura do projeto

```
├── assets/icon.png          # Ícone da aplicação
├── core/
│   ├── models.py            # Métodos de envio, tarifas e resultados
│   └── optimizer.py         # PD documentada (didática)
├── gui/
│   ├── main_window.py       # Interface principal (abas, CRUD, análise)
│   └── charts.py            # Gráfico custo × peso por pacote
├── tests/test_optimizer.py  # 16 testes com soluções conferidas à mão
├── examples/methods.json    # Exemplo de configuração de métodos
├── build_linux.sh           # Build para Linux
├── build_windows.bat        # Build para Windows
├── requirements.txt
├── main.py                  # Ponto de entrada
├── README.md · LICENSE · .gitignore
```

## Testes

```bash
python -m pytest tests/ -q    # 16 testes: tarifas, limites, ótimo, inviáveis...
```

Cobrem: custo linear, faixas absolutas/adicionais, seguro e arredondamentos,
limites de peso, nº de pacotes, soluções ótimas conferidas manualmente,
cargas pequenas/grandes, casos inviáveis, entradas inválidas e reconstrução
das tabelas da PD.

## Limitações conhecidas

- Solução exata dentro da discretização `Δ = 0.1 kg` (passo ajustável no
  construtor do `SweetSpotOptimizer`); passos menores aumentam precisão e
  tempo `O(S)`.
- Faixas tarifárias usam o primeiro limite que contém o peso (regra
  configurável por método).
- Binários devem ser compilados por sistema operacional (sem cross-build).

## Licença

MIT — veja [LICENSE](LICENSE).

## Contribuição

Abra uma issue ou pull request: novas estruturas tarifárias, melhorias de
interface ou exemplos de métodos de envio são bem-vindos.

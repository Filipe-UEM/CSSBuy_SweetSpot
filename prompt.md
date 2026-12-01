# Projeto: Shipping Sweet Spot Optimizer

Quero que você desenvolva um software completo para calcular o _sweet spot_ de peso por pacote em diferentes métodos de envio, considerando custos, limites operacionais e otimização do custo total de transporte.

## 1. Objetivo do software

Desenvolva uma aplicação desktop que permita identificar a melhor distribuição de peso entre pacotes para minimizar o custo total de envio de uma determinada carga.

O objetivo é encontrar o _sweet spot_: a quantidade de quilogramas por pacote que oferece o melhor custo-benefício, considerando tarifas, limites de peso, taxas fixas, custos por quilograma, faixas tarifárias e outras particularidades do método de envio.

A aplicação deve ser suficientemente genérica para permitir o cadastro e a utilização de diferentes métodos de envio, sem depender de regras específicas de um único transportador.

## 2. Modelagem matemática e otimização

Antes de implementar a interface, analise o problema matemático e proponha um modelo de otimização adequado.

Considere, no mínimo:

- Peso total da carga a ser enviada.
- Peso mínimo e máximo permitido por pacote.
- Peso máximo permitido por método de envio.
- Tarifas fixas por pacote.
- Tarifas variáveis por quilograma.
- Faixas de peso com preços diferentes.
- Custos adicionais, como taxas fixas, seguros ou tarifas especiais.
- Possibilidade de divisão da carga em múltiplos pacotes.
- Restrições de peso e quantidade de pacotes.
- Possibilidade de diferentes estruturas tarifárias entre métodos de envio.

O modelo deve ser capaz de calcular:

1. O custo total para enviar uma carga.
2. O número ideal de pacotes.
3. O peso recomendado por pacote.
4. O custo médio por quilograma.
5. O custo médio por pacote.
6. O custo marginal de adicionar ou remover um pacote.
7. A economia obtida em relação a outras estratégias de divisão.
8. O ponto em que aumentar o peso do pacote deixa de ser economicamente vantajoso.

Não presuma que o método de envio possui uma tarifa linear. Considere também tarifas por faixa de peso, tarifas progressivas, tarifas fixas por pacote e outros modelos configuráveis.

Se necessário, utilize programação dinâmica, programação inteira, otimização matemática ou algoritmos de busca apropriados.

**Importante:** o problema deve ser resolvido matematicamente, e não apenas por meio de heurísticas arbitrárias. Caso utilize heurísticas, justifique sua utilização e explique suas limitações.

## 3. Generalização dos métodos de envio

Implemente uma estrutura configurável para cadastrar diferentes métodos de envio.

Cada método deve permitir definir suas próprias variáveis, restrições e estrutura tarifária.

Exemplos de variáveis configuráveis:

- Nome do método de envio.
- Peso mínimo por pacote.
- Peso máximo por pacote.
- Peso máximo total permitido.
- Unidade monetária.
- Taxa fixa por pacote.
- Tarifa por quilograma.
- Tabela de tarifas por faixa de peso.
- Taxas adicionais.
- Regras de arredondamento de peso.
- Regras de arredondamento de valores monetários.
- Limite de quantidade de pacotes.
- Outros parâmetros específicos do transportador.

Não hardcode regras específicas de um transportador no algoritmo principal.

O sistema deve possuir uma arquitetura extensível que permita adicionar novos métodos de envio futuramente.

## 4. Interface gráfica

Desenvolva uma aplicação desktop com interface gráfica moderna, intuitiva e funcional.

Requisitos:

- Tema claro como padrão.
- Interface organizada e agradável visualmente.
- Ícone personalizado utilizando o arquivo de ícone já existente na pasta do projeto.
- Formulários para entrada dos parâmetros.
- Interface para cadastrar, editar e remover métodos de envio.
- Interface para inserir o peso total da carga.
- Visualização dos resultados de otimização.
- Comparação entre diferentes métodos de envio.
- Exibição de gráficos para visualizar a relação entre peso por pacote e custo total.
- Destaque visual para a solução ótima.
- Exibição das alternativas próximas ao ótimo.
- Validação dos dados de entrada.
- Mensagens de erro claras.
- Interface responsiva ao redimensionamento da janela.

A interface deve ser utilizável, e não apenas uma demonstração visual.

## 5. Comparação e análise dos resultados

Além de apresentar a solução ótima, o software deve permitir compreender por que ela foi escolhida.

Exiba, sempre que aplicável:

- Peso total enviado.
- Número de pacotes.
- Peso médio por pacote.
- Custo total.
- Custo por quilograma.
- Custo por pacote.
- Economia percentual.
- Comparação com pacotes menores.
- Comparação com pacotes maiores.
- Gráfico de custo total em função do peso por pacote.

Quando houver diferentes métodos de envio cadastrados, permita comparar suas soluções lado a lado.

## 6. Requisitos técnicos

A escolha da linguagem e do framework é livre.

Selecione a tecnologia que melhor equilibre:

- Qualidade da interface gráfica.
- Facilidade de manutenção.
- Desempenho.
- Portabilidade.
- Facilidade de compilação.
- Disponibilidade de bibliotecas.
- Facilidade de implementação matemática.
- Facilidade de distribuição do software.

Considere que o ambiente de desenvolvimento é Linux, especificamente CachyOS/Arch Linux, mas o programa também deve ser distribuível para Windows.

Não escolha uma tecnologia apenas por familiaridade. Justifique brevemente a escolha.

## 7. Compilação e distribuição

O projeto deve possuir scripts de compilação e instruções de execução.

Entregue:

- Um executável `.exe` para Windows.
- Um executável ou script de execução `.sh` para Linux.
- Um script de compilação para Linux.
- Um script de compilação para Windows, quando aplicável.
- Instruções para gerar os binários em cada sistema operacional.
- Ícone integrado à aplicação.
- Estrutura organizada de diretórios.
- Dependências documentadas.
- Configurações necessárias para compilação.

**Atenção:** se a compilação cruzada não for confiável ou não estiver disponível no ambiente, não simule nem invente um executável. Nesse caso, deixe a configuração preparada e documente exatamente como gerar o binário no sistema correspondente.

## 8. README e documentação

Crie um `README.md` completo em português contendo:

- Nome e descrição do projeto.
- Objetivo.
- Principais funcionalidades.
- Capturas de tela, se disponíveis.
- Requisitos de instalação.
- Instruções de compilação.
- Instruções de execução.
- Exemplos de utilização.
- Explicação dos parâmetros.
- Explicação da modelagem matemática.
- Exemplos de métodos de envio.
- Estrutura do projeto.
- Tecnologias utilizadas.
- Limitações conhecidas.
- Licença.
- Contribuição.

Crie também um arquivo `LICENSE` apropriado para publicação no GitHub.

Escolha uma licença permissiva adequada, preferencialmente MIT, salvo se houver algum motivo técnico ou jurídico para escolher outra.

## 9. Organização do repositório

Organize o projeto para publicação no GitHub.

Inclua, conforme aplicável:

- Código-fonte.
- Scripts de compilação.
- Arquivos de configuração.
- Ícone.
- README.
- LICENSE.
- `.gitignore`.
- Testes automatizados.
- Exemplos de configuração.
- Arquivos necessários para reproduzir a compilação.

Não inclua binários desnecessários, arquivos temporários, caches ou artefatos de build no repositório.

## 10. Aprendizado de Programação Dinâmica

Estou estudando Programação Dinâmica (PD), portanto, quero que o projeto também tenha valor didático.

Se a Programação Dinâmica for apropriada para resolver o problema, implemente uma solução baseada nela.

Nesse caso:

- Identifique claramente os subproblemas.
- Defina a relação de recorrência.
- Explique os casos-base.
- Explique a estrutura da tabela de estados.
- Explique a ordem de preenchimento.
- Explique como reconstruir a solução ótima.
- Analise a complexidade temporal e espacial.
- Documente o algoritmo no código.
- Inclua comentários explicativos nos trechos relevantes.

Caso PD não seja a melhor abordagem para alguma parte do problema, explique o motivo e utilize o algoritmo mais adequado.

Se possível, disponibilize uma opção para visualizar ou inspecionar os estados calculados pelo algoritmo, facilitando o aprendizado.

## 11. Testes e validação

Implemente testes automatizados para verificar:

- Correção do cálculo de tarifas.
- Respeito aos limites de peso.
- Correção do número de pacotes.
- Correção da solução ótima.
- Tratamento de cargas pequenas.
- Tratamento de cargas grandes.
- Tratamento de tarifas por faixa.
- Tratamento de valores inválidos.
- Casos em que não existe solução viável.

Utilize exemplos cuja solução ótima possa ser calculada manualmente para validar o algoritmo.

## 12. Fluxo de trabalho e entrega

Não quero apenas uma explicação de como o software poderia ser desenvolvido. Quero que você efetivamente implemente o projeto no ambiente disponível.

Siga esta ordem:

1. Analise o problema e defina o modelo matemático.
2. Explique brevemente a abordagem escolhida.
3. Defina a arquitetura do software.
4. Implemente o algoritmo de otimização.
5. Implemente os testes.
6. Implemente a interface gráfica.
7. Integre o ícone existente.
8. Configure a compilação e distribuição.
9. Execute os testes.
10. Compile o software no ambiente disponível.
11. Corrija os erros encontrados.
12. Gere o README.md e LICENSE.
13. Prepare o repositório para publicação no GitHub.
14. Apresente os comandos de terminal para criar o repositório remoto, inicializar o Git, adicionar os arquivos, realizar o primeiro commit e enviar o projeto para o GitHub.

Os comandos Git devem ser apresentados em sequência, prontos para copiar e executar.

Não invente resultados de compilação ou testes. Informe claramente o que foi efetivamente executado e o que ainda depende de execução manual.

## 13. Resultado esperado

Ao final, quero receber:

- Projeto completo e funcional.
- Código-fonte organizado.
- Interface gráfica funcional.
- Algoritmo de otimização implementado.
- Testes automatizados.
- Executável Linux ou script de execução.
- Executável Windows, caso seja possível gerá-lo no ambiente.
- Scripts de compilação.
- README.md.
- LICENSE.
- `.gitignore`.
- Comandos para publicação no GitHub.
- Explicação matemática do algoritmo.
- Exemplos de utilização.

Priorize a correção matemática, a qualidade do software, a usabilidade e a facilidade de manutenção.

Se alguma decisão importante estiver ambígua, identifique a ambiguidade e adote uma solução tecnicamente fundamentada, documentando a decisão.

# Recordes de calor nos municípios do Brasil, 1970 a 2050

Quantos recordes de temperatura cada município brasileiro bateu desde 1970, quanto um clima estável daria, como evoluíram mês a mês a média das máximas e a máxima absoluta, e o que 12 modelos climáticos projetam até 2050.

- Painel: https://leorossatto-creator.github.io/recordes_calor/
- DOI: [10.5281/zenodo.25667172](https://doi.org/10.5281/zenodo.25667172)

Autor: Leonardo Rossatto Queiroz, doutor em Ciência do Sistema Terrestre (INPE), ORCID [0000-0003-4639-8344](https://orcid.org/0000-0003-4639-8344).

Versão 1.0, de 26 de dezembro de 2026.

## Resultados principais

| Medida | Observado | Num clima estável |
|---|---|---|
| Municípios cujo dia mais quente desde 1970 veio em 2016–2025 | 64% | 18% |
| Recordes mensais de calor em 2016–2025, em relação ao esperado | 3,7 vezes | 0,4 a 2,0 vezes em 95% dos sorteios |
| O mesmo, em 108 estações do INMET, em 2015–2024 | 3,9 vezes | 1 vez |

A média das máximas subiu 0,8 °C entre 1970–89 e 2006–25. Setembro subiu 1,7 °C. Só 2020 guarda o dia mais quente de 1.143 municípios, mais do que os 995 esperados para uma década inteira.

Para 2016–2025, a mediana dos modelos era de 2,0 vezes o esperado no cenário médio, e uma das 36 simulações empata com o observado. Para 2041–2050, eles projetam 3,2 vezes no cenário leve, 3,3 no médio e 4,4 no grave. Em contagem, são de 5,0 a 6,9 recordes por município em dez anos, contra 8,7 em 2016–2025, porque cada recorde fica mais difícil de bater.

Setembro é o mês com mais recordes de calor em 2016–2025, 6,3 vezes o esperado. Sem 2020, o ano com mais recordes, são 5,5.

**Leia os valores de cada município como estimativas para a área dele.** O painel acompanha bem quando os recordes acontecem no conjunto das estações. A concordância sobre onde eles acontecem é baixa. Sozinhos, esses valores não bastam para escolher municípios prioritários.

## O que há aqui

| Pasta ou arquivo | Conteúdo |
|---|---|
| `index.html`, `uf/` | O painel e as séries mensais de cada estado |
| `dados/` | Nove tabelas. O significado de cada campo está em [`dados/DICIONARIO.md`](dados/DICIONARIO.md) |
| `codigo/` | Programas que baixam as bases, contam os recordes, conferem com estações, calculam as projeções, montam o painel e fazem os testes de robustez |
| `CITATION.cff` | Como citar |

## Método

**Recorde.** Um recorde mensal de calor acontece quando a maior máxima diária de um mês supera a de todos os anos anteriores, desde 1970, no mesmo mês e município. O recorde da média compara a média das máximas do mês. O absoluto compara o dia mais quente do ano. No frio, valem a menor mínima do mês e a do ano.

**Clima estável.** Quando os anos são intercambiáveis, sem tendência e sem memória de um para o outro, o ano de número n tem uma chance em n de superar todos os anteriores. Empate não conta como recorde. O número esperado de recordes cai com o tempo, e por isso a contagem é sempre dividida por ele. A faixa do acaso vem de 2.000 embaralhamentos dos 56 anos, com o país inteiro na mesma ordem em cada sorteio, para manter a semelhança entre municípios vizinhos.

**Base.** Máximas e mínimas diárias do ERA5-Land, média da área de cada município. As máximas são ajustadas por quantis ao nível do BR-DWGD, com dados de 2009 a março de 2024, como no estudo das [noites quentes](https://github.com/leorossatto-creator/noites_quentes).

**Projeções.** Máxima diária de 12 modelos do NEX-GDDP-CMIP6 em três cenários. Os recordes são contados dentro da série de cada modelo, de 1970 a 2050.

## Testes de robustez

Os números estão em [`dados/testes_de_robustez.csv`](dados/testes_de_robustez.csv).

| Teste | Resultado |
|---|---|
| Outras bases | Os 64% são 64,0% sem o ajuste por quantis. No BR-DWGD, até 2023, são 80%, contra 72% no painel. Nas 108 estações, até 2024, são 72%, contra 74% |
| Último dia do mês fora de toda a série | 63,7% |
| Sorteio em blocos de cinco anos | 12 de 2.000 chegam a 3,7 vezes (p = 0,006) |
| Peso pela população e pela área | 71% e 72%. A razão mensal é 3,7 pela população e 4,8 pela área |
| Sem a Amazônia Legal | 63%. A razão mensal é 3,6 por município, 3,5 pela população e 3,8 pela área |
| Sem uma região de cada vez | Razão mensal de 3,4 (sem o Sudeste) a 4,2 (sem o Nordeste) |
| Quando: painel e estações | Correlação de 0,96 de um ano para outro, de 0,93 entre os 12 meses do ano e de 0,92 nos 120 meses seguidos de 2015–2024 |
| Em que escala | Correlação de um ano para outro de 0,56 numa cidade, 0,82 no estado, 0,92 na região e 0,96 no país |
| Onde: painel e estações | Correlação da contagem de recordes de 0,10 entre as 108 cidades (intervalo de 95%: −0,09 a 0,29), −0,41 entre 13 estados (−0,78 a 0,19) e 0,39 entre as cinco regiões (−0,75 a 0,95) |
| Onde, no terço de séries mais homogêneas | Correlação de 0,04 (−0,29 a 0,36) |
| Onde: estações entre si | Correlação de 0,01 nos 65 pares a até 150 km. O intervalo vai de −0,38 a 0,51 na reamostragem por estação e de −0,25 a 0,38 por blocos de 500 km |
| Aquecimento por lugar: painel e estações | Média das máximas: correlação de 0,45, e de 0,74 no terço de séries mais homogêneas. Máxima do mês: 0,26 e 0,45 |
| Ano do dia mais quente: painel e estações | Igual em 33% das cidades. No acaso, seriam 10% |
| Setembro contra o acaso | p = 0,006 em blocos de cinco anos, já corrigido por ser o maior dos 12 meses. Em maio, p = 0,09 |
| Anos dos cinco El Niños mais fortes fora da série | 3,2 vezes |
| Sem os dois anos com mais recordes de cada série | 3,1 vezes no observado, 1,2 na mediana dos modelos e 2,5 na maior das 36 simulações |
| Aquecimento dividido pela variabilidade | Explica de 14% a 17% da diferença entre municípios, contra 26% do aquecimento bruto |
| Margem dos recordes mensais | Mediana de 0,43 °C em 2016–2025. Em 2.000 sorteios, 0,37 °C, com 95% entre 0,27 e 0,47 (p = 0,11) |
| Variabilidade da máxima do mês nas 108 cidades | 1,18 °C nas estações, 1,11 °C no painel, 1,42 °C na mediana dos modelos. O menor deles tem 1,28 °C |
| Modelos com a variabilidade do painel | A razão de 2016–2025 sobe de 2,0 para 2,4 a 2,5, conforme a curva de aquecimento usada |
| Modelos com a variabilidade das estações, nas 108 cidades | A razão de 2015–2024 sobe de 1,9 para 2,1 a 2,2. Nas estações, ela é de 3,9 |

## Limites

- **Onde os recordes acontecem.** A contagem de cada município quase não acompanha a da estação. A maior diferença está no Amazonas: cinco estações dão 1,8 vez o esperado, e o painel, 7,2. Entre estações vizinhas também não aparece concordância, e parte das séries tem indício de quebra em relação às três mais próximas. São 81 das 108 pelo limite de 8,5 do teste SNHT, o valor crítico de 5% para 50 a 55 anos sem memória (8,4 a 8,5 em simulação própria; tabelas em [Khaliq e Ouarda, 2007](https://doi.org/10.1002/joc.1438)), e 52 quando o limite considera o comprimento e a autocorrelação de cada série. Um indício também pode vir do clima local ou de quebras nas vizinhas. Sem séries homogeneizadas, não dá para dizer quanto do desacordo é do painel. Por isso ele não traz ranking.
- **El Niño nos modelos.** Cada simulação tem os seus próprios anos de El Niño, e o NEX-GDDP-CMIP6 não traz a temperatura do mar para achá-los. A retirada dos anos com mais recordes de cada série substitui essa comparação só em parte.
- **Variabilidade dos modelos.** O resultado vale para o NEX-GDDP-CMIP6, que corrige e reduz a escala dos modelos. Os modelos originais não foram testados.
- **Dias retirados.** Nos arquivos municipais do ERA5-Land de 2024 e 2025, o último dia de cada mês tem uma só hora de dados, com máxima e mínima iguais em todos os municípios. Esses 24 dias ficam fora.
- **Início em 1970.** O ERA5-Land dos anos 1960 é quente demais em relação às estações, e 1961 fica 1,4 °C acima da diferença habitual. Incluir esses anos esconderia recordes posteriores.
- **Aquecimento em °C.** Nas estações, a média das máximas subiu 1,2 °C, contra 0,8 °C no painel nos mesmos dias.
- **Frio.** Nas estações, os recordes mensais de frio de 2015–2024 ficaram em 0,8 vez o esperado, e no painel, em 0,5.
- **Escala.** Os valores são médias do município, em geral abaixo do que uma estação marca. A mediana da diferença no recorde absoluto é 0,9 °C.
- **2026.** Entra quando a base municipal do ano for publicada.
- **Municípios sem linha própria na base.** Seis, criados depois da malha dela, usam a série do município de origem. Madre de Deus e Bombinhas usam a do vizinho. Fernando de Noronha fica fora da grade.

## Código

| Programa | Lê | Grava |
|---|---|---|
| `baixar/zenodo.py` | Zenodo | Média municipal diária do ERA5-Land e do BR-DWGD, e as estações do INMET |
| `baixar/pesos.py` | `malha.json` | Pesos entre municípios e a grade dos modelos |
| `baixar/modelos_nasa.py` | NASA NCCS | Máxima diária dos 12 modelos por município |
| `2_base.py` | Saídas do Zenodo | Máxima ajustada e estatísticas de cada mês |
| `3_recordes.py` | `mensal.npz` | Recordes e faixa do acaso |
| `4_conferencia.py` | Base e estações | `dados/conferencia_estacoes.csv` |
| `5_projecoes.py` | Modelos | Recordes projetados |
| `6_painel.py` | Saídas anteriores e `painel/` | `index.html`, `uf/` e sete tabelas |
| `7_testes.py` | Saídas dos programas 2 a 5 e modelos | `dados/testes_de_robustez.csv` |

```
cd codigo
pip install -r requirements.txt
python baixar/zenodo.py PASTA
python baixar/pesos.py PASTA
python baixar/modelos_nasa.py PASTA 14
python 2_base.py PASTA
python 3_recordes.py PASTA
python 4_conferencia.py PASTA ../dados
python 5_projecoes.py PASTA
python 6_painel.py PASTA ..
python 7_testes.py PASTA ../dados
```

Os downloads somam cerca de 2 GB do Zenodo e uma hora na NASA. Os cálculos levam poucos minutos em dois núcleos.

Conferência em 26/12/2026. Os programas 2 a 7 e `pesos.py` foram rodados do início ao fim a partir dos arquivos baixados, e o painel e as tabelas deste repositório são a saída deles. Os dois programas de download foram testados numa pasta nova com uma amostra (16 arquivos de um modelo, quatro anos do ERA5-Land e três blocos da série longa), idêntica à usada no estudo.

## Fontes

| Base | Endereço |
|---|---|
| ERA5-Land por município | Zenodo [10036211](https://doi.org/10.5281/zenodo.10036211) (1950–2022), [10947952](https://doi.org/10.5281/zenodo.10947952) (2023), [15748125](https://doi.org/10.5281/zenodo.15748125) (2024) e [18257037](https://doi.org/10.5281/zenodo.18257037) (2025) |
| BR-DWGD 3.2.3 por município | Zenodo [13906834](https://doi.org/10.5281/zenodo.13906834), a partir de Xavier et al. (2022), [10.1002/joc.7731](https://doi.org/10.1002/joc.7731) |
| Estações convencionais do INMET | Zenodo [17634937](https://doi.org/10.5281/zenodo.17634937) |
| Modelos climáticos | NEX-GDDP-CMIP6, NASA (NCCS THREDDS) |
| População e malha municipal | IBGE, Censo 2022 e malha de 2025, na versão simplificada do painel das noites quentes |

## Versões

**1.0** (26/12/2026). Primeira versão com DOI, [10.5281/zenodo.25667173](https://doi.org/10.5281/zenodo.25667173). Entram setembro por região, o grau de confiança de cada mapa, os intervalos entre lugares, a reamostragem por estação, a retirada dos anos com mais recordes e os modelos com a variabilidade das estações. A 0.3 dava 81 séries com quebra, sem dizer que o número cai para 52 quando o limite considera a memória das séries, e chamava de observada a variabilidade do painel. Os valores são os mesmos.

**0.3** (26/12/2026). Entram o gráfico de recordes por mês do ano, a concordância com as estações por escala, o resultado sem a Amazônia Legal, a comparação da variabilidade com os modelos e as margens com 2.000 sorteios. O título passa a dar o período, 2016 a 2025. A versão 0.2 dizia que o painel erra onde os recordes acontecem. Os testes novos mostram que as estações, sem homogeneização, não permitem essa conclusão, e o texto mudou. Os valores são os mesmos.

**0.2** (26/12/2026). Entram os testes de robustez. O ranking de municípios sai, porque a comparação com as estações mostrou que a contagem de cada cidade é pouco precisa, e o aviso passa a acompanhar o mapa e as fichas. As projeções ganham a leitura em contagem, e o texto delas foi refeito. Os valores são os mesmos da 0.1.

**0.1** (26/12/2026). Primeira versão.

## Como citar

QUEIROZ, Leonardo Rossatto. **Recordes de calor nos municípios do Brasil, 1970 a 2050**. Versão 1.0. Zenodo, 2026. DOI: [10.5281/zenodo.25667173](https://doi.org/10.5281/zenodo.25667173).

Para citar o trabalho sem fixar a versão, use [10.5281/zenodo.25667172](https://doi.org/10.5281/zenodo.25667172), que leva sempre à mais recente.

Licença [CC BY 4.0](LICENSE).

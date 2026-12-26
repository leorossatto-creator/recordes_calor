# Dicionário de dados

Tabelas da versão 1.0. Todas usam ponto e vírgula como separador, vírgula como decimal e UTF-8 com BOM, e abrem no Excel em português. Em Python: `pd.read_csv(arquivo, sep=';', decimal=',', encoding='utf-8-sig')`, que também lê os arquivos `.gz`. São 5.570 municípios. Fernando de Noronha fica fora da grade.

| Arquivo | Linhas | Cada linha é |
|---|---|---|
| `municipios.csv` | 5.570 | município |
| `recordes_por_ano.csv` | 8.960 | lugar (Brasil, região ou estado), medida e ano |
| `aquecimento_por_mes.csv` | 396 | lugar e mês |
| `media_das_maximas_por_mes.csv.gz` | 5.570 | município, com uma coluna por mês de 1970-01 a 2025-12 |
| `maxima_absoluta_por_mes.csv.gz` | 5.570 | município, com uma coluna por mês de 1970-01 a 2025-12 |
| `razao_por_modelo.csv` | 252 | cenário, modelo e período |
| `projecoes_por_modelo.csv` | 36 | cenário e modelo |
| `conferencia_estacoes.csv` | 108 | estação convencional do INMET |
| `testes_de_robustez.csv` | 839 | um número de um teste: `teste`, `caso`, `medida` e `valor` |

## `municipios.csv`

Estimativas para a média da área de cada município. As contagens de recordes de um município são pouco precisas: entre 108 cidades com estação, a correlação com a contagem medida é de 0,10. Evite ordenar municípios por elas.

| Campo | Significado | Unidade |
|---|---|---|
| `recorde_absoluto_C`, `data_recorde_absoluto` | Maior máxima diária de 1970 a 2025 e o dia dela | °C, data |
| `recordes_mensais_calor_2016_2025` | Meses em que a maior máxima diária superou a de todos os anos anteriores no mesmo mês do ano. Num clima estável seriam 2,3 | recordes |
| `recordes_media_maximas_2016_2025` | O mesmo, com a média das máximas do mês | recordes |
| `recordes_mensais_frio_2016_2025` | Meses em que a menor mínima diária ficou abaixo da de todos os anos anteriores | recordes |
| `media_maximas_1970_1989_C`, `media_maximas_2006_2025_C` | Média das máximas diárias, com peso igual para cada mês | °C |
| `mudanca_media_maximas_C`, `mudanca_maxima_do_mes_C` | De 1970–89 para 2006–25, na média das máximas e na maior máxima de cada mês | °C |
| `modelos_novo_recorde_ate_2050_leve`, `_medio`, `_grave` | Quantos dos 12 modelos têm novo recorde absoluto em 2026–2050. Num clima estável seriam 3,7 | modelos |

## `recordes_por_ano.csv`

| Campo | Significado |
|---|---|
| `medida`, `tipo` | O que é comparado e se o recorde é de calor ou de frio |
| `recordes` | Recordes somados no lugar. Nas medidas mensais, cada município tem 12 chances por ano, e nas do ano, uma |
| `esperado_clima_estavel` | Número de chances dividido pela ordem do ano na série (1970 = 1) |
| `razao` | `recordes` dividido por `esperado_clima_estavel` |

O recorde absoluto de frio (`dia mais frio`) é dado para o Brasil e os estados.

## Séries mensais

`media_das_maximas_por_mes` traz a média das máximas diárias, e `maxima_absoluta_por_mes`, a maior delas, em °C. Os valores são médias da área do município, ao nível do BR-DWGD. Em 2024 e 2025 falta o último dia de cada mês, que na fonte tem uma só hora de dados.

## Projeções

| Campo | Significado |
|---|---|
| `razao_maxima_do_mes`, `razao_media_das_maximas`, `razao_recorde_absoluto` | Recordes de calor no período divididos pelo esperado num clima estável, dentro da série do modelo |
| `municipios_com_novo_recorde_absoluto_2026_2050_pct` | Parte dos municípios. Num clima estável seriam 31% |
| `mudanca_media_maximas_2006_2025_a_2031_2050_C` | Média simples dos municípios, em °C |

Até 2014 os três cenários de um modelo têm os mesmos valores.

## `conferencia_estacoes.csv`

Estação e painel são comparados nos mesmos dias. Os recordes são os mensais de 2015 a 2024, contados contra os anos anteriores com dados válidos no mesmo mês. `anos_validos` conta os anos desde 1970 com mais de 70% dos dias. As mudanças vão de 1970–89 para 2006–24.

# GÊNESIS V0.7 + CAIN R24-virtual.1 (nucleo parcial, nao Studio)

Os 10 arquivos base deste diretorio sao byte-exatos aos de DOCUMENTA-O-BASE commit 02ed77a/codigo-fonte/GENESIS/V0.7. Nao ha ZIP completo, tela ou instalacao fisica confirmados. O codigo existente genesis.physics foi preservado sem alteracoes.

Comando concreto:
python -m genesis.cain_virtual --profile cain-profile.json --goal broad --seed 145
ou --goal tall / --goal random; --native-first executa o evoluidor original e preserva seu resultado se ele satisfizer o objetivo virtual e novidade. Se nao, usa CAIN. Nao altera o evoluidor original nem o catalogo Alpha. O nucleo usa quatro decisoes estruturais (largura/altura e classes de oscilacao abstrata), lacunas de inventario de genomas e CAIN R24 byte-pinado para gerar configuracao nova. A geometria e apenas animacao 2D de corpo virtual, sem dispositivo, hardware, exportacao ou fabricacao.

Cada proposta e avaliada pelo simulador real NumPy, com 160 passos, 16 quadros, limite de coordenadas, energia, contato e razao dimensional; compara a razao medida com a formula analitica independente da geometria inicial. Recibo reproduzido antes de persistir. Novidade minima em espaco de genotipos normalizados 0,12, sem afirmar superioridade universal ou novidade cientifica. Orçamento de transicoes CAIN e avaliacoes do simulador contabilizados separadamente, com replay adicional. Native-first usa 16 avaliacoes originais + dois replays; fallback tem limite de tres avaliacoes mais replay independente. Grafo R17 real copiado do pacote CAIN R24 preserva acertos/erros de feedback: --feedback SHA --useful yes|no consulta somente recibos do perfil dedicado. Nao funde aprendizado com Alpha nem treina rede neural. Requer Node 22 e NumPy, somente local.

Teste: python -m unittest discover -s tests. Os requisitos e scripts de instalador legados permanecem apenas fonte parcial; nenhum executavel foi produzido ou instalado.

Prova nova de 12 casos (6 sementes, 2 objetivos): evoluidor nativo preservado 2, fallback CAIN validado 10, zero abstencoes; orcamento extra de simulacao explicitamente contabilizado, sem afirmar superioridade do otimizador. [Recibo](evidence/cain-holdout.json).

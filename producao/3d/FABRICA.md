# Modelos da fábrica: lotes 3 a 5

São 66 modelos em `modelos/fazenda/fabrica/`. A lista, com medida, espaço no terreno e partes, está em [`itens_fabrica.json`](itens_fabrica.json). Para conferir: `python producao/3d/conferir_fabrica.py`. Para refazer: os scripts `lote3.py`, `lote4.py` e `lote5.py`, em `blender/`.

Seguem as mesmas regras de cor, material e eixo do [`README.md`](README.md). O número no fim do nome é o nível.

## Como encaixam

- **Entrada em +z, saída em -z**, como nas peças que já existem.
- **Esteira:** encosta na boca escura. Nas máquinas de 2 x 2 m ela fica em x -0,5. Na `lavoura` fica em x 2, e no `tanque`, em x -1,5.
- **Cano:** azul entra, amarelo sai. O `misturador` tem duas entradas e a `prensa` tem duas saídas, em x -0,5 e x 0,5.
- **Envasadora:** só o nível 1 é novo. Os níveis 2 a 5 podem usar `pecas/embaladora_2` a `embaladora_5`.
- **Galinheiro 2 a 5:** os 6 ovos ficam no mesmo lugar do `inicio/galinheiro`, que é o nível 1.

## Partes que o jogo mexe

| Parte | O que fazer |
|---|---|
| `lampada` | Trocar a cor do sinal, como nas peças atuais |
| `roda`, `roda_*`, `ventilador_*`, `rolo_*`, `tambor`, `pas`, `pedra`, `escova` | Girar no próprio eixo |
| `prensa`, `pistao`, `garra`, `ponte`, `ventosas`, `filme`, `rosca` | Subir e descer |
| `grao` | Trocar a cor conforme o que passa: milho, soja ou amendoim |
| `nivel`, no silo | Aumentar a escala em y conforme enche. A origem fica embaixo |
| `caixa_1` a `caixa_8`, no palete | Mostrar uma por vez |
| `aba_e` e `aba_d`, na caixa | Girar no eixo z para abrir, cerca de 115 graus |
| `porta_e` e `porta_d`, no contêiner | Girar no eixo y para abrir, cerca de 120 graus |
| `ficha_1` a `ficha_4`, no quadro de vagas | Uma por candidato |
| `ponteiro_1` a `ponteiro_3` e `luz_1` a `luz_6`, no painel | Girar o ponteiro no eixo z e trocar a cor da luz |

As plantas são modelos à parte (`plantas_milho`, `plantas_soja` e `plantas_amendoim`) e servem nos 5 níveis da lavoura, na mesma posição dela. Para crescer, aumente a escala da parte `corpo`: a origem fica na terra.

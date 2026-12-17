---
myst:
  html_meta:
    "description lang=pt-BR": "Roteiro de teste de aceitação pelo usuário (UAT) do PumpFlow no navegador, para engenheiros de inspeção."
---

# Roteiro de UAT do PumpFlow web

## 1. Objetivo e escopo

Verificar, do ponto de vista do engenheiro de inspeção, se o PumpFlow no navegador
permite testemunhar um teste de bomba API 610, registrar os resultados e exportar os
relatórios. Não é preciso programar.

Os resultados esperados foram conferidos em 2026-12-16 com a `main` no commit `b55b462`.
Se a versão em teste for posterior, um número diferente pode vir de uma mudança no
cálculo: confirme com o responsável antes de registrar um defeito.

Fora do escopo:

- o aplicativo desktop;
- o relatório em LaTeX/PDF (só existe no desktop);
- a validação de engenharia das normas (se cada limite está certo perante o texto da
  norma).

Referências: {doc}`../web` e {doc}`../training/TR-02-witness-with-the-browser`.

## 2. Preparação

### 2.1 Aplicativo e navegador

1. Com rede, abra <https://eu-cristofer.github.io/CentrifugalPump/app/>.
2. Espere a barra superior mostrar **Ready offline** (antes disso aparece
   **Saving for offline…**). Se aparecer **Update available**, clique em **Reload**.
3. No campo **Decimal**, escolha **Point (1234.56)**. Os valores deste roteiro usam
   ponto decimal.
4. Se o PumpFlow já foi usado neste navegador, deixe **Remember projects I open**
   desmarcado antes de começar.

### 2.2 Versão em teste

| Item | Preenchimento |
|---|---|
| Data do teste | |
| Commit da `main` publicado | |
| Navegador e versão | |
| Sistema operacional e equipamento | |
| Testador | |

O commit mais recente está em
<https://github.com/eu-cristofer/CentrifugalPump/commits/main>. Confirme com o
responsável pela publicação que é essa a versão no ar.

### 2.3 Arquivos de teste

Seis exemplos estão na tela inicial, em **Examples**:

- **Single Pump FAT — HC fluid**
- **Curve & Report — Clean water**
- **Performance Explorer — interactive**
- **BB2 — between-bearings pump**
- **BB5 — multistage barrel pump**
- **OH6 — high-speed integral gear pump**

Os demais são baixados do repositório público
<https://github.com/eu-cristofer/CentrifugalPump>. Abra o arquivo no GitHub e use
**Download raw file**.

| Pasta | Arquivos |
|---|---|
| `examples/user` | `P-9001A_MRT_reference.pumpflow`, `P-9001B_witness_2026-11-19.pumpflow`, `P-9010A_FAT_reference.pumpflow`, `P-9011A_FAT_reference.pumpflow` |
| `examples/catalogue` | `P-1001A.pumpcurve.json`, `P-9001A.pumpcurve.json`, `P-9002A.pumpcurve.json` |

Não altere os arquivos baixados. Ao usar **Save**, grave com outro nome.

## 3. Como executar e registrar

- Execute cada caso a partir de um início limpo: recarregue a página e abra o arquivo
  indicado, salvo quando o passo disser outra coisa. Se o passo mandar continuar um caso
  anterior, não recarregue.
- "Abra o nó" significa dar duplo clique no cartão do nó. O formulário abre num painel
  lateral, e o topo do painel mostra o identificador do nó (por exemplo, `check`).
  Feche com **×** ou Esc.
- Se os nomes das portas não aparecerem nos cartões, aproxime o canvas.
- Na coluna **Resultado**, escreva **Aprovado**, **Reprovado** ou **Bloqueado** (não foi
  possível executar).
- Em caso Reprovado ou Bloqueado, guarde a evidência (captura de tela, arquivo salvo ou
  exportado) e abra uma linha no registro de defeitos.

Aqui "Aprovado" é o resultado do caso de teste. Não confundir com o veredito
**APPROVED** que o aplicativo mostra para uma bomba.

| Severidade | Quando usar |
|---|---|
| Crítica | Veredito ou valor errado, perda de projeto ou aplicativo que não abre. |
| Alta | Função principal não funciona e não há outro caminho. |
| Média | Função falha, mas há outro caminho para concluir o trabalho. |
| Baixa | Problema de texto, alinhamento ou aparência. |

## 4. Casos de teste

### 4.1 Abrir, salvar e editar

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-01 | 1) Na tela inicial, clique em **Open file…**. 2) Escolha `P-9010A_FAT_reference.pumpflow`. | O canvas mostra os nós ligados e a barra superior mostra o nome do arquivo. | |
| UAT-02 | 1) Na tela inicial, arraste o arquivo `P-9011A_FAT_reference.pumpflow` para a página. | O projeto abre. | |
| UAT-03 | 1) Abra o P-9010A. 2) Abra o nó **Rated Point Input** e escreva `Teste UAT` em **Service**. 3) Clique em **Save** e grave como `uat-copia.pumpflow`. 4) Recarregue a página e abra a cópia. | Após a edição, um `•` aparece ao lado do nome. Após salvar, o `•` some e aparece **Saved** com o nome do arquivo. A cópia reaberta mostra `Teste UAT`. | |
| UAT-04 | 1) Abra o P-9010A. 2) Mude **Service**. 3) Clique em **Undo** e depois em **Redo**. 4) Clique numa área vazia do canvas e use Ctrl/⌘+Z. | **Undo** volta o texto anterior, **Redo** recupera a mudança e o atalho desfaz de novo. | |
| UAT-05 | 1) Abra o P-9010A e mude **Service**. 2) Clique em **PumpFlow** na barra superior. 3) Cancele a pergunta. 4) Clique de novo e confirme. | Aparece **Discard unsaved changes?**. Cancelar mantém o projeto. Confirmar volta à tela inicial. | |
| UAT-06 | 1) Na tela inicial, marque **Remember projects I open**. 2) Abra o P-9010A e volte pela marca **PumpFlow**. 3) Clique em **Clear**. 4) Desmarque a opção. | O projeto aparece em **Recent projects** e some após **Clear**. Desmarcado, aparece **Not remembered in this browser**. | |
| UAT-07 | 1) Na tela inicial, clique em **New empty canvas**. 2) Volte pela marca **PumpFlow**. 3) Clique em **Demo pipeline**. | O primeiro abre um canvas vazio. O segundo abre um canvas com nós já ligados. | |

### 4.2 Documentação, instalação e uso sem rede

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-08 | 1) Com rede, clique em **Docs**. | A documentação abre em uma nova aba e o PumpFlow continua aberto na aba anterior. | |
| UAT-09 | 1) Espere **Ready offline**. 2) Use a opção do navegador para instalar o aplicativo (barra de endereço ou menu). 3) Abra o aplicativo instalado. | O PumpFlow abre em janela própria. Se o navegador não oferece instalação, registre como Bloqueado. | |
| UAT-10 | 1) Espere **Ready offline**. 2) Desligue a rede. 3) Recarregue. 4) Abra o P-9010A. 5) Abra o nó **Report Export** e clique em **Word (.docx)**. 6) Religue a rede. | O aplicativo inicia, o projeto abre com os vereditos e o arquivo Word é gerado, tudo sem rede. | |

### 4.3 Testemunho do teste

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-11 | 1) Abra o P-9010A. 2) Abra o nó **Rated Point Input**. | A linha de status mostra `P-9010A`, `429 m³/h`, `223 m` e `1740 rpm`. Norma, edição e fluido podem ser lidos no formulário. | |
| UAT-12 | 1) Abra o P-9010A e o nó **Test Points Table**. 2) Anote o **Head** da linha 2. 3) Mude o **P_dis** da linha 2 de `27.75` para `28`. 4) Clique em **Undo**. | A tabela tem 6 pontos e calcula **Head** e **η**. O **Head** da linha 2 passa de `261.90` para `264.41` e volta a `261.90` com **Undo**. | |
| UAT-13 | 1) Abra o P-9010A e o nó **Speed / Affinity Correction**. | A linha de status mostra `6 pts` e `1740 rpm`. A tabela **Before / after correction** mostra linhas **measured** e **corrected**. | |
| UAT-14 | 1) Abra o P-9010A e o nó **Curve Fit**. 2) Desmarque e marque **Overlay natural cubic spline**. | Com a opção marcada, o status mostra `deg-3 +spline` e `R²(H)=1.0000`. Desmarcada, o status mostra `deg-3` e a curva **Spline** some do gráfico. Ela volta ao marcar. | |
| UAT-15 | 1) Abra o P-9010A e o nó **API 610 Compliance Check**. | Veredito **APPROVED**. A tabela mostra, por parâmetro, valor nominal, valor de teste, limites, desvio e veredito. | |
| UAT-16 | 1) No mesmo formulário, abra **Override acceptance criteria…**. 2) Em **Head**, escreva `0.5`. 3) Escreva um texto em **Reason**. 4) Clique em **Reset to the acceptance criteria**. | Com `0.5`, o veredito passa a **REJECTED ✗ (tolerances overridden)** e aparece o aviso **Tolerances overridden**. Após o reset, o aviso e o motivo somem e o veredito volta a **APPROVED**. | |
| UAT-17 | 1) Na tela inicial, abra **Single Pump FAT — HC fluid**. 2) Abra o nó **Test Points Table**. 3) Abra o nó **API 610 Compliance Check**. | A tabela avisa que não há ponto de shut-off (Q≈0). O veredito é **NOT FULLY ASSESSED**, por causa de **Shutoff Head**. | |
| UAT-18 | 1) No mesmo exemplo, no **API 610 Compliance Check**, escreva um motivo em **Shut-off not tested, agreed because**. | O veredito passa de **NOT FULLY ASSESSED** a **APPROVED ✓ (shut-off not tested)**. A linha **Shutoff Head** fica como `info` e mostra o motivo depois de `waived:`. | |
| UAT-19 | 1) Abra o P-9010A e o nó **NPSH**. | Veredito **PASSED**. A linha de status mostra `NPSHr 2.42 m @ rated`, `NPSHa 3.30 m` e `ratio 1.36`. O gráfico NPSH aparece. | |
| UAT-20 | 1) Abra o P-9011A. 2) Abra o nó **MRT Log**. 3) Abra o nó **MRT Check**. | O registro tem 12 leituras em 4.0 h. O veredito é **PASSED**, com aviso de limites não verificados (resultado provisório). | |
| UAT-21 | 1) Abra `P-9001B_witness_2026-11-19.pumpflow`. 2) Abra o nó **MRT Check**. | O veredito é **FAILED (unverified limits)**. Na tabela de canais, **Vib unfiltered** aparece como `FAIL`. | |

### 4.4 Análises

Para acrescentar um nó, clique no nome dele na barra de nós (em tela estreita, abra-a
com o botão **Nodes**). Para ligar, arraste da porta de saída (à direita) até a porta de
entrada (à esquerda).

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-22 | 1) Abra o exemplo **Performance Explorer — interactive**. 2) Abra o nó **Point** cujo status começa com `Alt duty`. 3) Mude **Capacity Q** de `950` para `900`. 4) Abra o nó **Performance Explorer**. | O status do nó passa de `Q=950` para `Q=900`, com `H=62`. O marcador **Alt duty** aparece no gráfico na nova vazão. | |
| UAT-23 | 1) No mesmo exemplo, abra o nó **Performance Explorer**. 2) Na legenda, clique em **P-9002A data**, duas vezes. 3) Digite `700` em **Readout flow Q**. | Há três gráficos (head, potência e rendimento). A série some e volta. A tabela **Readout** mostra Q `700.0`, H `83.20`, P `197.13` e η `59.6`. | |
| UAT-24 | 1) Abra `P-9001A_MRT_reference.pumpflow`. 2) Abra o nó **Impeller Trim** (`trim_a`). | A linha de status mostra `D = 127.1 mm` e `trim -0.7 %`. O gráfico e a tabela comparam **reference** e **trimmed**. | |
| UAT-25 | 1) Abra **Curve & Report — Clean water**. 2) Acrescente **System Curve** e arraste o nó para uma área livre (nós novos podem aparecer sobre outros). 3) Abra-o e mude **Static head** para `60`. 4) Clique em **Undo**. | O nó novo não precisa de ligação. **Result** e o gráfico aparecem. O resultado mostra `static 60.0 m` após a mudança e `static 20.0 m` após o **Undo**. | |
| UAT-26 | 1) Continue do UAT-25, acrescente **Operating Point** e arraste o nó para uma área livre. 2) Ligue a saída **FittedModel** do **Curve Fit** à entrada **FittedModel**. 3) Ligue a saída **SystemCurveSpec** do **System Curve** à entrada **SystemCurveSpec**. 4) Abra o **Operating Point**. 5) No **System Curve**, mude **Static head** para `150` e abra de novo o **Operating Point**. | No passo 4, **Result** mostra `Q 621.0 m³/h · H 58.6 m · η 52.6 % · extrapolated`, o aviso **Operating point is outside the tested capacity range** e o gráfico com as duas curvas. No passo 5, o resultado fica vazio e uma mensagem informa que as curvas não se cruzam. | |
| UAT-27 | 1) Clique em **New empty canvas**. 2) Acrescente **Pump Selection** e abra-o. 3) Escreva `400` em **Capacity Q** e `95` em **Differential head H**. 4) Em **Curve files**, escolha os três arquivos `*.pumpcurve.json`. 5) Clique na segunda linha da tabela. 6) Clique em **Undo**. | Aparece **Curves loaded: 3**. Há duas candidatas, `P-1001A` (`1452 rpm`) e `P-9002A` (`1723 rpm`). A primeira vem escolhida, com aviso de ponto fora da região preferencial (`outside POR`). **Not offered** lista as demais opções com o motivo. O passo 5 escolhe `P-9002A` e o **Undo** volta a `P-1001A`. | |
| UAT-28 | 1) Após o UAT-27, clique em **Save**. 2) Recarregue a página e abra o projeto salvo. 3) Abra o **Pump Selection**. | Aparece **No curve files loaded: pick them above.** Os arquivos de curva precisam ser escolhidos de novo. | |

### 4.5 Gráficos

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-29 | 1) Abra o P-9010A e o nó **Performance Plot**. 2) Use **Zoom in**, **Zoom out**, **Pan** (arraste) e **Reset zoom**. 3) Arraste sobre um gráfico com **Pan** desligado. 4) Use Ctrl/⌘ + roda do mouse. | Os gráficos mudam juntos no eixo de vazão. **Reset zoom** mostra a faixa inteira. Arrastar seleciona uma faixa e a roda aproxima em torno do ponteiro. | |
| UAT-30 | 1) No mesmo formulário, clique em **Save PNG**. 2) Abra a imagem. | É baixada a imagem `P-9010A_curve.png`, com os gráficos como estavam na tela e a legenda. | |

### 4.6 Exportação

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-31 | 1) Abra o P-9010A e o nó **Report Export**. 2) Escolha **Português (PT-BR)** em **Language**. 3) Preencha **Project** e **Client** com textos fictícios. 4) Clique em **Word (.docx)** e abra o arquivo. | O veredito geral é **APPROVED**. Aparece **Saved** e o nome do arquivo (por padrão, `Report.docx`). O documento abre com o título **Relatório de Teste de Aceitação em Fábrica**, em português, com vereditos, tabelas e gráficos legíveis. | |
| UAT-32 | 1) No mesmo formulário, clique em **HTML**. 2) Clique em **Print to PDF** e salve como PDF. | O HTML é baixado. A impressão abre em nova aba e o PDF tem o mesmo conteúdo. Se o navegador bloquear a aba, aparece uma mensagem pedindo para liberar pop-ups. | |
| UAT-33 | 1) No mesmo formulário, clique em **Test data summary (.xlsx)**. 2) Abra a planilha. | A planilha abre e os dados conferem com o projeto. | |

### 4.7 Entradas inválidas

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-34 | 1) Na tela inicial, clique em **Open file…**. 2) Escolha `P-1001A.pumpcurve.json`. | A barra superior mostra **This file is not a PumpFlow project (no nodes list).** O aplicativo continua funcionando. | |
| UAT-35 | 1) Abra `P-9001A_MRT_reference.pumpflow`. 2) Abra o segundo **Test Points Table** (`test_b`), o **NPSH** `npsh_b` e o **MRT Log** `mrt_b`. | As mensagens são, na ordem: **Row 1: speed N is missing.**, **Enter ≥ 2 NPSHr points (Q, NPSHr)** e **Enter readings: < 2 rows have values**. Os demais nós continuam funcionando. | |

### 4.8 Exemplos da tela inicial por tipo de bomba

| ID | Passos | Resultado esperado | Resultado |
|---|---|---|---|
| UAT-36 | 1) Na tela inicial, em **Examples**, clique em **BB2 — between-bearings pump**. 2) Abra o nó **Rated Point Input** (`rated`), o **Compliance** (`check`), o **NPSH** (`npsh`) e o **Report Export**. | A bomba é a P-9010A, tipo **BB2**, 429 m³/h, 223 m, 1740 rpm. O **Compliance** mostra **APPROVED ✓**. O **NPSH** mostra NPSHr 2.42 m, NPSHa 3.30 m, razão 1.36 e **PASSED**. O **Report Export** mostra **1 pump · APPROVED ✓**. | |
| UAT-37 | 1) Clique em **BB5 — multistage barrel pump**. 2) Abra o **Rated Point Input**, o **Compliance**, o **Mechanical Run** (`mrt`) e o **Mechanical Run Check** (`mrt_check`). | A bomba é a P-9011A, tipo **BB5**, 144 m³/h, 289 m, 1779 rpm. O **Compliance** mostra **APPROVED ✓**. O **Mechanical Run** tem 12 leituras e 4.0 h. O **Mechanical Run Check** mostra **PASSED (unverified limits)**. | |
| UAT-38 | 1) Clique em **OH6 — high-speed integral gear pump**. 2) Abra o **Rated Point Input**, o **Compliance** (`check_b`), o **Mechanical Run Check** (`mrt_b_check`) e o **NPSH** (`npsh_b`). | O ponto nominal é 9.8 m³/h, 333.8 m, 10212 rpm, tipo **OH6**. O **Compliance** mostra **NOT FULLY ASSESSED ⚠** (sem ponto de shut-off, com **Shutoff Head** pendente). O **Mechanical Run Check** mostra **FAILED (unverified limits)**, com 17 leituras e 4.0 h. O **NPSH** mostra NPSHr 1.08 m, NPSHa 2.40 m, razão 2.22 e **PASSED**. | |

## 5. Critérios de aceite

O aplicativo é aceito quando:

1. todos os casos foram executados (um caso Bloqueado precisa de justificativa aceita
   pelo responsável);
2. não há defeito de severidade crítica ou alta em aberto;
3. todos os vereditos conferem com o esperado.

## 6. Registro de defeitos

| Nº e caso | Severidade | Descrição e evidência | Situação |
|---|---|---|---|
| | | | |
| | | | |
| | | | |
| | | | |

## 7. Termo de aceite

| Item | Preenchimento |
|---|---|
| Versão testada (commit e data) | |
| Casos aprovados, reprovados e bloqueados | |
| Defeitos em aberto | |
| Decisão (aceito, aceito com ressalvas ou não aceito) | |
| Ressalvas | |

| Papel | Nome | Assinatura | Data |
|---|---|---|---|
| Testador | | | |
| Responsável pelo aceite | | | |

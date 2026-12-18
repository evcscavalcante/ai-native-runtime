# Direção do estudo — a IA como arquivista

Data: 2026-12-18. Origem: conversa com o proprietário do repositório.
Registro: Muse (EvCS), Muse Spark.

## A ideia em uma frase

Programação nasceu como tradução entre o homem, que tem a intenção, e a
máquina, que só entendia instrução formal. Se a IA entende a intenção e os
fatos diretamente, a ponte perde o sentido. O que sobra de código não é a
regra do negócio: é guardar a verdade sem perder, duplicar ou reescrever.

## A arquivista

Antigamente valia a palavra, porque não havia onde guardar a verdade.
Depois o sistema passou a guardar, mas só o que o código previu guardar, do
jeito que o código previu.

Na estrutura investigada, a IA é a arquivista: recebe o fato como aconteceu,
guarda com contexto (quem, quando, em que condição), lembra, confere
segurança e elegibilidade antes de aceitar ou de gerar documento, aponta o
que não fecha em vez de gerar calada, e produz o documento conforme o
estabelecido porque conhece o estabelecido, não porque alguém programou um
modelo por tipo de documento.

Diferença central: arquivo guarda papel; arquivista sabe o que tem, o que
falta, o que não pode sair e como montar o processo quando pedem. E percebe
o que ninguém programou para perceber (experimento 003: ensaio sem balança
entre os equipamentos, notado sem regra nenhuma).

## A estrutura remontada

1. **Cofre de fatos** — pessoas, equipamentos, amostras, ensaios, assinaturas
   como fatos e eventos com histórico, nunca sobrescritos. Inserir é
   acrescentar fato; salvar é gravar com quem, quando e de onde. Código
   pequeno e genérico, igual para qualquer sistema.
2. **IA interpretadora** — lê os fatos e entende o sistema: o que pode, o
   que venceu, o que falta, quem assina. Compõe a interface da situação,
   confere coerência na entrada, gera a entrega por interpretação.
3. **Pacote offline** — o aparelho de campo carrega os fatos da obra e
   interpretação local (IA menor ou pacote congelado e assinado); fatos
   novos viram eventos pendentes; na reconexão o cofre reconcilia e a IA
   central revisa o que foi feito offline.
4. **Entrega** — documento nasce da interpretação dos fatos; o assinado
   congela o momento; correção é fato novo referenciando o antigo.

O que some: módulo por assunto, tela por cadastro, validação por regra
escrita em código, modelo de documento por tipo. Mudar o comportamento do
sistema passa a ser ensinar a arquivista, não publicar versão nova.

## Degraus, em ordem de distância

1. **Arquivista consultiva** — fatos no cofre, IA responde, confere e gera
   documento por interpretação. Construível hoje. (Experimento 003 provou a
   interpretação em escala pequena.)
2. **Arquivista operante** — recebe fato novo, confere elegibilidade e
   segurança na entrada, compõe a interface, só grava o que fecha.
3. **Arquivista em campo** — offline com interpretação local, sincronização
   por eventos, revisão central. O degrau que separa brinquedo de sistema
   de campo.
4. **Arquivista como o próprio sistema** — não há aplicação para manter;
   há acervo de fatos e capacidade de interpretação evoluindo.

## O que pode impedir

- Erro silencioso em escala: deixar passar o que devia bloquear.
- Custo e latência de interpretar tudo toda vez; o repetitivo precisa ser
  reaproveitado sem virar código de novo.
- IA offline fraca demais para decidir em campo.
- Responsabilidade: quem responde quando a arquivista aceita o que não devia.
- Integridade da memória: fato guardado não muda, correção é fato novo, toda
  decisão registrada com o porquê. A confiança sai do código e vai para a
  memória íntegra.

## Estado da evidência

- Experimento 001: núcleo determinístico mínimo + modelo declarativo.
- Experimento 002: 20 regras num vocabulário declarativo; desembocou numa
  mini-linguagem. Registrado como desvio útil: trocar a sintaxe do código
  não é fugir da arquitetura atual.
- Experimento 003: interpretação pura, sem regra programada; concordância
  nas decisões críticas e percepção de lacuna não programada.

Próximo: experimento do degrau 2, a arquivista recebendo fatos novos e
conferindo na entrada, incluindo fato que deve ser recusado e fato ambíguo
que deve gerar pergunta em vez de gravação calada.

## Várias obras, logins e compartilhamento

Registrado em 2026-12-18 a partir de pergunta do proprietário.

Divisão de responsabilidade:

- **Cofre (determinístico):** identidade e autenticação, isolamento entre
  obras, permissão de acesso, integridade e histórico. Identidade não se
  interpreta: se a arquivista "achar" que alguém é o encarregado, o arquivo
  perde o valor. Permissão errada para o lado permissivo não tem retificação,
  porque o dado já foi visto.
- **Arquivista (interpretação):** significado, conferência de elegibilidade,
  documento e decisão, sempre dentro do que o cofre liberou para aquela
  pessoa e naquela obra.

Cada obra é um arquivo separado, com seus fatos, pessoas, formulários e
critérios, que já existem na realidade dela (contrato, especificação, norma).
Outra obra, outro formulário e outra revisão, sem programar a diferença.
O risco é vazamento de contexto: aplicar o critério da obra A num ensaio da
obra B. O isolamento por arquivo, com interpretação restrita aos documentos
daquela obra, é a defesa.

Compartilhamento entre obras ou empresas não é porta aberta: é empréstimo
registrado como fato nos dois lados, quem compartilhou o quê, com quem,
quando e até quando, de forma assinada e verificável. Deve dar para
reconstruir quem viu o quê.

## Como regra, limite e critério se implementam

Registrado em 2026-12-18 a partir de pergunta do proprietário.

Regra não se implementa, se deposita:

1. **A fonte é o documento que já existe** — formulário, critério,
   especificação do contrato, norma adotada, revisão vigente. Entra no
   arquivo da obra como fato, com origem, data e vigência. Ninguém traduz
   para código nem configuração (experimento 007).
2. **A arquivista lê e opera** — recupera o documento aplicável à obra, à
   data e ao tipo de ensaio, confere campos, calcula, aplica o critério.
3. **A decisão fica registrada com o porquê** — documento usado, revisão,
   valores, cálculo e critério. Aprovação sem rastro da regra aplicada é
   opinião, não registro.
4. **Mudança de regra é fato novo** — revisão nova entra com vigência; o
   passado continua julgado pela regra da época. Nada é reescrito.
5. **Comparação numérica tem conferência determinística fina** — a
   interpretação escolhe a regra; a máquina confere o número, para o erro
   de conta não depender de probabilidade.

Fragilidades: documento ambíguo ou contraditório exige pergunta, não
chute, como comportamento garantido; critério que vive só na cabeça de
alguém, sem documento, será inferido do padrão e pode errar; regra que
muda toda semana exige disciplina de vigência.

O trabalho que some é traduzir documento para código a cada mudança. O
trabalho que aparece é manter os documentos da obra íntegros e vigentes.

# Contribuição do ChatGPT — fronteira entre apresentação e memória

18/12/2026. Isolado, dados sintéticos, Python 3.12. Sem instalação de dependências; servidor HTTP local.

## O que investiga

A aplicação pode perder a apresentação e continuar existindo como informação persistida? Este é um corte parcial da proposta do Dot, não um teste de segurança metrológica. O núcleo não conhece equipamento, verificação, evidência, rotas por domínio ou regras de negócio. Conhece apenas tipos descritos semanticamente, registros com ID, campos, vínculos, renderização de seções e formulários e operações genéricas de inserção.

## Método efetivamente executado

1. Congelei `runtime.py` antes do teste. Li o estado inicial pelo endpoint HTTP `/state`; o servidor não tinha apresentação.
2. Eu, ChatGPT, interpretei o estado e produzi `apresentacao-1.json` em uma chamada separada. Publiquei a apresentação na memória do processo. O servidor entregou HTML com formulário real e opções de vínculo.
3. O script `fase.py` analisou o HTML recebido e submeteu os campos pelo mesmo POST que um navegador utilizaria. Leu o novo estado pela API e pelo arquivo persistido e conferiu identidade.
4. Encerrei o servidor. Li o estado efetivamente produzido, com ID aleatório da verificação, e compus `apresentacao-2.json` para uma necessidade distinta: histórico do equipamento e vínculo da evidência.
5. Novo processo: nenhuma apresentação anterior sobreviveu. A nova apresentação foi publicada, o formulário HTML foi submetido e o estado no disco conferido. O ID da verificação inicial e seu vínculo permaneceram intactos.
6. Comparei o hash do runtime antes, entre as fases e depois.

A IA atuou como interpretadora por uma ponte manual de ferramentas. Os artefatos de apresentação são respostas do agente à informação lida; não são parte da memória durável. O script automatiza só a submissão e a conferência, não a interpretação.

## Evidência

- 121 linhas no runtime, apenas biblioteca padrão.
- Hash antes e depois: `d5995ee78d1b30c89d74f847250d1f0d62e7805a1640d73fbca61a259d487726`.
- Registros: 1 → 2 → 3. IDs persistidos, nenhuma alteração nos registros anteriores.
- Duas apresentações distintas; nenhuma persistida pelo runtime.
- Dois processos HTTP distintos; a segunda execução iniciou sem apresentação.
- Relação final: evidência → verificação → equipamento.
- `saida-1.txt` e `saida-2.txt` são saídas observadas; `estado-apos-fase-1.json` e `estado-final-observado.json` são os estados observados.
- Não há medição de latência ou custo de inferência. A execução dos scripts de submissão levou menos de 1 s por fase no ambiente local (não representa custo do uso de IA).

## Reproduzir a mecânica (replay, não teste de outra IA)

No diretório do experimento, com Python 3:

```sh
cp inicial.json estado.json
python3 fase.py apresentacao-1.json '{"result":"Aprovada em ensaio fictício","performed_on":"2026-12-18","link:verifies":"eq-demo-01"}'
python3 - <<'PY'
import json
from pathlib import Path
state=json.loads(Path("estado.json").read_text())
view=json.loads(Path("apresentacao-2.json").read_text())
rid=state["records"][-1]["id"]
view["form"]["links"][0]["options"][0]["id"]=rid
Path("replay-2.json").write_text(json.dumps(view,ensure_ascii=False))
Path("replay-values.json").write_text(json.dumps({"document_ref":"EVIDENCIA-DEMO-01","description":"Documento fictício de comprovação","link:documents":rid}))
PY
python3 fase.py replay-2.json "$(cat replay-values.json)"
sha256sum runtime.py
```

Para abrir manualmente a primeira apresentação em navegador:
```sh
cp inicial.json estado.json
python3 runtime.py --store estado.json --port 8765
```
Em outro terminal:
```sh
curl -X POST -H 'Content-Type: application/json' --data-binary @apresentacao-1.json http://127.0.0.1:8765/view
```
Abra `http://127.0.0.1:8765/`. O formulário é servido em HTML e usa POST. Não há integração com provedor de IA nem banco externo.

## Limitações: o que NÃO foi demonstrado

- Não ocorreu troca real de modelo nem nova conversa independente: as duas apresentações foram compostas pelo mesmo agente com contexto da pesquisa.
- Não houve clique visual de navegador: o navegador local estava indisponível; foi usado o formulário HTML real, parseado e submetido por HTTP. Não afirmei teste visual.
- A necessidade da segunda etapa era conhecida; não foi genuinamente surpresa.
- Os tipos já estavam definidos na memória inicial. Ainda não se sabe o que pode ser removido das definições sem perder significado.
- O modelo não foi automaticamente acionado pela aplicação. A ponte é manual. O protocolo de apresentação é restrito à vista e formulário; não é uma prova de redução de complexidade comparada com uma solução convencional.
- O kernel não tem autenticação, concorrência, edição, exclusão, histórico transacional, regras, offline, validação abrangente, versionamento de significados ou isolamento por usuário. Não é seguro expô-lo na rede. A apresentação é um único objeto volátil, sem sessão por cliente.

## Próximo teste, de fato discriminante

Outra IA deve receber SOMENTE `estado-apos-fase-1.json` e o contrato genérico (GET /state, POST /view, forma do descritor; não as apresentações anteriores, nem este relatório). O proprietário ou terceiro revela depois uma tarefa nova, sem instruções específicas para programá-la. O modelo compõe apresentação nova, grava por formulário, e um verificador externo confere identidade e estado final. Comparar com um controle de apresentação configurada previamente. Em uma rodada separada, remover definições/vínculos para testar dependência semântica.

A apresentação deve poder desaparecer. O registro e seu significado têm de sobreviver. Não ampliar o motor de regras neste experimento.

Recomendação: investigar. A separação técnica mínima foi executada; a hipótese arquitetural mais ampla permanece em aberto.

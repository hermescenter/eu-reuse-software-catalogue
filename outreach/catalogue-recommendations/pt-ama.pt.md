<!-- DRAFT - NOT SENT. Machine-drafted translation of pt-ama.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Rascunho de contacto: amagovpt no GitHub
> Rascunho traduzido automaticamente, a rever por um falante nativo. / Machine-drafted, needs native review.

| | |
|---|---|
| Estado | rascunho, não enviado |
| Destinatário | ARTE - Agência para a Reforma Tecnológica do Estado (organização) |
| Página pública de contacto | https://www.arte.gov.pt/contactos/ |
| Catálogo | https://github.com/amagovpt |
| Entrada na auditoria | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-ama |
| Língua | pt (tradução automática, a rever por um falante nativo) |
| Data da auditoria | 2026-12-13 |

**Assunto:** amagovpt no GitHub: algumas alterações que facilitariam a sua reutilização e atualização

Exmos. Senhores,

Somos o Hermes Center for Transparency and Digital Human Rights, uma associação italiana sem fins lucrativos. Desenvolvemos o *Open Source First* (https://hermescenter.github.io/opensource1st/), um projeto de investigação aberto sobre a forma como as administrações públicas na Europa avaliam e reutilizam software de código aberto. No âmbito deste projeto, mapeamos os catálogos e as forjas onde os organismos públicos publicam software para reutilização, para que as administrações, o EU Open Source Solutions Catalogue e os investigadores o possam encontrar.

Em 2026-12-13 lemos os 94 repositórios públicos da organização, através da API do GitHub (organização GitHub: https://github.com/amagovpt). Verificámos depois, com pedidos automáticos moderados (apenas de leitura, com um intervalo mínimo de 5 segundos), aquilo que a própria organização controla: se os repositórios incluem metadados normalizados (publiccode.yml), licenças reconhecíveis e ligações funcionais, e se chegam a um catálogo federado com o EU OSS Catalogue. A plataforma GitHub em si (API, limites) não é avaliada. O que observámos:

- Pontos fortes: 100 % das 94 entradas apontam para um repositório; dos 94 repositórios distintos verificados, 100 % estão publicamente acessíveis.
- A forja deteta uma licença em 37 % dos repositórios (35 de 94 verificados); 1 tem um ficheiro de licença que a forja não reconhece.
- publiccode.yml encontrado em pelo menos 2 de 94 repositórios (2 %, pesquisa de código do GitHub, limite inferior).
- Fonte 'PT - ARTE' do EU OSS Catalogue com 1 solução (1 % das 94 entradas aqui lidas).

No conjunto, obtém 57/100 nos 7 dos nossos 18 critérios que lhe são aplicáveis. Não se trata de uma classificação do valor do trabalho de V. Exas. nem do software publicado: descreve apenas a facilidade com que as máquinas podem hoje reutilizar os dados, e muitas lacunas podem ser colmatadas rapidamente.

As nossas sugestões, por ordem de prioridade:

1. **Adicionar um ficheiro LICENSE reconhecido a cada repositório** (prioridade alta). Adicionar um ficheiro LICENSE normalizado (licença SPDX) aos repositórios que não o têm, para que a forja o detete.
   *Porquê:* A forja deteta uma licença em 37 % dos repositórios (35 de 94 verificados); 1 tem um ficheiro de licença que a forja não reconhece.
   *Benefício:* Código sem licença detetável não pode ser reutilizado com segurança por outras administrações.
2. **Adicionar publiccode.yml aos repositórios reutilizáveis** (prioridade média). Adicionar um ficheiro publiccode.yml a cada repositório destinado a reutilização (descrição, licença, responsável pela manutenção, categorias publiccode.yml, línguas).
   *Porquê:* publiccode.yml encontrado em pelo menos 2 de 94 repositórios (2 %, pesquisa de código do GitHub, limite inferior).
   *Benefício:* O software passa a ser localizável automaticamente nos catálogos nacionais e no EU OSS Catalogue.
3. **Integrar os repositórios num catálogo federado** (prioridade baixa). Listar os repositórios reutilizáveis no catálogo nacional que alimenta o EU OSS Catalogue (normalmente, adicionando publiccode.yml).
   *Porquê:* Fonte 'PT - ARTE' do EU OSS Catalogue com 1 solução (1 % das 94 entradas aqui lidas).
   *Benefício:* O software chega a administrações de toda a UE sem trabalho adicional.

Todas as provas (datas, fontes, o pedido que fizemos e a resposta que obtivemos) são públicas: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-ama. Dados: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Método: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Teremos todo o gosto em ajudar, se for útil: podemos partilhar o nosso código de recolha (EUPL-1.2), testar uma nova exportação ou feed antes da sua publicação, ou rever um modelo de publiccode.yml. Se algo do que escrevemos estiver incorreto ou desatualizado, agradecemos que nos informem e corrigi-lo-emos publicamente.

Agradecemos a publicação desta organização GitHub: já torna o software público mais fácil de encontrar.

Com os melhores cumprimentos,
A equipa do Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Caso prefiram não receber mais mensagens nossas sobre este projeto, basta responder "no further contact" ("sem mais contactos"): registaremos o pedido e não voltaremos a escrever.*

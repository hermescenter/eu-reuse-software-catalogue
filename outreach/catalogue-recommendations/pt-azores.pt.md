<!-- DRAFT - NOT SENT. Machine-drafted translation of pt-azores.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Rascunho de contacto: GovernoRegionalAcores no GitHub
> Rascunho traduzido automaticamente, a rever por um falante nativo. / Machine-drafted, needs native review.

| | |
|---|---|
| Estado | rascunho, não enviado |
| Destinatário | Governo Regional dos Açores (organização) |
| Página pública de contacto | https://portal.azores.gov.pt |
| Catálogo | https://github.com/GovernoRegionalAcores |
| Entrada na auditoria | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-azores |
| Língua | pt (tradução automática, a rever por um falante nativo) |
| Data da auditoria | 2026-12-13 |

**Assunto:** GovernoRegionalAcores no GitHub: algumas alterações que facilitariam a sua reutilização e atualização

Exmos. Senhores,

Somos o Hermes Center for Transparency and Digital Human Rights, uma associação italiana sem fins lucrativos. Desenvolvemos o *Open Source First* (https://hermescenter.github.io/opensource1st/), um projeto de investigação aberto sobre a forma como as administrações públicas na Europa avaliam e reutilizam software de código aberto. No âmbito deste projeto, mapeamos os catálogos e as forjas onde os organismos públicos publicam software para reutilização, para que as administrações, o EU Open Source Solutions Catalogue e os investigadores o possam encontrar.

Em 2026-12-13 lemos os 12 repositórios públicos da organização, através da API do GitHub (organização GitHub: https://github.com/GovernoRegionalAcores). Verificámos depois, com pedidos automáticos moderados (apenas de leitura, com um intervalo mínimo de 5 segundos), aquilo que a própria organização controla: se os repositórios incluem metadados normalizados (publiccode.yml), licenças reconhecíveis e ligações funcionais, e se chegam a um catálogo federado com o EU OSS Catalogue. A plataforma GitHub em si (API, limites) não é avaliada. O que observámos:

- Pontos fortes: 100 % das 12 entradas apontam para um repositório; dos 12 repositórios distintos verificados, 100 % estão publicamente acessíveis.
- A pesquisa de código do GitHub não encontrou nenhum publiccode.yml nos 12 repositórios.
- A forja deteta uma licença em 42 % dos repositórios (5 de 12 verificados); 1 tem um ficheiro de licença que a forja não reconhece.
- Não consta entre os catálogos de origem do EU OSS Catalogue (faceta de 2026-12-12); 0 % das suas entradas constam também de um catálogo federado.

No conjunto, obtém 50/100 nos 7 dos nossos 18 critérios que lhe são aplicáveis. Não se trata de uma classificação do valor do trabalho de V. Exas. nem do software publicado: descreve apenas a facilidade com que as máquinas podem hoje reutilizar os dados, e muitas lacunas podem ser colmatadas rapidamente.

As nossas sugestões, por ordem de prioridade:

1. **Adicionar publiccode.yml aos repositórios reutilizáveis** (prioridade alta). Adicionar um ficheiro publiccode.yml a cada repositório destinado a reutilização (descrição, licença, responsável pela manutenção, categorias publiccode.yml, línguas).
   *Porquê:* A pesquisa de código do GitHub não encontrou nenhum publiccode.yml nos 12 repositórios.
   *Benefício:* O software passa a ser localizável automaticamente nos catálogos nacionais e no EU OSS Catalogue.
2. **Adicionar um ficheiro LICENSE reconhecido a cada repositório** (prioridade média). Adicionar um ficheiro LICENSE normalizado (licença SPDX) aos repositórios que não o têm, para que a forja o detete.
   *Porquê:* A forja deteta uma licença em 42 % dos repositórios (5 de 12 verificados); 1 tem um ficheiro de licença que a forja não reconhece.
   *Benefício:* Código sem licença detetável não pode ser reutilizado com segurança por outras administrações.
3. **Integrar os repositórios num catálogo federado** (prioridade média). Listar os repositórios reutilizáveis no catálogo nacional que alimenta o EU OSS Catalogue (normalmente, adicionando publiccode.yml).
   *Porquê:* Não consta entre os catálogos de origem do EU OSS Catalogue (faceta de 2026-12-12); 0 % das suas entradas constam também de um catálogo federado.
   *Benefício:* O software chega a administrações de toda a UE sem trabalho adicional.
4. **Disponibilizar um canal visível de contacto ou de comentários** (prioridade baixa). Incluir uma ligação para uma página de contacto, um sistema de registo de questões (issue tracker) ou um endereço funcional, para perguntas e correções sobre os dados do catálogo.
   *Porquê:* Nenhuma página de contacto encontrada (a página inicial respondeu HTTP 403 ao nosso pedido); alternativa: https://github.com/GovernoRegionalAcores.
   *Benefício:* Os utilizadores e os sistemas de recolha automática (harvesters) podem comunicar erros, o que mantém o catálogo exato.

Todas as provas (datas, fontes, o pedido que fizemos e a resposta que obtivemos) são públicas: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-azores. Dados: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Método: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Teremos todo o gosto em ajudar, se for útil: podemos partilhar o nosso código de recolha (AGPL-3.0), testar uma nova exportação ou feed antes da sua publicação, ou rever um modelo de publiccode.yml. Se algo do que escrevemos estiver incorreto ou desatualizado, agradecemos que nos informem e corrigi-lo-emos publicamente.

Agradecemos a publicação desta organização GitHub: já torna o software público mais fácil de encontrar.

Com os melhores cumprimentos,
A equipa do Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Caso prefiram não receber mais mensagens nossas sobre este projeto, basta responder "no further contact" ("sem mais contactos"): registaremos o pedido e não voltaremos a escrever.*

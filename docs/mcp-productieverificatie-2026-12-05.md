# MCP: daadwerkelijk werkende productieaansluiting

Datum: 5 december 2026. De OAuth-MCP van Robberts assistent is de enige ChatGPT-ingang.
Dit document onderscheidt aansluiting, echte uitvoering en nog benodigde gebruikerscontroles.

```mermaid
flowchart LR
    C[ChatGPT op telefoon of web] --> M[OAuth-MCP Robberts assistent]
    A[Eigen assistent-chat] --> T[Dezelfde getypeerde appacties]
    M --> T
    T --> P[Persoonlijke functies en app-API’s]
    T --> O[Begrensd OpenShift / Argo / GitHub-beheer]
    T --> N[mTLS REST op MacBook-server]
    N --> X[Eigen native Codex-sessie]
    N --> L[Eigen native Claude Code-sessie]
```

Geen extra assistentmodel voor het routeren van MCP-verzoeken. Een expliciete modelopdracht
zoals een factory-build of maaltijdfotoanalyse kan uiteraard wel haar eigen domein-AI starten.
Desktop Commander is gepauzeerd en is niet nodig voor deze route.

## Laatste productiecontrole

Alle **25 van de 25 verbindingstests** vanuit de echte productiebackend slagen. Ook alle acht
Software Factory-vervolgpagina’s slagen, inclusief de eerder geweigerde samengestelde projectkey.
Dit zijn verbindingstests, geen bewijs dat alle 171 functies afzonderlijk of alle schrijf-/syncflows
via de telefoon zijn uitgevoerd. Er zijn geen bedrijfsgegevens of apparaten gewijzigd als proef.

| Onderdeel | Werkelijke live revisie / toestand |
|---|---|
| Assistentbackend | `sha-f49daaf` |
| Software Factory-backend | `sha-66322b1` |
| Agent Runtime | Serverimage `sha-0a118634828f1f86bf17ee3f85b16821067a3d2a`; aparte MCP expliciet uit |
| Argo | Alle drie Synced / Healthy |
| Validatie | Volledige assistent-CI: 716 tests groen; volledige Software Factory-verify groen; native Python-tests en Runtime-verify groen |

## Rechten en verbinding

- 161 directe functies plus 10 bestaande MCP-functies geregistreerd.
- Robbert heeft op 5 december expliciet alle 41 aangevraagde OAuth-scopes toegestaan; de
  normale Google-login gebruikt de geconfigureerde eigenaar. Pluginbeheer bevestigt de scopes.
- Toegangstokens duren 10 minuten en worden automatisch vernieuwd. De autorisatie heeft een
  vaste einddatum van 7 dagen vanaf koppelen; daarna opnieuw verbinden. Geen nieuwe toestemming
  per gewone vraag. De echte ChatGPT-proeven bleven na de eerste tien minuten werken.
- De aparte Agent Runtime-plugin is volgens pluginbeheer niet meer geïnstalleerd.
  Agent Runtime PR11 zet de oude server-MCP expliciet uit: `AR_MCP_ENABLED=false`, uitgerold,
  Argo Synced/Healthy. De gewone v2-jobdienst blijft bestaan voor interne app-AI en andere consumenten.

## Wat werkelijk is gecontroleerd

| Onderdeel | Bewijs | Begrenzing / nog te controleren |
|---|---|---|
| Native Codex en Claude | Echte ChatGPT-MCP heeft beide providers gestart en hun voltooide antwoord teruggelezen. Aparte mTLS-proef heeft in een lokale testrepository echt gelezen en geschreven; sessies bleven na adapterherstart bruikbaar | Desktopzichtbaarheid nog niet bevestigd; alleen native geschiedenis op de ingestelde Mac, geen algemene claude.ai-chats of automatische overname van willekeurige UI-processen |
| OpenShift | Echte MCP leest deployments; bestaande CLI-controles bevestigen expliciete workload-/log-RBAC | Geen Secrets, exec of clusterwijzigingen; logvensters zijn begrensd |
| Argo CD | Echte MCP leest Synced/Healthy en revisie; eigen roterend API-account en can-i-grenzen gecontroleerd | Sync alleen vrijgegeven apps, volledige commit-SHA en sourceHash; geen echte sync als test |
| GitHub | Nieuwe Factory-facade met normale login live HTTP200; volledige verify en contracttests groen | Gerichte runs/PR-acties, exacte poging/HEAD en mergebeleid; geen echte merge/rerun als proef |
| HKH | Echte MCP ontvangt gebruiksstatistieken; normale adminlogin en API live HTTP200 | Centrale workflowlogs per categorie/filter/cursor, geen willekeurige beheershell |
| Personal News Feed | Echte MCP ontvangt 50 kleine artikelkaartjes met vervolgcursor; PostgreSQL/E2e bewijst eigenaarsscheiding en stabiele paginering | Geen volledige feed in één onbegrensd antwoord |
| Product Factory | Normale gedelegeerde eigenaarlogin, alle onderzochte productonderdelen en productieprobe HTTP200 | Gerichte proces-/opdrachtacties; geen credential- of gebruikersbeheer |
| Home Assistant | Echte MCP leest toestanden en toegestane acties met certificaatcontrole | Alleen vrijgegeven services/entiteiten; geen apparaten bediend als test |
| Moestuin / fotochat | Echte MCP leest de bakcatalogus. Unit-/integratietests bewaren originele bytes en begrenzen referentiebeelden | Nieuwe echte telefoonfoto herkennen, bij twijfel navragen en opslaan nog samen testen |
| Bank / notities | Bestaande directe MCP; nieuwe notitiebeheer-/versiefuncties geregistreerd en getest | Bank alleen opgeslagen gegevens lezen, lastSync vermelden; geen betalingen |
| Facturatie | Eigen snapshot inclusief concepten én volledige factuurdetaillezing live HTTP200/no-store; tests bevestigen geen betaalmatching/save | Expliciete administratie, alleen lezen; geen PDF-download of factuurwijzigingen |
| Software Factory | Compacte lijst van maximaal 50 stories, vervolgcursor en afzonderlijke details. Productieonderzoek vond en corrigeerde samengestelde projectkeys | Beide correcties uitgerold; alle acht vervolgpagina’s inclusief samengestelde projectkeys live gelezen. De productiebackend leest het volledige compacte overzicht succesvol |
| Database-inspectie | Acht productieverbindingen met verify-full TLS, expliciete read-only transacties en controle van de werkelijke privileges | Alleen tabel-/kolommetadata en geschatte aantallen via assistant_read; geen vrije SQL of zakelijke tabelinhoud |
| Overige persoonlijke functies | Reminders, alarmen, voeding, dagboek, gewicht/check-ins/dutjes, kalender/Docs-lezen, watches en overige bestaande servicetools rechtstreeks geregistreerd; backendtests groen | Geen volledige app-/telefoonsynchronisatie van iedere mutatie als productietest uitgevoerd |

## Bekende praktische grenzen

De native service start met RunAtLoad/KeepAlive na gebruikerslogin. FileVault staat aan op de
MacBook-server: na een reboot is eerst ontgrendelen/aanmelden nodig. Geen echte reboot als test
en geen FileVault- of autologininstellingen gewijzigd.

De computerbediening weigert de Codex-desktopapp te besturen. Robbert is gevraagd om de
SSH-host `macbook-server` met projectmap `/Users/robbert/git` in Instellingen → Verbindingen
te openen en de sessies te controleren. Deze UI-controle is nog niet teruggekoppeld.
De versie-/daemonkoppeling van een desktopclient is afzonderlijk van de bewezen MCP/API-route.
De projectinventaris van de desktopapp bevat op dit moment alleen lokale projecten; er is nog
geen remote project op `macbook-server` geregistreerd. Een chat die uitsluitend op de werklaptop
staat, is niet automatisch een serversessie.

Officiële instelinstructies: [SSH-host koppelen](https://learn.chatgpt.com/docs/remote-connections#connect-to-an-ssh-host).

Nieuwe mutaties gebruiken duurzame requestId-claims; een onzekere uitkomst wordt niet blind
opnieuw uitgevoerd. Schrijfacties op echte bedrijfsgegevens en apparaten zijn niet als
synthetische productieproef gebruikt. Publicatie en uitrol van code vergen een expliciete opdracht.

## Details en centraal beheer

- [Volledig bedieningsoverzicht en alle toolnamen](https://github.com/robbertvdzon/robberts-assistent/blob/main/docs/mcp-bedieningsoverzicht.md).
- [Bouw- en aansluitstatus](https://github.com/robbertvdzon/robberts-assistent/blob/main/docs/directe-mcp-voortgang.md).
- [Volledig bedieningsplan](https://github.com/robbertvdzon/robberts-assistent/blob/main/docs/bediening-en-native-sessies-2026-12-05.md).
- [OpenShift-inventaris](https://github.com/robbertvdzon/robberts-assistent/blob/main/docs/openshift-software-2026-12-05.csv).
- [Projectcatalogus](../assistant-catalog/projects.json) en rootinstructies zijn op beide Macs beschikbaar.
- [Databasegrenzen](assistant-database-inspection.md), [Argo-account](assistant-argocd-control.md) en private routes/RBAC zijn centraal geversioneerd.

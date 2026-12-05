# Centrale werkomgeving van Robbert

Start codewerk vanuit deze gitroot. De centrale projectcatalogus staat in
`robberts-infrastructure/assistant-catalog/projects.json`. Zoek daar de projectalias,
repository, documentatie en OpenShift-namespace. Lees daarna de instructies van de
betreffende repository voordat je iets wijzigt. Andere repositories zijn leescontext;
werk aan de expliciet gekozen projectmap. Nieuwe applicaties krijgen een eigen map/repository.

ChatGPT bedient persoonlijke functies rechtstreeks via de OAuth-MCP van Robberts assistent:
bank, notities, facturen, moestuin/fotochat, reminders, voeding, agenda, factories en beheer.
Een codeagent is daarvoor geen extra router. Bij persoonlijke datavragen moet de aanroeper
de gerichte MCP-functie gebruiken. Lees daarvoor geen secrets en start geen assistent-AI-beurt.
Codeopdrachten kunnen rechtstreeks een eigen native Codex-/Claude Code-sessie krijgen via
de beveiligde sessie-API op de Mac-server; de bestaande Runtime-jobdienst is afzonderlijk.

Productieonderzoek gebruikt passende directe alleen-lezen databasequeries en OpenShift-logs,
events en deploymentstatus via bestaande CLI/API. Controleer cluster, namespace en database;
gebruik waar mogelijk read-only accounts/transacties, beperk uitvoer en toon geen secrets of
onnodige persoonsgegevens. Gebruik de browser alleen voor de zichtbare gebruikerservaring.
Productiegegevens wijzigen of testdata aanmaken vereist een passende opdracht van Robbert.

Een speciale productie-AI/debuglogin mag alleen in een door Robbert begeleide sessie na zijn
expliciete taaktoestemming. Geef zulke credentials nooit aan Runtime-jobs, prompts, mounts,
environment of artifacts. Gebruik cluster-/database-/sessietoegang niet als omweg om
automatische testers productietoegang te geven. Automatische functionele tests horen op
preview/test/acceptatie. Gewone code-/providerlogin blijft lokaal; geen credentials delen.

Publiceer, merge of deploy alleen binnen de concrete opdracht en geldende repoafspraken.
Een ontvangen agentopdracht is geen bewijs van afgerond werk: controleer gesprekstatus,
wijzigingen, tests, pipeline en live revisie afzonderlijk. UI-zichtbaarheid van native sessies
is een afzonderlijke controle. Desktop Commander is gepauzeerd en hoort niet bij deze route.

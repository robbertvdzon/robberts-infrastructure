# Centrale assistentcatalogus

`projects.json` is de eerste inventaris van de lokale Git-repositories. De
catalogus is het startpunt voor ChatGPT, robberts-assistent, Codex en Claude:
projectalias, repository, documentatie en waar geverifieerd de namespace/website.
Het bestand bevat geen credentials en verleent zelf geen toegangsrechten.

Het actuele ontwerp staat in `robberts-assistent/docs/bediening-en-native-sessies-2026-12-05.md`,
met de bouw-/aansluitstatus in `docs/directe-mcp-voortgang.md` van die repo.
De daadwerkelijk uitgevoerde productiecontroles staan in
[de verificatie van 5 december](../docs/mcp-productieverificatie-2026-12-05.md).

## Verspreiding

- Catalogus v2 bevat op 5 december 2026 geverifieerde project-/namespacekoppelingen. Het is
  geen onbeperkte toegangsgrant: echte RBAC en doelappauthenticatie blijven apart.
- Op 13 december 2026 is `budget` toegevoegd (namespace `budget`, website budget.vdzonsoftware.nl).
  Die repository is nog niet op de MacBook-server gekloond.
- `sync_backend.py --check` vergelijkt de volledige backendkopie en de beperkte GitHub-repolijst
  van Software Factory. Zonder `--check` werkt het script beide kopieën bij. Commit wijzigingen
  in de betrokken repositories samen; scripts lezen of schrijven geen credentials.
- `AGENTS.template.md` bevat de stabiele verwijzing naar deze centrale bron en de persoonlijke
  productieafspraken. `install_root_instructions.py --root ~/git --apply` installeert `AGENTS.md`
  en `CLAUDE.md` alleen als ze ontbreken. Bestaande afwijkende instructies worden nooit overschreven.
- De rootinstructies zijn op de werklaptop geïnstalleerd. Op de MacBook-server zijn alle zestien
  catalogusrepositories gekloond of bestaande checkouts ongewijzigd behouden. Dezelfde roottemplate is ook op de server geïnstalleerd; geen secrets of lokale gebruikers-
  wijzigingen worden tussen computers gekopieerd. Git-main is de gepubliceerde codebasis;
  een lokale on-gecommitte wijziging op een andere laptop is geen gedeelde toestand.
- Native sessies op de server starten via de zelfstandige mTLS REST-adapter in Agent Runtime
  (`native-sessions/README.md`), buiten de bestaande Runtime-jobdienst. Voor persoonlijke
  gegevens gebruikt ChatGPT de gerichte OAuth-MCP-tools van de assistent, zonder codeagentrouter.

## Desktop Commander op de MacBook-server

Op 2 december 2026 zijn Node.js 24 en Desktop Commander Remote 0.3.4 geïnstalleerd
onder de gebruiker `robbert`. De LaunchAgent `nl.vdzon.desktop-commander` is
geïnstalleerd en gestart, met werkmap `/Users/robbert/git`, `RunAtLoad` en
`KeepAlive`. De apparaatverificatie is niet bevestigd. Robbert heeft gevraagd
verder werk aan Desktop Commander te pauzeren.

De LaunchAgent start na gebruikerslogin, ook na opnieuw opstarten en inloggen.
Er is geen reboot uitgevoerd en geen garantie voor starten vóór login. FileVault,
automatisch inloggen en andere beveiligingsinstellingen zijn niet aangepast.
Bij die historische Desktop Commander-installatie zijn Agent Runtime en zijn LaunchAgent niet gewijzigd.
De afzonderlijke native agentservice is later toegevoegd; zie de productiecontrole van 5 december.

De template in deze map beschrijft de geïnstalleerde configuratie. Vervang
`__HOME__` voor gebruik. Logbestanden en de plist horen alleen voor de eigenaar
leesbaar te zijn. Desktop Commander bewaart zijn eigen devicecredentials lokaal;
die horen niet in Git of in deze catalogus.

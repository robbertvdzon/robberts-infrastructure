# Centrale assistentcatalogus — werk in uitvoering

`projects.json` is de eerste inventaris van de lokale Git-repositories. De
catalogus is het startpunt voor ChatGPT, robberts-assistent, Codex en Claude:
projectalias, repository, documentatie en waar geverifieerd de namespace/website.
Het bestand bevat geen credentials en verleent zelf geen toegangsrechten.

Het volledige ontwerp en de implementatie-/MCP-overdracht staan in
`robberts-assistent/docs/assistent-platform-plan.md` en
`robberts-assistent/docs/mcp-overdracht.md`, op de werkbranch
`ai/assistent-platform-wip` van die repository.

## Huidige grenzen

- De catalogus is nog geen complete, live geverifieerde infrastructuurinventaris.
- De backend heeft een eerste kopie in `src/main/resources/assistant-catalog.json`.
  Automatische synchronisatie/versiecontrole moet nog worden toegevoegd. Bij een
  wijziging moeten bron en kopie voorlopig samen bijgewerkt worden.
- De instructieverwijzingen in `~/git/AGENTS.md` en `~/git/CLAUDE.md` zijn nog niet
  geïnstalleerd. De catalogus is nog niet op de MacBook-server uitgerold.
- Projectcode op de MacBook-server moet nog worden gecloned; daar stonden bij
  inspectie vooral bestaande tuinprojecten en Agent Runtime.

## Desktop Commander op de MacBook-server

Op 2 december 2026 zijn Node.js 24 en Desktop Commander Remote 0.3.4 geïnstalleerd
onder de gebruiker `robbert`. De LaunchAgent `nl.vdzon.desktop-commander` is
geïnstalleerd en gestart, met werkmap `/Users/robbert/git`, `RunAtLoad` en
`KeepAlive`. De apparaatverificatie is niet bevestigd. Robbert heeft gevraagd
verder werk aan Desktop Commander te pauzeren.

De LaunchAgent start na gebruikerslogin, ook na opnieuw opstarten en inloggen.
Er is geen reboot uitgevoerd en geen garantie voor starten vóór login. FileVault,
automatisch inloggen en andere beveiligingsinstellingen zijn niet aangepast.
Agent Runtime en zijn LaunchAgent zijn niet gewijzigd.

De template in deze map beschrijft de geïnstalleerde configuratie. Vervang
`__HOME__` voor gebruik. Logbestanden en de plist horen alleen voor de eigenaar
leesbaar te zijn. Desktop Commander bewaart zijn eigen devicecredentials lokaal;
die horen niet in Git of in deze catalogus.

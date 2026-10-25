# Toegang & credentials

Twee niveaus. Alles wat automatisch draait (Claude Code, tester/refiner-
agent-containers, de Telegram-assistent) gebruikt het lage niveau. Het hoge
niveau is voor Robbert zelf, met de hand, alleen bij install of ArgoCD-
bootstrap.

## Niveau 1: break-glass admin (1Password, alleen handmatig)

**Credential**: de `kubeadmin`-wachtwoord / het `system:admin`-kubeconfig dat
de OpenShift-installer genereert (`~/okd-sno/sno/auth/kubeconfig` en
`kubeadmin-password`). Niets om "op te zetten" — dit bestaat al na elke
install, alleen de discipline eromheen is nieuw:

- **Nooit** in een repo's `secrets.env` of als default `KUBECONFIG` van een
  terminal-sessie.
- Zet de inhoud van `kubeadmin-password` (en eventueel het hele
  `kubeconfig`-bestand als bijlage) in **1Password** na elke install of
  credential-rotatie. Zie onderaan voor de huidige waarden om over te typen.
- Gebruik alleen voor:
  1. **Initiële cluster-install** (kubeadmin ontstaat automatisch bij de
     install, niets te doen behalve backuppen).
  2. **ArgoCD/Sealed-Secrets/storage (her)bootstrappen** — `deploy/bootstrap.sh`
     in `personal-news-feed-by-claude-code`, en
     `scripts/machineconfig/apply-machineconfigs.sh` in deze repo. Dit kán
     niet met minder rechten: OLM-operators installeren, SCC's toekennen en
     ConfigMaps van system-namespaces patchen is inherent cluster-admin-werk
     (en ArgoCD kan zichzelf niet installeren — chicken-and-egg).

Na zo'n sessie: `export KUBECONFIG=...` weer uitzetten / nieuwe shell openen
zodat je niet per ongeluk verder werkt met het admin-account.

## Niveau 2: `claude-agent` (alleen lezen)

**Credential**: ServiceAccount `claude-agent` in namespace `agent-access`
(manifests in [`../manifests/agent-access/`](../manifests/agent-access/)),
gebonden aan:

- de ingebouwde ClusterRole **`view`** (get/list/watch op zo goed als alles,
  **expliciet geen Secrets** — dat is een bewuste Kubernetes-designkeuze,
  niet iets wat wij hebben aangepast)
- een kleine aanvullende ClusterRole `agent-extra-view` (MachineConfig,
  MachineConfigPool, ClusterOperator, ArgoCD Applications/ApplicationSets —
  dingen die niet gegarandeerd aggregeren naar `view`)

De vroegere namespace-verwijderrechten zijn op 2026-09-15 verwijderd nadat live was bewezen dat
`argocd:preview-reconciler` de volledige lifecycle zelfstandig afhandelt. De aparte
`software-factory:sf-preview-cleanup`-identiteit behoudt eveneens haar opruimrechten.

**Verificatie**: de live canary `sf-test-pr-5` bleef behouden met een open PR en werd na sluiting,
vijf observaties en 737 seconden door de reconciler verwijderd. Ook 22 oude gesloten
Robberts Assistent-previews zijn gecontroleerd overgenomen en verwijderd. Productienamespaces
zijn niet aangeraakt. `claude-agent` mag logs/status lezen en geen secrets, pods of namespaces
verwijderen. Agent Runtime mount deze clustercredential niet.

**Waar gebruikt**: uitsluitend begeleid clusteronderzoek of expliciet beheerde services.
De oude beschrijving van credentialmounts in `DockerAgentRuntime.kt` is vervangen door de
afgeschermde Agent Runtime v2-uitvoering; geen persoonlijke kubeconfig of breed profiel in jobs.

**Rotatie**: het token verloopt niet (legacy SA-token-secret, bewust — dit is
een langlevende tool-credential). Bij lek/rotatie: verwijder
`agent-access/claude-agent-token` Secret + `oc apply -k manifests/agent-access/`
opnieuw (nieuwe token), en herbouw het kubeconfig-bestand (zie het script
hieronder). Dit hoeft NIET gebackupt te worden zoals de sealed-secrets-key —
het is zo opnieuw te genereren, geen dataverlies bij kwijtraken.

## Het `kubeconfig-agent-readonly`-bestand (opnieuw) genereren

Dit bestand is géén install-artefact — het is een handmatig samengesteld
kubeconfig dat het `claude-agent`-SA-token + cluster-CA bundelt. Het staat op
`~/okd-sno/sno/auth/kubeconfig-agent-readonly` (een **bestand**, niet een map —
`SF_KUBECONFIG` in `software-factory/secrets.env` wijst precies hiernaar, en de
software-factory mount dit als enkel bestand in de agent-container; een
verkeerd/ontbrekend pad wordt door Docker een lege map → `oc` in de container
kapot).

Vereist: ingelogd met het **admin**-account (`~/okd-sno/sno/auth/kubeconfig`)
én `oc apply -k manifests/agent-access/` al gedraaid (SA + token-Secret bestaan).

```bash
export KUBECONFIG=~/okd-sno/sno/auth/kubeconfig   # admin
SA_NS=agent-access
SECRET=claude-agent-token
OUT=~/okd-sno/sno/auth/kubeconfig-agent-readonly

SERVER=$(oc whoami --show-server)                 # https://api.sno.lab.vdzon.com:6443
TOKEN=$(oc get secret "$SECRET" -n "$SA_NS" -o jsonpath='{.data.token}' | base64 -d)
oc get secret "$SECRET" -n "$SA_NS" -o jsonpath='{.data.ca\.crt}' | base64 -d > /tmp/agent-ca.crt

rm -f "$OUT"
oc config set-cluster sno --server="$SERVER" \
   --certificate-authority=/tmp/agent-ca.crt --embed-certs=true --kubeconfig="$OUT"
oc config set-credentials claude-agent --token="$TOKEN" --kubeconfig="$OUT"
oc config set-context claude-agent --cluster=sno --user=claude-agent \
   --namespace=default --kubeconfig="$OUT"
oc config use-context claude-agent --kubeconfig="$OUT"
rm -f /tmp/agent-ca.crt
```

Verifieer (moet exact dit geven):
```bash
KUBECONFIG=~/okd-sno/sno/auth/kubeconfig-agent-readonly oc whoami
# system:serviceaccount:agent-access:claude-agent
oc auth can-i delete projects   --kubeconfig=$OUT   # yes  (de bewuste uitzondering)
oc auth can-i get secrets -n software-factory --kubeconfig=$OUT   # no
```

## Bij een reinstall

1. Na stap 3 van [disaster-recovery-playbook.md](disaster-recovery-playbook.md)
   (ArgoCD/Sealed-Secrets/storage-bootstrap, met het **admin**-account):
   ```bash
   oc apply -k manifests/agent-access/
   ```
2. Het `kubeconfig-agent-readonly`-bestand opnieuw genereren met het recept
   hierboven (100% herhaalbaar vanuit de manifests; het `build-okd-sno.sh`
   genereert dit bestand NIET, dat moet je zelf doen).
3. `SF_KUBECONFIG` in `software-factory/secrets.env` blijft hetzelfde pad
   wijzen (`~/okd-sno/sno/auth/kubeconfig-agent-readonly`) — alleen de
   inhoud van dat bestand is nieuw na een reinstall.
4. Hetzelfde geldt voor `kubeconfig-preview-cleanup` (zie hieronder) — ook
   dat bestand moet je na een reinstall opnieuw genereren, `root-apps`
   herstelt alleen de ServiceAccount + token-Secret op het cluster, niet het
   lokale bestand.

## Niveau 3: `sf-preview-cleanup` (aparte identity, alleen namespace-delete)

**Credential**: ServiceAccount `sf-preview-cleanup` in namespace
`software-factory` (manifest in
[`../manifests/root-app/apps/sf-preview-cleanup-rbac.yaml`](../manifests/root-app/apps/sf-preview-cleanup-rbac.yaml)),
gebonden aan een eigen ClusterRole met **alleen** `get/list/delete` op
`namespaces` en op `projects.openshift.io` — geen secrets, pods, deployments,
niets anders. Bewust los van `claude-agent` (niveau 2): die twee identities
mogen niet gedeeld worden, dit is puur voor
`OcPreviewEnvironmentCleaner.kt` (software-factory) dat na een merge/
re-implement `oc delete project <pnf-pr-N>` draait. Zie de commentaren in het
manifest voor de achtergrond (de 29 verweesde `pnf-pr-*`-namespaces, zie
[cluster-inventory.md](cluster-inventory.md) §8).

**Waar gebruikt**: `SF_PREVIEW_CLEANUP_KUBECONFIG` in
`software-factory/secrets.env` wijst naar
`~/okd-sno/sno/auth/kubeconfig-preview-cleanup/kubeconfig`.

**Het bestand (opnieuw) genereren** — zelfde patroon als
`kubeconfig-agent-readonly` hierboven, maar tegen de `sf-preview-cleanup`-SA
in namespace `software-factory`. Vereist: ingelogd met het **admin**-account
én `oc apply -f manifests/root-app/apps/sf-preview-cleanup-rbac.yaml` (of een
volledige ArgoCD-sync) al gedraaid.

```bash
export KUBECONFIG=~/okd-sno/sno/auth/kubeconfig   # admin
SA_NS=software-factory
SECRET=sf-preview-cleanup-token
OUT_DIR=~/okd-sno/sno/auth/kubeconfig-preview-cleanup
OUT="$OUT_DIR/kubeconfig"
mkdir -p "$OUT_DIR"

SERVER=$(oc whoami --show-server)                 # https://api.sno.lab.vdzon.com:6443
TOKEN=$(oc get secret "$SECRET" -n "$SA_NS" -o jsonpath='{.data.token}' | base64 -d)
oc get secret "$SECRET" -n "$SA_NS" -o jsonpath='{.data.ca\.crt}' | base64 -d > /tmp/sf-preview-cleanup-ca.crt

rm -f "$OUT"
oc config set-cluster sno --server="$SERVER" \
   --certificate-authority=/tmp/sf-preview-cleanup-ca.crt --embed-certs=true --kubeconfig="$OUT"
oc config set-credentials sf-preview-cleanup --token="$TOKEN" --kubeconfig="$OUT"
oc config set-context sf-preview-cleanup --cluster=sno --user=sf-preview-cleanup \
   --namespace=software-factory --kubeconfig="$OUT"
oc config use-context sf-preview-cleanup --kubeconfig="$OUT"
rm -f /tmp/sf-preview-cleanup-ca.crt
chmod 600 "$OUT"
```

Verifieer (moet exact dit geven):
```bash
KUBECONFIG=~/okd-sno/sno/auth/kubeconfig-preview-cleanup/kubeconfig oc whoami
# system:serviceaccount:software-factory:sf-preview-cleanup
oc auth can-i delete projects -n software-factory   --kubeconfig=$OUT   # yes
oc auth can-i get secrets -n software-factory --kubeconfig=$OUT   # no
```

**Rotatie**: zelfde als `kubeconfig-agent-readonly` — het token verloopt
niet, bij lek/rotatie verwijder je de `sf-preview-cleanup-token` Secret,
laat ArgoCD 'm herscheppen (of `oc apply -f
manifests/root-app/apps/sf-preview-cleanup-rbac.yaml`), en herbouw het
bestand met het recept hierboven.

## MacBook-server via SSH

De Agent Runtime-worker `robbert-macbook-server` draait op de aparte MacBook-server.
Robbert gebruikt hiervoor `ssh robbert@192.168.178.152` op het thuisnetwerk.
De OpenShift-server en de MacBook-worker worden afzonderlijk bijgewerkt: een push naar
Agent Runtime bouwt images en rolt de centrale server via GitOps uit, maar vervangt niet
automatisch de lokale worker-JAR of `properties.env` op deze MacBook.

### Wachtwoordloze toegang vanaf Robberts werk-MacBook

Op 25 oktober 2026 is op de werk-MacBook een aparte Ed25519-sleutel voorbereid:
`~/.ssh/macbook-server`, met de publieke helft `~/.ssh/macbook-server.pub`.
De private sleutel staat uitsluitend lokaal, met mode 0600 en zonder passphrase voor
onbeheerde SSH-verbindingen vanaf dit gebruikersaccount. Kopieer hem nooit naar Git,
agentjobs of artifacts. Op een andere laptop hoort een eigen sleutel.

Deze lokale instelling in `~/.ssh/config` laat zowel de alias als het directe IP dezelfde
sleutel gebruiken:

```sshconfig
Host macbook-server 192.168.178.152
    HostName 192.168.178.152
    User robbert
    IdentityFile ~/.ssh/macbook-server
    IdentitiesOnly yes
```

De server accepteerde op dat moment de bestaande sleutels nog niet. Robbert installeert de
nieuwe publieke sleutel eenmalig met dit commando op de werk-MacBook:

```bash
ssh-copy-id -i ~/.ssh/macbook-server.pub robbert@192.168.178.152
```

Voer het serverwachtwoord alleen in de lokale terminal in, nooit in een chat of bestand.
Controleer bij een nieuwe hostkeyvraag eerst de fingerprint via de server zelf. `ssh-copy-id`
voegt de publieke sleutel toe aan `~/.ssh/authorized_keys` op de server; het vervangt niet
de bestaande sleutels en schakelt wachtwoordlogin niet uit.

Daarna moet deze controle zonder wachtwoordprompt slagen:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 macbook-server 'hostname; sw_vers -productVersion'
```

Zolang deze controle niet geslaagd is, geldt de toegang als voorbereid, niet als geverifieerd.
Gebruik voor agentonderzoek `BatchMode=yes`, zodat een ontbrekende sleutel niet ongemerkt
op een wachtwoordprompt blijft hangen. Agents mogen geen wachtwoorden opvragen in chat.

### Agent Runtime-worker controleren en bijwerken

Verifieer na inloggen eerst de hostname en de werkelijke locatie van de `agent-runtime`-
checkout; het pad op de werk-MacBook bewijst niet het pad op de server. Controleer branch,
commit, lokale wijzigingen en actieve jobs voordat je de worker bijwerkt. Lees credential-
bestanden uitsluitend programmatisch als dat nodig is en toon nooit hun waarden.

De Agent Runtime-README beschrijft bouwen en installeren met Java 21 en
`deploy/macos/install-worker-launch-agent.sh`. De installer herstart de worker. Installeer
na afronding van actieve jobs, tenzij Robbert onderbreken voor de betreffende taak autoriseert.
Voor Mistral zijn op deze server `AR_MISTRAL_API_KEY` (de Vibe-abonnementskey) en
`AR_MISTRAL_MODELS=glm-5-3` in het owner-only `properties.env` nodig. Een lokale key op de
werk-MacBook configureert de server niet automatisch.

SSH-toegang geeft geen impliciete toestemming om productieapplicatiedata te wijzigen of
productie-logincredentials aan automatische Agent Runtime-tests mee te geven. De bestaande
afspraken voor read-only productieonderzoek blijven gelden.

### Geverifieerd op 25 oktober 2026

Wachtwoordloze toegang vanaf de werk-MacBook is bevestigd met `BatchMode=yes`.
De server meldt hostname `Macbook-server.local`; de workercheckout staat op
`/Users/robbert/git/agent-runtime`. De LaunchAgent heet
`nl.vdzon.agent-runtime.worker` en registreert worker-ID `robbert-macbook-server`.
Java 21 staat onder `/Library/Java/JavaVirtualMachines/temurin-21.jdk/Contents/Home`;
Maven is `/opt/homebrew/bin/mvn`. Een niet-interactieve SSH-shell had `rg` niet in PATH;
gebruik daar beschikbare standaardtools of stel PATH expliciet in.

Voor de Mistral-integratie is de checkout bijgewerkt tot release `d61ea19` (met
release-pin `df5081c`) en is de worker gebouwd. De bestaande Vibe-abonnementskey
is via de versleutelde SSH-verbinding rechtstreeks in het lokale 0600-configbestand
geplaatst; hij staat niet in Git of deze documentatie.

De bijgewerkte worker is daarna via de LaunchAgent herstart en biedt aantoonbaar
`mistral/glm-5-3/SUBSCRIPTION/STRUCTURED_GENERATION` aan. Een synthetische proef met
het gepubliceerde execution-image op de MacBook-server gaf exit 0, het schema-geldige
resultaat `{"ok":true}` en volledige usage voor één modelaanroep. Er is daarbij geen
productiezoekopdracht of productieapplicatielogin gebruikt.

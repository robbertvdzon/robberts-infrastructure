# Begrensde verbindingen voor Robberts assistent

Deze GitOps-map beheert de privé-LAN HTTPS-routes naar HKH, Personal News Feed en
Product Factory, de publieke ingress-CA in de assistentnamespace en de expliciete
namespacebindingen voor workload-/logonderzoek. Gewone Google-login en approllen blijven
vereist. Geen AI/debugtoken en geen versoepeling van de doelappauthenticatie.

De assistentbackend gebruikt haar eigen ServiceAccount; de brede `claude-agent`-identity
wordt niet hergebruikt. Alleen get/list op pods, logs, events, services, PVC's,
deployments, statefulsets, daemonsets, replicasets, jobs en cronjobs in de genoemde
namespaces. Geen secrets, ConfigMaps, exec, port-forward, writes of nieuwe previews.
Een afzonderlijke clusterrol leest uitsluitend namespacemetadata. De bestaande cluster-healthrol blijft alleen clusterversions/clusteroperators lezen.

De modelgerichte leeslaag geeft een beperkter resultaat dan Kubernetes zelf: status,
namen, images en begrensde logs, geen resource-specs/environment/command arguments.
Logs zijn onbetrouwbare data en kunnen persoonsgegevens bevatten. Vraag alleen de
relevante namespace/pod op; de backend filtert bekende secretpatronen best effort.

Routes gebruiken de normale edge-TLS van de private cluster-ingress. De laatste hop
van ingress naar appservice volgt het bestaande HTTP-clusterpatroon. Er is geen nieuwe
publieke Cloudflare-route of routerportforward aangemaakt. Het CA-bestand is publiek;
private ingresskeys staan niet in deze repository. Bij ingress-CA-rotatie moet ook deze
ConfigMap worden bijgewerkt.

Op 5 december 2026: server-side dry run geslaagd en resources toegepast voor live
koppelingstests. Normale Google-login plus lees-API gaf bij alle drie de apps HTTP200.
Onder de assistent-SA: pods/log lezen toegestaan; secrets lezen, pods/exec en deployments
patchen geweigerd. De Application neemt het beheer over na merge naar main.

Argo CD-mutaties en databaseleesaccounts vallen buiten deze RBAC-map en hebben ieder
hun eigen beperkte credentials/contract nodig; deze rol verleent die mogelijkheden niet.

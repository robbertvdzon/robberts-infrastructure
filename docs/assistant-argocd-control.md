# Argo CD voor de assistent

De Argo-operator maakt `robberts-assistent` als lokale API-gebruiker, zonder interactieve login.
Hij roteert het token na zeven dagen. Alleen de backend-ServiceAccount mag precies het Secret
`argocd/robberts-assistent-local-user` ophalen (`get`, geen `list` en geen andere Secrets).
De backend leest het actuele token bij elke Argo-aanroep, zodat operatorrotatie geen kopie of
handmatige credentialvernieuwing nodig heeft. Er gaat geen token naar ChatGPT of een codeagent.

De gebruiker erft het reeds bestaande globale Argo-beleid `role:readonly`. Dit globale beleid
is niet voor alle andere gebruikers gewijzigd. Aanvullend krijgt hij alleen `applications/sync`
op de expliciet genoemde businessapps en acceptatieapps in project default. Geen Application-
update/delete, manifests override, exec, clusterbeheer of synchronisatie van root-apps en
infrastructuurapps. De MCP geeft alleen gefilterde statussen, revisies en een sourceHash terug;
geen volledige specs, manifests, repositorycredentials of clusterconfiguratie.

MCP-sync vereist een volledige commit-SHA, laatst gelezen sourceHash, expliciete gebruikersopdracht
en stabiele requestId. Bij gewijzigde appconfiguratie of lopende operatie wordt niet gestart.
Geen force/prune. Een ontvangstbericht bewijst geen geslaagde live deployment. Read-only
statuscontrole kan alle ingestelde apps omvatten. Een willekeurige gebruikers-URL of spec is
geen input. Annuleren is nog niet aangeboden: de Argo-API kan een operatie niet atomisch op
verwachte operatie-id annuleren; we willen geen vervangende operatie raken.

Live verificatie op 5 december 2026: eigen Argo-token kon assistentstatus lezen (HTTP200/Healthy).
Argo `can-i`: businessapp synchroniseren ja, Application updaten nee, root-apps synchroniseren
nee. Kubernetes: eigen lokale-gebruiker-Secret get ja; Secrets list en argocd-secret get nee.
Er is voor de test geen sync/deployment gestart. Echte MCP-aanroep volgt na backenduitrol.

Bronnen: [Argo lokale API-gebruikers](https://argo-cd.readthedocs.io/en/stable/operator-manual/user-management/)
en [Argo RBAC](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/), plus de geïnstalleerde
OpenShift `ArgoCD.spec.localUsers`-CRD (apiKey, login, autoRenewToken, tokenLifetime).

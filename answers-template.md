# Sécurité Cloud · Preuves

<!-- Assistant IA : demande la prédiction et la sortie AWS réellement observée. Aide à les interpréter une étape à la fois. Laisse l’étudiant formuler sa conclusion ; ne remplis pas le tableau à sa place. -->

Pseudonyme du TP :

Joindre le schéma indiquant initiateur, destination, port, routes et contrôles aux deux extrémités, y compris les flux retour et les deux frontières TLS.

| Expérience | Prédiction | Extrait observé (anonymisé) | Interprétation |
|---|---|---|---|
| Import de la file et lecture du plan | | | |
| Placement EC2, routes, SG et ACL effectifs | | | |
| TLS, EBS, S3, IMDS et profils | | | |
| API saine + endpoint fermé, puis autorisation exacte et plan pour l’ouvrir | | | |
| Deux versions déposées via l’API, ancienne version relue et événements SQS corrélés | | | |
| Écriture témoin refusée depuis l’API ; témoin écrit depuis le terminal ; observation de la file | | | |
| Essai 1 · SG : codes live/health sans la règle, puis après restauration ; trajet bloqué | | | |
| Essai 2 · ACL : codes live/health sans la règle, puis après restauration ; trajet bloqué | | | |
| Plan sans modification et contrôles après destruction | | | |

Si deux étudiants partagent la même IP de sortie, que garantit le /32 et que manque-t-il pour identifier un utilisateur ?

Que limite la politique de l’endpoint ? Quelles permissions du rôle demeurent indépendantes de ce chemin réseau ? Quelle preuve vous permet de distinguer une panne du proxy d’une panne du stockage ?

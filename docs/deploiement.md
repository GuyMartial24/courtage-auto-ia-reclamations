# Déploiement sur le VPS

| | PC | VPS |
|---|---|---|
| Machine | Windows, Docker Desktop | Ubuntu ARM, dossier `~/Projets_en_Production/courtage-auto-ia-reclamations` |
| Accès à l'éditeur n8n | http://localhost:5679 | tunnel SSH, puis http://localhost:5679 |
| Accès public | aucun | `https://courtage-auto-demo.duckdns.org`, uniquement les chemins de webhooks et de formulaires |

## Architecture réseau sur le VPS

```
Internet --443--> Caddy (k3s, namespace murmetric)
                    |  /webhook/*, /form/*, /webhook-waiting/*, /form-waiting/*
                    v
                  10.0.0.116:5679 --> conteneur n8n (port 5678)
                    tout autre chemin : 404 (l'éditeur n'est pas exposé)
```

Le port 5679 n'est ouvert que sur l'IP privée. Il doit rester fermé dans la Security List du cloud : Docker contourne le pare-feu iptables d'Ubuntu.

## Première installation

```bash
cd ~/Projets_en_Production
git clone https://github.com/GuyMartial24/courtage-auto-ia-reclamations.git
cd courtage-auto-ia-reclamations
cp .env.example .env
nano .env        # mots de passe générés + valeurs « VPS »
docker compose up -d
curl -s http://10.0.0.116:5679/healthz; echo     # attendu : {"status":"ok"}
```

## Accès à l'éditeur depuis le PC

```powershell
ssh -L 5679:10.0.0.116:5679 ubuntu@<ip-du-vps>
```

Puis ouvrir http://localhost:5679 dans le navigateur du PC.

## Reverse proxy (Caddy dans k3s)

Bloc ajouté au Caddyfile de la ConfigMap `caddy-config` (namespace `murmetric`) :

```
courtage-auto-demo.duckdns.org {
    @public path /webhook/* /form/* /webhook-waiting/* /form-waiting/*
    handle @public {
        reverse_proxy 10.0.0.116:5679
    }
    handle {
        respond 404
    }
}
```

Application :

```bash
sudo kubectl -n murmetric edit configmap caddy-config
sudo kubectl -n murmetric rollout restart deployment caddy
```

## Mise à jour

```bash
git pull
docker compose up -d
```

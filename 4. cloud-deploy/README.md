# Cloud

### 1) Création des comptes

Créez (ou connectez-vous à) vos comptes sur les plateformes cloud suivantes :

- **Grafana Cloud** : [https://grafana.com/auth/sign-in/](https://grafana.com/auth/sign-in/)
    
- **InfluxDB Cloud** : [https://cloud2.influxdata.com/](https://cloud2.influxdata.com/)
    

> Astuce : utilisez la même adresse mail pour les deux services, ça simplifie la gestion des accès et des notifications.

---

## InfluxDB Cloud

### 2) Création de l’organisation et du bucket

Dans **InfluxDB Cloud** :

1. Créez une **Organisation** nommée : **`IOT-PROJECT`**
    
2. Créez un **Bucket** nommé : **`IOT`**
    

> Remarque : vous pourrez ensuite choisir une durée de rétention. Si vous ne savez pas quoi mettre, laissez la valeur par défaut pour commencer.

### 3) Génération des Tokens API

Générez **3 tokens** (avec les droits nécessaires sur le bucket **IOT**) afin de séparer clairement les usages :

- **Token 1 — Grafana** : utilisé uniquement par Grafana pour **lire** les données (lecture seule idéalement).
    
- **Token 2 — Script Python THINGY** : utilisé par le script qui envoie les données de la carte **THINGY** vers InfluxDB (écriture).
    
- **Token 3 — Script Python ARDUINO** : utilisé par le script qui envoie les données des cartes **ARDUINO** vers InfluxDB (écriture).
    

> Bonne pratique : nommez vos tokens de façon explicite (ex : `token-grafana-read`, `token-thingy-write`, `token-arduino-write`) et stockez-les dans un endroit sûr (variables d’environnement, fichier `.env`, gestionnaire de secrets).

---

## Grafana Cloud

### 4) Ajouter InfluxDB comme Data Source

Dans **Grafana Cloud** :

1. Allez dans **Connections > Data Sources**
    
2. Ajoutez **InfluxDB** comme source de données
    
3. Configurez la Data Source avec les paramètres de votre base InfluxDB, notamment :
    
    - **URL** (endpoint InfluxDB Cloud)
        
    - **Organization** : `IOT-PROJECT`
        
    - **Bucket** : `IOT`
        
    - **Token** : utilisez le **Token 1 — Grafana**
        
    - **Query language** : Flux (si votre datasource est configurée en Flux)
        

> Conseil : utilisez le bouton **“Save & test”** pour valider immédiatement que Grafana arrive à interroger InfluxDB.

---

## Dashboards Grafana

### 5) Création des graphiques

Créez un **Dashboard** puis ajoutez 4 panels (1 par mesure). Pour chaque panel, utilisez la requête correspondante :

**AIR_PRESS**

```flux
from(bucket: "IOT")
  |> range(start: -6h)
  |> filter(fn: (r) => r.type == "str(AIR_PRESS)")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
```

**TEMP**

```flux
from(bucket: "IOT")
  |> range(start: -6h)
  |> filter(fn: (r) => r.type == "str(TEMP)")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
```

**HUMID**

```flux
from(bucket: "IOT")
  |> range(start: -6h)
  |> filter(fn: (r) => r.type == "str(HUMID)")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
```

**AIR_QUAL**

```flux
from(bucket: "IOT")
  |> range(start: -6h)
  |> filter(fn: (r) => r.type == "str(AIR_QUAL)")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
```

> Précision importante : l’agrégation (`aggregateWindow`) lisse les valeurs (moyenne par minute) pour un affichage plus lisible et moins “bruité”.

---

## Alerting Grafana

### 6) Création des règles d’alerte

Une fois les dashboards en place, vous pouvez créer des alertes dans :  
**Alerts & IRM > Alerting > Alert rules**

Le principe : chaque règle récupère la **dernière valeur** sur une fenêtre récente (ici `-10m`), puis vous définissez une condition de seuil.

Voici les requêtes **et** les seuils à appliquer :

### TEMP — seuil entre **10°C et 35°C**

```flux
from(bucket: "IOT")
  |> range(start: -10m)
  |> filter(fn: (r) => r.type == "str(TEMP)" or r.type == "TEMP")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> last()
```

- Alerte si **< 10** ou **> 35**
    

### HUMID — seuil entre **20% et 80%**

```flux
from(bucket: "IOT")
  |> range(start: -10m)
  |> filter(fn: (r) => r.type == "str(HUMID)" or r.type == "HUMID")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> last()
```

- Alerte si **< 20** ou **> 80**
    

### AIR_PRESS — seuil entre **95000 Pa et 105000 Pa**

```flux
from(bucket: "IOT")
  |> range(start: -10m)
  |> filter(fn: (r) => r.type == "str(AIR_PRESS)" or r.type == "AIR_PRESS")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> last()
```

- Alerte si **< 95000** ou **> 105000**
    

### AIR_QUAL — seuil **inférieur à 250**

```flux
from(bucket: "IOT")
  |> range(start: -10m)
  |> filter(fn: (r) => r.type == "str(AIR_QUAL)" or r.type == "AIR_QUAL")
  |> map(fn: (r) => ({ r with _value: float(v: r._value) }))
  |> last()
```

- Alerte si **> 250** (puisque “doit rester inférieur à 250”)
    

> Détail utile : le `or r.type == "TEMP"` (et autres) permet de couvrir les cas où vos scripts écrivent parfois `TEMP` sans le `str(...)`.

---

## Notifications (Email)

### 7) Configurer l’envoi des alertes

En plus des règles, vous pouvez configurer le canal de notification :

1. Allez dans la partie **Contact points / Notification policies** (selon votre interface Grafana)
    
2. Créez un **Contact point** de type **Email**
    
3. Renseignez les **destinataires** (adresses mail)
    
4. Associez ce contact point à vos règles via la **Notification policy**
    

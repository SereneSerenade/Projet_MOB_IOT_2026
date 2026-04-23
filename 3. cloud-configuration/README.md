## Passerelle (TTN → InfluxDB → Grafana)

### 1) Récupération du script et préparation de l’environnement

* Récupérer le fichier **`MQTTv2.py`** (script passerelle).
* Installer toutes les dépendances Python nécessaires.

---

### 2) Génération d’une clé d’API sur The Things Network

* Se connecter à **The Things Stack / The Things Network**.
* Générer une **API Key** (souvent au niveau de l’Application) avec les droits nécessaires pour :

  * se connecter au **MQTT**
  * **lire les uplinks** (messages montants)

---

### 3) Configuration des accès (TTN + InfluxDB)

Dans le script, renseigner :

* **Identifiants TTN / MQTT**

  * `APP_ID` (Application ID)
  * `TENANT / REGION` si applicable (ex : `eu1`)
  * `MQTT_SERVER` (ex : `eu1.cloud.thethings.network`)
  * `API_KEY` (clé générée sur TTN)

* **Paramètres InfluxDB**

  * `INFLUX_URL` (endpoint InfluxDB Cloud)
  * `INFLUX_ORG` (ex : `IOT-PROJECT`)
  * `INFLUX_BUCKET` (ex : `IOT`)
  * `INFLUX_TOKEN` (token avec droits **write** sur le bucket)

---

### 4) Exécution du programme

* Lancer le script **`MQTTv2.py`**.
* Vérifier dans la console que :

  * la connexion MQTT à TTN est **établie**
  * les uplinks sont **reçus**
  * l’écriture dans InfluxDB se fait **sans erreurs**

> Validation rapide : dans InfluxDB, ouvrez l’explorateur de données et vérifiez l’apparition de nouvelles mesures dans le bucket.

---

## Grafana : visualisation des données

### 5) Création des dashboards

* Dans Grafana, créer un dashboard basé sur la Data Source InfluxDB.
* Ajouter des panels pour visualiser les données remontées par la passerelle.

Voici les requêtes Flux à utiliser.

---

### Température corporelle

```flux
from(bucket: "IOT")
  |> range(start: -6h)
  |> filter(fn: (r) => r._measurement == "body")
  |> filter(fn: (r) => r._field == "body_temp_c")
  |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
```
---

### Fréquence cardiaque

```flux
from(bucket: "IOT")
  |> range(start: -6h)
  |> filter(fn: (r) => r._measurement == "body")
  |> filter(fn: (r) => r._field == "heart_rate_bpm")
  |> aggregateWindow(every: 10s, fn: mean, createEmpty: false)
```

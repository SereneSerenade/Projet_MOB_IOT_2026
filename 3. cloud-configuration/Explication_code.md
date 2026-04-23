# EXPLICATION DU CODE PASSERELLE

Ce script fait une passerelle **The Things Stack (MQTT) → InfluxDB Cloud** pour stocker uniquement les mesures utiles d’un device.

* **Connexion MQTT à The Things Stack (TTS)** : il se connecte en TLS au broker `eu1.cloud.thethings.network` avec l’`APP_ID` et l’`API_KEY`, puis s’abonne au topic `v3/<app>@ttn/devices/+/up` pour recevoir tous les uplinks des devices de l’application.
* **Réception et parsing des uplinks** : à chaque message, il décode le JSON reçu, récupère l’identifiant du device (`device_id`, `dev_eui`, `app_id`) et le timestamp `received_at`.
* **Extraction des données utiles** : il lit `uplink_message.decoded_payload` et ne conserve que :

  * `temperature_1` → convertie en float → `body_temp_c` (température corporelle)
  * `analog_in_2` → convertie en int → `heart_rate_bpm` (fréquence cardiaque)
    Si aucune de ces valeurs n’est présente, il ignore l’uplink.
* **Mise en forme pour InfluxDB (Line Protocol)** : il transforme la mesure en une ligne InfluxDB avec :

  * measurement : `body`
  * tags : `device_id`, `app_id`, `dev_eui`
  * fields : `body_temp_c`, `heart_rate_bpm`
  * timestamp : converti en **nanosecondes**
* **Écriture dans InfluxDB Cloud** : il envoie la ligne via une requête HTTP POST sur l’endpoint `/api/v2/write` d’InfluxDB avec le token, l’org et le bucket.

En résumé : dès qu’un uplink arrive dans TTS, le script extrait température corporelle + fréquence cardiaque et les stocke proprement (en numérique) dans InfluxDB Cloud pour pouvoir les exploiter dans Grafana.

## Carte Thingy:91

### 1) Configuration initiale de la carte

- Suivre les instructions du **TP MOB-IoT LTE** afin de configurer correctement la carte **Thingy:91** (connexion réseau, provisioning, envoi de télémétrie).
    
- Vérifier que la carte **remonte bien des données** dans **nRF Cloud** (ex : affichage des capteurs dans l’interface web).
    

> Conseil : tant que les données ne s’affichent pas dans nRF Cloud, il ne sert à rien de passer à l’API. D’abord “visible sur le dashboard”, ensuite “accessible par API”.

---

### 2) Ajout de la carte dans un groupe nRF Cloud

- Dans **nRF Cloud**, ajouter la carte à un **Device Group** (groupe d’appareils).
    
- L’objectif est de pouvoir **cibler la carte par API**.
    

> Bonne pratique : créez un groupe explicite, par exemple `IOT-PROJECT` ou `THINGY91`, surtout si vous avez plusieurs appareils dans le compte.

---

### 3) Récupération de la clé API nRF Cloud

- Dans **nRF Cloud**, ouvrir le menu **User Account** (icône **trois traits** en haut à droite).
    
- Aller dans la section **API Key** et **récupérer la clé d’API**.
    

> Sécurité : ne mettez jamais la clé en dur dans le code. Stockez-la dans une variable d’environnement (`NRFCLOUD_API_KEY`) ou un fichier `.env` non versionné.

---

### 4) Code Python pour lire les données via l’API nRF Cloud

- Développer un script **Python** qui interroge l’API nRF Cloud afin de récupérer les données capteurs de la **Thingy:91**.
    
- Le script utilisera la **clé d’API** pour s’authentifier.
    

> Attendu : récupérer les mesures brutes remontées par la carte (télémétrie), idéalement sur une fenêtre de temps (ex : dernières 5/10 minutes) pour éviter de re-télécharger toute l’historique.

---

### 5) Filtrage et préparation des données pour InfluxDB

- Le script Python doit ensuite **traiter** (parser/filtrer) les données reçues afin de ne conserver que les champs utiles au cloud privé (**InfluxDB** dans notre cas).
    
- Conserver uniquement les mesures pertinentes (exemples typiques) :
    
    - **Température**
        
    - **Humidité**
        
    - **Pression atmosphérique**
        
    - **Qualité de l’air**
        
- Normaliser les valeurs avant envoi :
    
    - conversion en `float`
        
    - noms de champs cohérents (`TEMP`, `HUMID`, `AIR_PRESS`, `AIR_QUAL`)
        

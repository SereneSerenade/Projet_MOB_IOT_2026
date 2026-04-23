[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/WStiZil4)
[![Open in Codespaces](https://classroom.github.com/assets/launch-codespace-2972f46106e565e64193e422d61a12cf1da4916b45550586e14ef0a7c637dd04.svg)](https://classroom.github.com/open-in-codespaces?assignment_repo_id=22276594)
# Projet Mob - IoT

Dans ce repertoire vous allez enregistrez les démarches que votre équipe suit
pour mettre en place une chaîne IoT fonctionnel.

Dans les fichiers `README.md` vous devez décrire en format Markdown chacune des étapes, pensez bien à la répartition des tâches dans votre équipe et si besoin créez d'autres repertoires.

Dans ce fichier décrivez bien chacune des étapes et si vous voulez détailler plus, utilisez des sous-dossiers.

## Équipe de 4 personnes
Notre équipe projet est composée par :

- Clément DUBOIS (Carte THINGY)
- Jerôme LISEE (STM Manager)
- Arthuro ZARATE SALGADO (Arduino & Capteur)
- Maël DUCLOS (Cloud)

## Description du Projet

Un Cloud Grafana agis comme monitor du data-stream provenant de capteurs sur une carte Thingy et sur un Arduino. La data du Arduino passe en WiFi à une carte STM32 montée en WiFi AP, qui la remonte à un TTN LoRa. Le data-steam de la carte Thingy remonte à travers un influxDB cloud.
enfin, le cloud Grafana récupère l'information du TTN et du influxDB.

### Matériel
| Nombre         | Description        |
| ---         | :---         |
|   1     | Carte Thingy 9:1        |
|   2     | Carte WiFi ESP click        |
|   1     | Carte STM32        |
|   1     | Cable micro USB <=> USB type A      |
|   1     | Plaque de cablage      |
|   1     | Instance influxDB Cloud      |
|   1     | Instance Grafana Cloud     |
|   1     | Capteur Fever click        |
|   1     | Capteur Heart rate 4 click        |
|   1     | Arduino Mega click SHIELD       |
|   1     | Arduino Mega click       |
|   1     | Cable USB A <=> Arduino port       |

### Cas d'utilisation

Les capteurs dans les chambres et au poignet des patients en EHPAD avertissent le personnel des conditions en temps réel.

## Répartition des tâches

Maël Duclos : Cloud Grafana et Cloud influxDB.

Clément Dubois : Capteur Thingy.

Jérôme Lisée : STM32, TTN avec LoRa et WiFi AP.

Arturo Zarate : Capteurs sur Arduino transfert la data en temps que WiFi client.


### Suivi journalier

**Lundi 19/01/2026** :
- Cloud :
  - Fait : Installation d'une base InfluxDB Cloud et connexion avec un Grafana Cloud
  - A faire : Définition des rêgles et alertes
- Carte THINGY :
  - Fait : Connexion à NRFCloud. Rédaction de code permettant la récupération des données sur NRFCloud, leur traitement et leur envoi vers le Cloud Privé.
- STM Manager :
  - Fait : Finit de debug le Mbed pour l'affichage de la température du capteur sur LoRaWAN. Cablage du STM avec le Wi-Fi ESP click. Le STM émet du Wi-Fi comme AP.
  - A faire : Malgré nos tentatives, le STM ne capte pas la data du Heart Rate 4 Click. Il faut continuer de debug le code adressant le Wi-Fi sur STM.
- Arduino & Capteur :
  - Fait : Configuration et connexion entre les capteurs, conversion des données en valeurs lisibles
  - A faire :  Envoyer les données via le WiFi ESP click

**Mardi 20/01/2026** :
- Carte THINGY :
  Fait : Complétion des codes. Les données de la carte sont rémontées toutes les deux minutes depuis NRFCloud. Ces données sont ensuite traitées puis envoyées au cloud privé. 
- Cloud:
  Fait : Mise en place de règles et alertes sur les données provenant de la carte thingy.
  A faire : Lien entre thethings.network et influxdb en utilisant le MQTT.
- Arduino & Capteur:
  Fait: Établissement de connexions sur le réseau WiFi et tentative d'envoi de données
  A faire: Configurer la connexion TCP pour pouvoir envoyer correctement les informations 
- STM32 : 
Fait : Etablissement de déplacement de la data reçu sur LoRa, Wi-Fi fonctionnel mais problèmes de port TCP. Debug partiel.
A faire : ouvrir correctement le port TCP et synchronisé le transfert de data depuis le Arduino.
- 
- 

**Mercredi 21/01/2026** :
- Cloud : Mise en place de scripts python pour faire le lien entre influxdb et TTN
- STM32 : Fait : le port TCP est ouvert, l'échang de data fonctionne du capteur au TTN.
  A faire : faire proprement l'initialisation du Wi-Fi après le LoRa, contourner l'erreur 1001 'LoRa is BUSY'
- 
- 
- 
**Jeudi 22/01/2026** :
- Cloud : Mise en place de VM hébergeant les scripts python
- STM32 : Paufinage du code (initialisation ordonnée), throughput adapté à TTN pour éviter les erreurs 1001 (dans les rares cas où ça arrive, le 'BUSY' blockage se retire avant le prochain data output, il n'a donc pas de conséquence).
- 
- 
- 
- 

**Vendredi 23/01/2026** :
- PRESENTATION
- Tentative de setup NI USRP-2901
- 
- 
- 
- 



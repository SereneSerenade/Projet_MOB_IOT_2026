Editeur : Jérôme Lisée
---

## 1. Objectif général du programme

Ce programme embarqué, développé pour une carte **STM32 sous Mbed OS**, a pour objectif de :

* Créer un **point d’accès Wi-Fi (SoftAP)** via un module **ESP (ESP click)**
* Recevoir des données capteurs (température et pouls) envoyées par des clients Wi-Fi
* Encoder ces données au format **CayenneLPP**
* Transmettre périodiquement les mesures vers un **cloud TTN (The Things Network)** via **LoRaWAN**

L’architecture repose donc sur une **passerelle locale Wi-Fi → STM32 → LoRaWAN → Cloud**.

---

## 2. Inclusion des bibliothèques

```
#include "mbed.h"
#include "lorawan/LoRaWANInterface.h"
#include "events/EventQueue.h"
#include "CayenneLPP.h"
```

* **mbed.h** : accès aux périphériques STM32 (UART, timers, threads).
* **LoRaWANInterface** : gestion complète de la pile LoRaWAN.
* **EventQueue** : exécution asynchrone et périodique des tâches.
* **CayenneLPP** : format standardisé de payload pour TTN/Cayenne.

Ces bibliothèques permettent de gérer simultanément le Wi-Fi, le LoRaWAN et l’ordonnancement des tâches.

---

## 3. Communication série STM32 ↔ ESP

```c
static BufferedSerial esp(PA_9, PA_10, 115200);
ATCmdParser at(&esp, "\r\n", 256, 3000);
```

* La communication avec le module ESP se fait via **UART**.
* Le module est piloté exclusivement par **commandes AT**.
* `ATCmdParser` simplifie l’envoi de commandes et la gestion des réponses.

---

## 4. Configuration Wi-Fi (SoftAP)

```c
const char *WIFI_SSID = "PROJET_STM32_BIO_test";
const char *WIFI_PASS = "12345678";
```

Le module ESP est configuré en **mode point d’accès (SoftAP)** :

* Le STM32 devient un serveur Wi-Fi local
* Des clients peuvent s’y connecter pour envoyer des données capteurs

---

## 5. Variables partagées et supervision

```c
static volatile float g_temp;
static volatile int g_pulse;
static volatile bool g_wifi_data_valid;
```

Ces variables globales servent de **zone de partage** entre :

* La réception Wi-Fi
* L’envoi LoRaWAN

Un **timer d’inactivité Wi-Fi** (`wifi_idle_timer`) permet de détecter l’absence prolongée de données.
Il est commenté durant l'utilisation fonctionnelle du programme mais aide au debug.

---

## 6. Réception et parsing des données Wi-Fi

### 6.1 Format attendu

```text
+IPD,0,12:T:27.1,P:88
```

Ce message est généré par l’ESP lorsqu’un client TCP envoie des données.

### 6.2 Fonction de parsing

```c
void parse_ipd_line(const char *line)
```

* Utilise `sscanf` pour extraire :

  * Température (`float`)
  * Pouls (`int`)
* Met à jour les variables globales
* Réinitialise le timer d’inactivité
* Affiche les valeurs reçues pour débogage

---

## 7. Polling non bloquant du Wi-Fi

```c
void wifi_poll_receive()
```

* Lecture caractère par caractère depuis l’UART ESP
* Reconstruction des lignes complètes
* Détection du préfixe `+IPD`
* Appel du parser si une trame valide est détectée

Cette fonction est appelée **toutes les 100 ms** via l’EventQueue, garantissant un fonctionnement non bloquant.

---

## 8. Initialisation du point d’accès Wi-Fi

```c
void wifi_start_access_point()
```

Cette fonction :

1. Réinitialise le module ESP
2. Configure le mode **SoftAP**
3. Active le DHCP
4. Autorise plusieurs connexions TCP (`CIPMUX`)
5. Démarre un serveur TCP sur le port **5000**
6. Lance le polling de réception Wi-Fi

Une fois cette fonction exécutée, le STM32 est prêt à recevoir des données capteurs via Wi-Fi.

---

## 9. Encodage et envoi LoRaWAN (CayenneLPP)

### 9.1 Construction du payload

```c
cayenne.addT(1, g_temp);
cayenne.addBPM(2, g_pulse);
```

* **Canal 1** : Température (°C)
* **Canal 2** : Pouls (BPM)

Le format CayenneLPP est compact, standardisé et directement interprétable sur TTN.

---

### 9.2 Envoi LoRaWAN

```c
lorawan.send(..., MSG_UNCONFIRMED_FLAG);
```

* Envoi non confirmé (économie d’énergie)
* Transmission périodique toutes les **20 secondes**
* Les données sont visibles dans TTN et Cayenne Dashboard

---

## 10. Gestion des événements LoRaWAN

```c
static void lora_event_handler(lorawan_event_t event)
```

* **CONNECTED** :

  * Confirmation de la connexion TTN
  * Démarrage du Wi-Fi
  * Lancement de l’envoi périodique
* **RX_DONE** :

  * Réception d’un downlink
* **JOIN_FAILURE** :

  * Échec d’association au réseau LoRaWAN

---

## 11. Fonction principale

```c
int main()
```

Étapes principales :

1. Initialisation du système de trace
2. Initialisation LoRaWAN
3. Enregistrement du gestionnaire d’événements
4. Connexion au réseau TTN (OTAA)
5. Lancement de la boucle événementielle (`dispatch_forever`)

L’architecture repose entièrement sur l’**EventQueue**, garantissant une exécution robuste et non bloquante.

---

## 12. Conclusion

Ce programme met en œuvre une **chaîne complète IoT** :

**Capteurs Wi-Fi → STM32 → LoRaWAN → Cloud TTN**

Il illustre :

* La gestion simultanée de plusieurs protocoles
* L’utilisation efficace d’un module ESP via AT
* L’encodage standardisé des données avec CayenneLPP
* Une architecture événementielle adaptée aux systèmes embarqués

Cette solution est particulièrement adaptée aux applications **biomédicales** nécessitant une remontée de données précises soutenue.
Notre exemple d'application est un bracelet pour les patients d'une EHPAD qui avertit le personnel en cas d'anomalie.

---

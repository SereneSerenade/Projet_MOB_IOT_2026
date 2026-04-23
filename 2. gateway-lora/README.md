# Configuration STM32 LoRa
# Tutoriel :

**PHYSIQUE :**

1. Matériel :
- 1 carte WiFi ESP click (https://www.mikroe.com/wifi-esp-click)
- 1 carte STM32 (https://os.mbed.com/platforms/ST-Discovery-LRWAN1/)
- 1 cable USB micro <=> USB type A (ou C, en fonction de votre PC)
- 5-7 cables male-femelle, male-male ou femelle-femelle (en fonction de votre branchement)
- (optionnel) plaque de cablage

2. Cablage (STM32 <=> WiFi ESP click): 
- Tx(port Pa9) <=> Rx
- Rx(port Pa10) <=> Tx
- Gnd <=> Gnd
- 3v3 <=> 3v3
- 3v3 <=> EN
- NRST <=> RST

![STM32+WiFiESPclick](https://github.com/user-attachments/assets/79a71ae8-2715-442c-8128-1b07e3ec688b)

**LORA TTN :**

1. Se créer un compte sur  https://www.thethingsnetwork.org/ https://www.thethingsnetwork.org/
2. Rejoindre la console TTN avec https://eu1.cloud.thethings.network/console .
3. Créer une nouvelle application (conserver l'application key et l'application eui).
4. Dans cette application choisir 'register device' (conserver la device eui qui doit être unique).
5. Sur l'overview de votre device, dans l'onglet 'payload formatters' passer le 'formatteur type' en CayenneLPP.
6. Dans l'application créée ajouter une intégrations, sélectionner 'cayenne' , nommer le process ID et valider une clé d’accès,
puis cliquer sur ADD INTEGRATION.**

**PROGRAMME STM32 :**

1. Télécharger Mbed Studio : https://os.mbed.com/studio/
2. Télécharger l'OS lorawan et le mettre en active program dans Mbed Studio:
https://os.mbed.com/teams/mbed-os-examples/code/mbed-os-example-lorawan/
4. Télécharger la bibliothèque Cayenne (import into Mbed studio) : https://os.mbed.com/teams/myDevicesIoT/code/Cayenne-LPP/
et dans 'file', 'add librairy' la librairie Cayenne.
5. Remplacer le main.cpp par celui dans ce dossier :
6. Dans le mbed_app.json remplacer les "lora.device-eui", "lora.application-eui" et "lora.application-key" par ceux générés dans le TTN.
7. Faire le build et déposer le .bin dans le drive de la carte STM32.

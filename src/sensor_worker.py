def lees_pakket(pakket):
    """hier word het pakket uitgelezen en de data teruggegeven
    :param pakket: het pakket dat gelezen moet worden"""
    pakket = pakket.strip()
    if not pakket.startswith("$PEND"):
        return None
    
    delen = pakket.split("*")
    
    if len(delen) != 2:
        return None

    inhoud = delen[0]
    checksum = delen[1]
    checksum = int(checksum, 16)
    inhoud = inhoud[1:]
    berekende_checksum = 0

    for teken in inhoud:
        berekende_checksum ^= ord(teken)


    if berekende_checksum != checksum:
        return None
    
    gegevens = inhoud.split(",")

    if len(gegevens) != 4:
        return None

    tijd = int(gegevens[1])
    adc_waarde = int(gegevens[2])
    status = int(gegevens[3])

    return tijd, adc_waarde, status


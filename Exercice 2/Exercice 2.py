from collections import deque
import logging

# Configuration du logger pour tracer toutes les tentatives (succès et échecs)
logging.basicConfig(
    filename="reservations.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)


class ReservationException(Exception):
    def __init__(self, message):
        super().__init__(message)


class CapaciteDepasseeException(ReservationException):
    pass


class NombreInvalideException(ReservationException):
    pass


class NomClientInvalideException(ReservationException):
    pass


class Evenement:
    _compteur_clients = 1

    def __init__(self, nom, capacite):
        self.nom = nom
        self.capacite = capacite
        self.places_reservees = 0
        self.reservations = []
        self.file_attente = deque()
        self._ids_par_client = {}

    def _obtenir_id_client(self, nom_client):
        nom_normalise = nom_client.strip()
        cle = nom_normalise.lower()
        if cle not in self._ids_par_client:
            self._ids_par_client[cle] = f"CLI-{Evenement._compteur_clients:04d}"
            Evenement._compteur_clients += 1
        return self._ids_par_client[cle]

    def _valider_demande(self, nom_client, nb_places):
        if not isinstance(nom_client, str) or not nom_client.strip():
            raise NomClientInvalideException("Nom du client requis.")
        if isinstance(nb_places, bool) or not isinstance(nb_places, int) or nb_places <= 0:
            raise NombreInvalideException("Nombre de places invalide.")

    def reserver(self, nom_client, nb_places, ajouter_file_si_plein=True):
        try:
            self._valider_demande(nom_client, nb_places)
            client_id = self._obtenir_id_client(nom_client)
            nom_propre = nom_client.strip()

            places_restantes = self.capacite - self.places_reservees
            if nb_places > places_restantes:
                if ajouter_file_si_plein and nb_places <= self.capacite:
                    demande = {
                        "client_id": client_id,
                        "nom_client": nom_propre,
                        "nb_places": nb_places,
                    }
                    self.file_attente.append(demande)
                    msg = (
                        f"Capacité atteinte pour '{self.nom}' ({self.places_reservees}/{self.capacite}). "
                        f"{nom_propre} [{client_id}] ajouté à la file d'attente ({nb_places} places)."
                    )
                    logger.warning("FILE_ATTENTE | %s", msg)
                    print(msg)
                    return None

                raise CapaciteDepasseeException(
                    f"Capacité dépassée ({self.places_reservees}/{self.capacite} réservées, {nb_places} demandées)."
                )

            self.places_reservees += nb_places
            reservation = {
                "client_id": client_id,
                "nom_client": nom_propre,
                "nb_places": nb_places,
            }
            self.reservations.append(reservation)

            msg = f"Réservation confirmée pour {nom_propre} [{client_id}] ({nb_places} places) sur '{self.nom}'."
            logger.info("SUCCES | %s", msg)
            print(msg)
            return reservation

        except ReservationException as e:
            client_ref = nom_client.strip() if isinstance(nom_client, str) and nom_client.strip() else "INCONNU"
            logger.error("ECHEC | Événement='%s' | Client='%s' | Places=%s | %s", self.nom, client_ref, nb_places, e)
            raise

    def liberer_places(self, nb_places):
        """Libère des places et traite automatiquement la file d'attente si possible."""
        if nb_places <= 0 or nb_places > self.places_reservees:
            raise NombreInvalideException("Nombre de places à libérer invalide.")
        self.places_reservees -= nb_places
        logger.info("LIBERATION | %d places libérées sur '%s'.", nb_places, self.nom)
        self.traiter_file_attente()

    def traiter_file_attente(self):
        """Attribue les places disponibles aux demandes en attente dans l'ordre FIFO."""
        while self.file_attente:
            prochaine = self.file_attente[0]
            places_restantes = self.capacite - self.places_reservees
            if prochaine["nb_places"] <= places_restantes:
                self.file_attente.popleft()
                self.places_reservees += prochaine["nb_places"]
                self.reservations.append(prochaine)
                msg = (
                    f"File d'attente validée : {prochaine['nom_client']} [{prochaine['client_id']}] "
                    f"({prochaine['nb_places']} places) confirmé sur '{self.nom}'."
                )
                logger.info("FILE_VALIDE | %s", msg)
                print(msg)
            else:
                break

    def afficher(self):
        print(f"Événement: {self.nom} — {self.places_reservees}/{self.capacite} places réservées")
        if self.reservations:
            print("  Réservations confirmées :")
            for r in self.reservations:
                print(f"    - [{r['client_id']}] {r['nom_client']} : {r['nb_places']} place(s)")
        if self.file_attente:
            print("  File d'attente :")
            for f in self.file_attente:
                print(f"    - [{f['client_id']}] {f['nom_client']} : {f['nb_places']} place(s)")


if __name__ == "__main__":
    event = Evenement("Concert", 5)

    # 1. Réservation valide (4/5 places)
    event.reserver("Salma", 4)

    # 2. Dépasse la capacité restante -> mise en file d'attente
    event.reserver("Yassir", 2)

    # 3. Erreur nom invalide
    try:
        event.reserver("", 2)
    except ReservationException as e:
        print("Erreur:", e)

    # 4. Erreur nombre invalide
    try:
        event.reserver("Omar", -1)
    except ReservationException as e:
        print("Erreur:", e)

    event.afficher()

    # 5. Libération de 2 places -> Yassir passe automatiquement de la file d'attente à confirmé
    print("\n--- Libération de 2 places ---")
    event.liberer_places(2)
    event.afficher()
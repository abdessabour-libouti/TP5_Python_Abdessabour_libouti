import logging

# Configuration du logger pour enregistrer les erreurs dans un fichier
logging.basicConfig(
    filename="erreurs_bancaires.log",
    level=logging.ERROR,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)


# --- Hiérarchie d'exceptions financières ---
class TransactionException(Exception):
    """Exception de base pour toutes les erreurs liées aux transactions."""


class MontantNegatifException(TransactionException):
    """Levée lorsqu'un montant est négatif ou nul."""


class SoldeInsuffisantException(TransactionException):
    """Levée lorsque le solde est insuffisant pour effectuer un retrait."""


class CompteBancaire:
    def __init__(self, nom, solde=0):
        if solde < 0:
            raise MontantNegatifException("Le solde initial ne peut pas être négatif.")
        self.nom = nom
        self.solde = solde

    def deposer(self, montant):
        if montant <= 0:
            raise MontantNegatifException(
                f"Montant de dépôt invalide ({montant}€) : le montant doit être positif."
            )
        self.solde += montant

    def retirer(self, montant):
        if montant <= 0:
            raise MontantNegatifException(
                f"Montant de retrait invalide ({montant}€) : le montant doit être positif."
            )
        if montant > self.solde:
            raise SoldeInsuffisantException(
                f"Solde insuffisant ({self.solde}€) pour un retrait de {montant}€."
            )
        self.solde -= montant

    def afficher(self):
        print(f"Compte: {self.nom}, Solde: {self.solde}€")


if __name__ == "__main__":
    compte = CompteBancaire("Alice", 100)
    compte.afficher()

    # Test 1 : dépôt négatif
    try:
        compte.deposer(-50)
    except TransactionException as e:
        logger.error("Compte '%s' - %s", compte.nom, e)
        print("Erreur:", e)

    # Test 2 : retrait supérieur au solde
    try:
        compte.retirer(150)
    except TransactionException as e:
        logger.error("Compte '%s' - %s", compte.nom, e)
        print("Erreur:", e)

    compte.afficher()
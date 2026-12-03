import csv
import logging
from pathlib import Path

# Configuration du logger pour tracer les anomalies dans erreurs.log
logger = logging.getLogger("csv_import")
logger.setLevel(logging.ERROR)

if not logger.handlers:
    file_handler = logging.FileHandler("erreurs.log", mode="a", encoding="utf-8")
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


# --- Hiérarchie d'exceptions CSV ---
class CsvException(Exception):
    """Exception de base pour les erreurs d'importation CSV."""


class FichierIntrouvableException(CsvException):
    """Levée lorsque le fichier CSV n'existe pas ou n'est pas accessible."""


class LigneInvalideException(CsvException):
    """Levée lorsqu'une ligne a un format incorrect (colonnes manquantes/en trop, champs vides, prix non numérique)."""


class PrixNegatifException(CsvException):
    """Levée lorsque le prix est négatif ou nul (<= 0)."""


def charger_csv(chemin: str | Path) -> list[dict]:
    """
    Lit et valide un fichier CSV d'articles au format `id;nom;prix`.
    Ignore les lignes vides et retourne une liste de dictionnaires :
    [{"id": ..., "nom": ..., "prix": ...}, ...].
    """
    fichier_path = Path(chemin)

    if not fichier_path.exists() or not fichier_path.is_file():
        exc = FichierIntrouvableException(f"Fichier introuvable : '{fichier_path}'.")
        logger.error(str(exc))
        raise exc

    articles: list[dict] = []

    try:
        with fichier_path.open(mode="r", encoding="utf-8", newline="") as f:
            lecteur = csv.reader(f, delimiter=";")

            for num_ligne, ligne in enumerate(lecteur, start=1):
                # Ignorer les lignes totalement vides ou composées uniquement d'espaces
                if not ligne or all(not champ.strip() for champ in ligne):
                    continue

                # Contrôle strict du nombre de colonnes attendu : 3 (id;nom;prix)
                if len(ligne) != 3:
                    exc = LigneInvalideException(
                        f"Ligne {num_ligne} invalide : {len(ligne)} colonne(s) trouvée(s), 3 attendues ({ligne})."
                    )
                    logger.error("%s | Fichier='%s'", exc, fichier_path)
                    raise exc

                id_raw, nom_raw, prix_raw = [champ.strip() for champ in ligne]

                if not id_raw or not nom_raw:
                    exc = LigneInvalideException(
                        f"Ligne {num_ligne} invalide : 'id' ou 'nom' manquant ({ligne})."
                    )
                    logger.error("%s | Fichier='%s'", exc, fichier_path)
                    raise exc

                # Conversion du prix en float
                try:
                    prix_val = float(prix_raw.replace(",", ".")) if False else float(prix_raw)
                except ValueError as err:
                    exc = LigneInvalideException(
                        f"Ligne {num_ligne} invalide : le prix '{prix_raw}' n'est pas un nombre valide."
                    )
                    logger.error("%s | Fichier='%s'", exc, fichier_path)
                    raise exc from err

                # Validation du prix (> 0)
                if prix_val <= 0:
                    exc = PrixNegatifException(
                        f"Ligne {num_ligne} invalide : le prix ({prix_val}) doit être strictement supérieur à 0."
                    )
                    logger.error("%s | Fichier='%s'", exc, fichier_path)
                    raise exc

                articles.append({
                    "id": id_raw,
                    "nom": nom_raw,
                    "prix": prix_val,
                })

    except OSError as err:
        exc = FichierIntrouvableException(f"Impossible de lire le fichier '{fichier_path}' : {err}.")
        logger.error(str(exc))
        raise exc from err

    return articles
from pathlib import Path
from csv_reader import (
    charger_csv,
    FichierIntrouvableException,
    LigneInvalideException,
    PrixNegatifException,
    CsvException,
)


def executer_import(chemin_csv: str | Path) -> list[dict] | None:
    """Exécute l'importation et affiche un message utilisateur clair en cas d'erreur."""
    try:
        articles = charger_csv(chemin_csv)
        print(f"Import réussi : {len(articles)} article(s) chargé(s) depuis '{chemin_csv}'.")
        for article in articles:
            print(f"  - [{article['id']}] {article['nom']} : {article['prix']:.2f} €")
        return articles

    except FichierIntrouvableException as e:
        print(f"[Erreur fichier] {e}")
    except PrixNegatifException as e:
        print(f"[Erreur prix] {e}")
    except LigneInvalideException as e:
        print(f"[Erreur format de ligne] {e}")
    except CsvException as e:
        print(f"[Erreur CSV] {e}")

    return None


if __name__ == "__main__":
    fichier_cible = Path("articles.csv")
    executer_import(fichier_cible)
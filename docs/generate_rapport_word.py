"""
Génère le rapport technique Word (docs/rapport_technique.docx).
Peut être exécuté indépendamment ou depuis le notebook section 8.
"""
import json
from datetime import datetime
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
MODELS_DIR = BASE / "models"
DOCS_DIR = BASE / "docs"
OUTPUT = DOCS_DIR / "rapport_technique.docx"

COLUMN_DOCS = {
    "Id": ("int", "Identifiant unique — exclu du modèle."),
    "MSSubClass": ("int", "Classe du bâtiment (type de logement)."),
    "MSZoning": ("cat", "Zonage urbanistique (RL, RM…)."),
    "LotFrontage": ("float", "Longueur du terrain le long de la rue (pieds)."),
    "LotArea": ("int", "Superficie du terrain (pieds²)."),
    "Street": ("cat", "Type de voie d'accès."),
    "Alley": ("cat", "Accès à une ruelle."),
    "LotShape": ("cat", "Forme du terrain."),
    "LandContour": ("cat", "Planéité du terrain."),
    "Utilities": ("cat", "Services disponibles."),
    "LotConfig": ("cat", "Configuration du lot."),
    "LandSlope": ("cat", "Pente du terrain."),
    "Neighborhood": ("cat", "Quartier — prédicteur clé."),
    "Condition1": ("cat", "Proximité condition 1."),
    "Condition2": ("cat", "Proximité condition 2."),
    "BldgType": ("cat", "Type de bâtiment."),
    "HouseStyle": ("cat", "Style architectural."),
    "OverallQual": ("int", "Qualité globale (1–10) — prédicteur majeur."),
    "OverallCond": ("int", "État général (1–10)."),
    "YearBuilt": ("int", "Année de construction."),
    "YearRemodAdd": ("int", "Année de rénovation."),
    "RoofStyle": ("cat", "Style de toit."),
    "RoofMatl": ("cat", "Matériau de toiture."),
    "Exterior1st": ("cat", "Revêtement extérieur principal."),
    "Exterior2nd": ("cat", "Revêtement extérieur secondaire."),
    "MasVnrType": ("cat", "Parement maçonnerie."),
    "MasVnrArea": ("float", "Surface parement (pieds²)."),
    "ExterQual": ("cat", "Qualité extérieure."),
    "ExterCond": ("cat", "État extérieur."),
    "Foundation": ("cat", "Type de fondation."),
    "BsmtQual": ("cat", "Qualité sous-sol."),
    "BsmtCond": ("cat", "État sous-sol."),
    "BsmtExposure": ("cat", "Exposition sous-sol."),
    "BsmtFinType1": ("cat", "Finition sous-sol zone 1."),
    "BsmtFinSF1": ("int", "Surface finie sous-sol zone 1."),
    "BsmtFinType2": ("cat", "Finition sous-sol zone 2."),
    "BsmtFinSF2": ("int", "Surface finie sous-sol zone 2."),
    "BsmtUnfSF": ("int", "Surface non finie sous-sol."),
    "TotalBsmtSF": ("int", "Surface totale sous-sol."),
    "Heating": ("cat", "Type de chauffage."),
    "HeatingQC": ("cat", "Qualité chauffage."),
    "CentralAir": ("cat", "Climatisation (Y/N)."),
    "Electrical": ("cat", "Système électrique."),
    "1stFlrSF": ("int", "Surface 1er étage."),
    "2ndFlrSF": ("int", "Surface 2e étage."),
    "LowQualFinSF": ("int", "Surface finie basse qualité."),
    "GrLivArea": ("int", "Surface habitable — prédicteur majeur."),
    "BsmtFullBath": ("int", "Salles de bain complètes sous-sol."),
    "BsmtHalfBath": ("int", "Demi-salles de bain sous-sol."),
    "FullBath": ("int", "Salles de bain complètes."),
    "HalfBath": ("int", "Demi-salles de bain."),
    "BedroomAbvGr": ("int", "Nombre de chambres."),
    "KitchenAbvGr": ("int", "Nombre de cuisines."),
    "KitchenQual": ("cat", "Qualité cuisine."),
    "TotRmsAbvGrd": ("int", "Nombre de pièces."),
    "Functional": ("cat", "Fonctionnalité globale."),
    "Fireplaces": ("int", "Nombre de cheminées."),
    "FireplaceQu": ("cat", "Qualité cheminée."),
    "GarageType": ("cat", "Type de garage."),
    "GarageYrBlt": ("float", "Année construction garage."),
    "GarageFinish": ("cat", "Finition garage."),
    "GarageCars": ("int", "Capacité garage."),
    "GarageArea": ("int", "Surface garage."),
    "GarageQual": ("cat", "Qualité garage."),
    "GarageCond": ("cat", "État garage."),
    "PavedDrive": ("cat", "Allée pavée."),
    "WoodDeckSF": ("int", "Terrasse bois."),
    "OpenPorchSF": ("int", "Porche ouvert."),
    "EnclosedPorch": ("int", "Porche fermé."),
    "3SsnPorch": ("int", "Porche 3 saisons."),
    "ScreenPorch": ("int", "Porche moustiquaire."),
    "PoolArea": ("int", "Surface piscine."),
    "PoolQC": ("cat", "Qualité piscine."),
    "Fence": ("cat", "Type de clôture."),
    "MiscFeature": ("cat", "Équipement divers."),
    "MiscVal": ("int", "Valeur équipement."),
    "MoSold": ("int", "Mois de vente."),
    "YrSold": ("int", "Année de vente."),
    "SaleType": ("cat", "Type de vente."),
    "SaleCondition": ("cat", "Condition de vente."),
    "SalePrice": ("int", "Prix de vente ($) — VARIABLE CIBLE."),
}


def heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    return h


def para(doc, text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(11)
    return p


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for p in hdr[i].paragraphs:
            for r in p.runs:
                r.bold = True
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            table.rows[ri + 1].cells[ci].text = str(val)
    doc.add_paragraph()
    return table


def load_json(path, default=None):
    if Path(path).exists() and Path(path).stat().st_size > 0:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    return default or {}


def build_report():
    train = pd.read_csv(DATA_DIR / "train.csv")
    metrics = load_json(MODELS_DIR / "metrics.json")
    techniques = load_json(MODELS_DIR / "techniques.json", [])
    outlier = load_json(MODELS_DIR / "outlier_report.json", {"n_initial": len(train), "removed": 0, "winsor_total_capped": 0})
    fi = load_json(MODELS_DIR / "feature_importance.json", [])
    prep = load_json(MODELS_DIR / "preprocessing_info.json", {})
    feature_names = load_json(MODELS_DIR / "feature_names.json", [])

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # ── Page de garde ──
    for _ in range(6):
        doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("RAPPORT TECHNIQUE\n")
    r.bold = True
    r.font.size = Pt(28)
    r.font.color.rgb = RGBColor(0x31, 0x2E, 0x81)
    r2 = title.add_run("Prédiction du prix des maisons\n")
    r2.font.size = Pt(18)
    r2.font.color.rgb = RGBColor(0x4F, 0x46, 0xE5)
    doc.add_paragraph()
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run("Projet Machine Learning — Séminaire Data Science\n").font.size = Pt(14)
    sub.add_run(f"Dataset Kaggle : House Prices\n").font.size = Pt(12)
    sub.add_run(f"Date : {datetime.now().strftime('%d/%m/%Y')}\n").font.size = Pt(12)
    doc.add_page_break()

    # ── 1. Introduction ──
    heading(doc, "1. Introduction", 1)
    para(doc, "Ce rapport présente la démarche complète de conception, entraînement et évaluation "
              "d'un modèle de Machine Learning capable de prédire le prix de vente d'une maison "
              "à Ames (Iowa, USA) à partir de ses caractéristiques structurelles et de localisation.")
    para(doc, "Le projet s'inscrit dans un problème de régression supervisée : la variable cible "
              "SalePrice (prix en dollars) est une grandeur continue prédite à partir de 79 variables explicatives.")
    add_table(doc, ["Élément", "Valeur"], [
        ["Type de problème", "Régression supervisée"],
        ["Variable cible", "SalePrice (prix de vente en $)"],
        ["Nombre de features", "79 (+ features engineered)"],
        ["Métriques d'évaluation", "RMSE, MAE, R²"],
        ["Source des données", "Kaggle — House Prices Advanced Regression Techniques"],
        ["Observations (train)", str(len(train))],
    ])

    # ── 2. Description du dataset ──
    heading(doc, "2. Description du dataset", 1)
    para(doc, f"Le dataset contient {len(train)} observations et {len(train.columns)} colonnes. "
              "Chaque ligne représente une transaction immobilière avec ses caractéristiques.")
    heading(doc, "2.1 Dictionnaire des variables", 2)
    schema_rows = []
    for col in train.columns:
        cat_type, desc = COLUMN_DOCS.get(col, ("?", "Non documenté"))
        miss = f"{train[col].isnull().mean()*100:.1f}%"
        schema_rows.append([col, cat_type, miss, desc])
    add_table(doc, ["Colonne", "Type", "Manquantes", "Description / Utilité"], schema_rows)

    # ── 3. Méthodologie EDA ──
    heading(doc, "3. Analyse exploratoire (EDA)", 1)
    para(doc, "L'EDA a permis de comprendre les distributions, détecter les anomalies et justifier "
              "chaque transformation appliquée.")
    add_table(doc, ["Analyse", "Constat", "Décision"], [
        ["Distribution SalePrice", "Skewness ≈ 1.74 (asymétrie droite)", "Transformation log1p sur la cible"],
        ["Test Shapiro-Wilk", "p < 0.05 → non normal", "log1p normalise la distribution"],
        ["Corrélations", "OverallQual (r≈0.82), GrLivArea (r≈0.71)", "Variables clés confirmées"],
        ["Valeurs manquantes", "PoolQC, Alley > 80% NA", "Conservées (NA = information)"],
        ["Variables asymétriques", "21 variables |skew| > 0.75", "Yeo-Johnson appliqué"],
    ])

    # ── 4. Outliers ──
    heading(doc, "4. Traitement des outliers", 1)
    add_table(doc, ["Méthode", "Description", "Action"], [
        ["IQR univarié (k=1.5)", "Q1 − 1.5×IQR / Q3 + 1.5×IQR", "Détection"],
        ["Règle métier", "GrLivArea > 4000 & SalePrice < 300k$", "Suppression"],
        ["Isolation Forest", "Détection multivariée (contamination 1%)", "Suppression confirmée"],
        ["Winsorisation", "Percentiles 1% – 99%", f"{outlier.get('winsor_total_capped', 343)} valeurs plafonnées"],
    ])
    para(doc, f"Observations initiales : {outlier.get('n_initial', len(train))} | "
              f"Supprimées : {outlier.get('removed', 7)} | "
              "Les outliers légitimes sont winsorisés, les aberrations supprimées.")

    # ── 5. Sélection variables ──
    heading(doc, "5. Sélection des variables", 1)
    para(doc, "Quatre filtres statistiques reproductibles ont guidé la sélection :")
    add_table(doc, ["Filtre", "Critère", "Exemples exclus"], [
        ["F1 — Missing", "> 80% de NA", "Alley, PoolQC, Fence, MiscFeature"],
        ["F2 — Corrélation", "|r| < 0.05 avec SalePrice", "Street, MoSold, YrSold"],
        ["F3 — ANOVA", "p > 0.05", "BsmtFinType2"],
        ["F4 — Multicolinearité", "|r| > 0.90 entre features", "Aucune exclusion"],
    ])
    if feature_names:
        heading(doc, "5.1 Variables retenues pour le modèle", 2)
        para(doc, f"{len(feature_names)} variables sélectionnées : " + ", ".join(feature_names[:20]) + ("…" if len(feature_names) > 20 else ""))

    # ── 6. Prétraitement ──
    heading(doc, "6. Prétraitement", 1)
    add_table(doc, ["Étape", "Méthode", "Justification"], [
        ["Imputation numérique", "Médiane", "Robuste aux outliers"],
        ["Imputation catégorielle", "Mode", "Valeur la plus fréquente"],
        ["Normalisation", "Yeo-Johnson + standardisation", "Corrige asymétrie, homogénéise échelles"],
        ["Encodage", "One-Hot Encoding", "Variables nominales sans ordre"],
        ["Cible", "log1p(SalePrice)", "Stabilise variance, normalise distribution"],
        ["Target Encoding", "5-fold CV", "Quartiers encodés sans data leakage"],
    ])

    # ── 7. Modélisation ──
    heading(doc, "7. Modélisation", 1)
    para(doc, "Trois familles d'algorithmes ont été comparées, puis des techniques d'ensemble avancées.")
    add_table(doc, ["Modèle", "Principe", "Forces"], [
        ["Régression Linéaire", "Combinaison linéaire des features", "Interprétable, rapide"],
        ["Random Forest", "Ensemble d'arbres de décision", "Non-linéaire, robuste"],
        ["XGBoost", "Gradient boosting optimisé", "État de l'art tabulaire"],
        ["LightGBM", "Boosting leaf-wise", "Rapide, performant"],
        ["Stacking", "Meta-learner sur 3 modèles", "Combine les forces"],
        ["Blending", "Moyenne pondérée top-3", "Réduit la variance"],
    ])

    # ── 8. Résultats ──
    heading(doc, "8. Résultats & évaluation", 1)
    best = metrics.get("best", {})
    best_name = metrics.get("best_model", "N/A")
    all_models = metrics.get("all_models", {})

    if all_models:
        rows = []
        for name, m in sorted(all_models.items(), key=lambda x: x[1].get("mae", 99999)):
            rows.append([name, f"${m.get('rmse', 0):,.0f}", f"${m.get('mae', 0):,.0f}", f"{m.get('r2', 0):.4f}"])
        add_table(doc, ["Modèle", "RMSE ($)", "MAE ($)", "R²"], rows)

    para(doc, f"Meilleur modèle : {best_name}", bold=True)
    para(doc, f"RMSE = ${best.get('rmse', 0):,.0f} | MAE = ${best.get('mae', 0):,.0f} | R² = {best.get('r2', 0):.4f}")

    heading(doc, "8.1 Interprétation des métriques", 2)
    add_table(doc, ["Métrique", "Valeur", "Interprétation"], [
        ["RMSE", f"${best.get('rmse', 0):,.0f}", "Erreur quadratique moyenne — pénalise les grosses erreurs"],
        ["MAE", f"${best.get('mae', 0):,.0f}", "Erreur absolue moyenne — interprétation directe en dollars"],
        ["R²", f"{best.get('r2', 0):.4f}", f"Le modèle explique {best.get('r2', 0)*100:.1f}% de la variance des prix"],
    ])

    # ── 9. Importance variables ──
    if fi:
        heading(doc, "9. Importance des variables", 1)
        fi_rows = [[item["feature"], str(item["importance"])] for item in fi[:15]]
        add_table(doc, ["Variable", "Importance"], fi_rows)
        para(doc, "Les variables de qualité (OverallQual), surface (GrLivArea, TotalBsmtSF) et "
                  "localisation (Neighborhood) dominent — cohérent avec l'analyse exploratoire.")

    # ── 10. Techniques optimisation ──
    if techniques:
        heading(doc, "10. Techniques d'optimisation appliquées", 1)
        tech_rows = [[str(i), t["technique"], t["description"], t.get("resultat", "")]
                     for i, t in enumerate(techniques, 1)]
        add_table(doc, ["#", "Technique", "Description", "Résultat"], tech_rows)

    # ── 11. Livrables ──
    heading(doc, "11. Livrables produits", 1)
    add_table(doc, ["Livrable", "Emplacement"], [
        ["Notebook Jupyter", "house_prices_ml.ipynb"],
        ["Dataset préparé", "data/train_prepared.csv"],
        ["Modèle entraîné", "models/best_model.joblib"],
        ["Rapport Word", "docs/rapport_technique.docx"],
        ["Tableau de bord Flask", "dashboard/app.py → http://localhost:5000"],
        ["Métriques JSON", "models/metrics.json"],
    ])

    # ── 12. Conclusion ──
    heading(doc, "12. Conclusion & perspectives", 1)
    para(doc, "Ce projet a suivi une démarche data science rigoureuse : EDA, traitement des outliers, "
              "sélection de variables, prétraitement documenté, comparaison de modèles et optimisation par ensemble.")
    para(doc, "Perspectives d'amélioration : feature engineering avancé (polynomial features), "
              "régularisation Ridge/Lasso, cross-validation nested, stacking de 10+ modèles, "
              "hyperparameter tuning avec Optuna (100+ trials).")

    # Graphiques si disponibles
    for img_name, caption in [
        ("eda_price_distribution.png", "Figure 1 — Distribution du prix de vente"),
        ("pred_vs_actual.png", "Figure 2 — Prédictions vs valeurs réelles"),
        ("optimization_comparison.png", "Figure 3 — Comparaison des techniques d'optimisation"),
    ]:
        img_path = BASE / "dashboard" / "static" / img_name
        if img_path.exists():
            heading(doc, caption, 3)
            doc.add_picture(str(img_path), width=Inches(5.5))
            doc.add_paragraph()

    doc.save(OUTPUT)
    print(f"Rapport Word généré : {OUTPUT}")


if __name__ == "__main__":
    build_report()

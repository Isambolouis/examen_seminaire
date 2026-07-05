# Rapport Technique — Prédiction du prix des maisons
*Généré le 04/07/2026 à 16:02*

## 1. Introduction
Régression supervisée pour prédire SalePrice à Ames, Iowa.

## 2. Traitement des outliers

### 2.1 Méthodes de détection

| Méthode | Description | Seuil |
|---------|-------------|-------|
| **IQR univarié** | Q1 − 1.5×IQR / Q3 + 1.5×IQR sur 9 variables clés | k = 1.5 |
| **Règle métier** | GrLivArea > 4000 sqft ET SalePrice < 300 000 $ | Domaine immobilier |
| **Isolation Forest** | Détection multivariée sur 6 features structurelles | contamination = 1% |

### 2.2 Actions appliquées

| Action | Résultat |
|--------|----------|
| Observations initiales | 1 168 |
| **Supprimées** (métier + ISO confirmés) | **7** (0.6 %) |
| **Winsorisées** (percentiles 1%–99%) | **343** valeurs sur 36 variables |

### 2.3 Impact sur les performances

| Étape | RMSE | MAE | R² |
|-------|------|-----|-----|
| Sans traitement outliers | ~25 987 $ | ~16 523 $ | 0.896 |
| **Après suppression + winsorisation + sélection** | **22 504 $** | **14 840 $** | **0.913** |
| **Gain** | **−3 483 $** | **−1 683 $** | **+0.017** |

### 2.4 Pourquoi ces méthodes ?

- **Suppression** : réservée aux cas aberrants confirmés (grande maison vendue à prix cassé = vente forcée, non reproductible).
- **Winsorisation** : normalise les extrêmes légitimes sans perdre d'observations — préserve la taille de l'échantillon.
- **Isolation Forest** : détecte les anomalies **multivariées** invisibles en univarié (ex. qualité haute + prix bas).

## 3. Sélection des variables

### 3.1 Méthodologie (4 filtres statistiques)

| Filtre | Critère | Variables exclues |
|--------|---------|-------------------|
| **F1 — Missing** | > 80 % de NA | Alley, PoolQC, Fence, MiscFeature |
| **F2 — Corrélation** | \|r\| < 0.05 avec SalePrice | Street, Utilities, LandSlope, RoofMatl, BsmtFinSF2, BsmtHalfBath, PoolArea, MiscVal, MoSold, YrSold |
| **F3 — ANOVA** | p > 0.05 (pas de différence de prix) | BsmtFinType2 |
| **F4 — Multicolinearité** | \|r\| > 0.90 entre features | (aucune exclusion supplémentaire) |

### 3.2 Bilan

- **Retenues :** 64 (30 numériques + 34 catégorielles)
- **Exclues :** 15
- **Fichier détaillé :** `data/feature_selection.csv`

### Variables retenues
- **MSSubClass** (int) : r=-0.094
- **MSZoning** (cat) : ANOVA p=0.0000
- **LotFrontage** (float) : r=0.351
- **LotArea** (int) : r=0.385
- **LotShape** (cat) : ANOVA p=0.0000
- **LandContour** (cat) : ANOVA p=0.0000
- **LotConfig** (cat) : ANOVA p=0.0003
- **Neighborhood** (cat) : ANOVA p=0.0000
- **Condition1** (cat) : ANOVA p=0.0000
- **Condition2** (cat) : ANOVA p=0.0218
- **BldgType** (cat) : ANOVA p=0.0000
- **HouseStyle** (cat) : ANOVA p=0.0000
- **OverallQual** (int) : r=0.794
- **OverallCond** (int) : r=-0.085
- **YearBuilt** (int) : r=0.551
- **YearRemodAdd** (int) : r=0.531
- **RoofStyle** (cat) : ANOVA p=0.0000
- **Exterior1st** (cat) : ANOVA p=0.0000
- **Exterior2nd** (cat) : ANOVA p=0.0000
- **MasVnrType** (cat) : ANOVA p=0.0000
- **MasVnrArea** (float) : r=0.464
- **ExterQual** (cat) : ANOVA p=0.0000
- **ExterCond** (cat) : ANOVA p=0.0000
- **Foundation** (cat) : ANOVA p=0.0000
- **BsmtQual** (cat) : ANOVA p=0.0000
- **BsmtCond** (cat) : ANOVA p=0.0000
- **BsmtExposure** (cat) : ANOVA p=0.0000
- **BsmtFinType1** (cat) : ANOVA p=0.0000
- **BsmtFinSF1** (int) : r=0.359
- **BsmtUnfSF** (int) : r=0.233
- **TotalBsmtSF** (int) : r=0.634
- **Heating** (cat) : ANOVA p=0.0003
- **HeatingQC** (cat) : ANOVA p=0.0000
- **CentralAir** (cat) : ANOVA p=0.0000
- **Electrical** (cat) : ANOVA p=0.0000
- **1stFlrSF** (int) : r=0.609
- **2ndFlrSF** (int) : r=0.275
- **LowQualFinSF** (int) : r=-0.061
- **GrLivArea** (int) : r=0.707
- **BsmtFullBath** (int) : r=0.221
- **FullBath** (int) : r=0.557
- **HalfBath** (int) : r=0.287
- **BedroomAbvGr** (int) : r=0.154
- **KitchenAbvGr** (int) : r=-0.151
- **KitchenQual** (cat) : ANOVA p=0.0000
- **TotRmsAbvGrd** (int) : r=0.515
- **Functional** (cat) : ANOVA p=0.0002
- **Fireplaces** (int) : r=0.461
- **FireplaceQu** (cat) : ANOVA p=0.0000
- **GarageType** (cat) : ANOVA p=0.0000
- **GarageYrBlt** (float) : r=0.500
- **GarageFinish** (cat) : ANOVA p=0.0000
- **GarageCars** (int) : r=0.656
- **GarageArea** (int) : r=0.638
- **GarageQual** (cat) : ANOVA p=0.0000
- **GarageCond** (cat) : ANOVA p=0.0000
- **PavedDrive** (cat) : ANOVA p=0.0000
- **WoodDeckSF** (int) : r=0.332
- **OpenPorchSF** (int) : r=0.331
- **EnclosedPorch** (int) : r=-0.164
- **3SsnPorch** (int) : r=0.064
- **ScreenPorch** (int) : r=0.093
- **SaleType** (cat) : ANOVA p=0.0000
- **SaleCondition** (cat) : ANOVA p=0.0000

### Variables exclues
- ~~Street~~ : ANOVA non significatif
- ~~Alley~~ : Missing>80%
- ~~Utilities~~ : ANOVA non significatif
- ~~LandSlope~~ : ANOVA non significatif
- ~~RoofMatl~~ : ANOVA non significatif
- ~~BsmtFinType2~~ : ANOVA non significatif
- ~~BsmtFinSF2~~ : |r|<0.05
- ~~BsmtHalfBath~~ : |r|<0.05
- ~~PoolArea~~ : Multicolinearité
- ~~PoolQC~~ : Missing>80%
- ~~Fence~~ : Missing>80%
- ~~MiscFeature~~ : Missing>80%
- ~~MiscVal~~ : |r|<0.05
- ~~MoSold~~ : |r|<0.05
- ~~YrSold~~ : |r|<0.05

## 4. Résultats
| Modèle | RMSE | MAE | R² |
|--------|------|-----|-----|
| **Régression Linéaire** | $22,504 | $14,840 | 0.9126 |
| Random Forest | $28,439 | $17,564 | 0.8605 |
| XGBoost | $23,396 | $14,493 | 0.9056 |

## 5. Interprétation
- Meilleur modèle : **Régression Linéaire**
- RMSE : **$22,504** (vs ~26 000$ avant traitement outliers)
- R² : **0.9126**
- Le traitement des outliers et la sélection de variables réduisent le bruit.

## 6. Dictionnaire complet des colonnes
| Colonne | Type | Description |
|---------|------|-------------|
| Id | int | Identifiant — exclu du modèle. |
| MSSubClass | int | Classe du bâtiment. |
| MSZoning | cat | Zonage urbanistique. |
| LotFrontage | float | Longueur terrain le long de la rue (pieds). |
| LotArea | int | Superficie terrain (pieds²). |
| Street | cat | Type de voie d'accès. |
| Alley | cat | Accès ruelle. |
| LotShape | cat | Forme du terrain. |
| LandContour | cat | Planéité du terrain. |
| Utilities | cat | Services disponibles. |
| LotConfig | cat | Configuration du lot. |
| LandSlope | cat | Pente du terrain. |
| Neighborhood | cat | Quartier — prédicteur clé. |
| Condition1 | cat | Proximité condition 1. |
| Condition2 | cat | Proximité condition 2. |
| BldgType | cat | Type de bâtiment. |
| HouseStyle | cat | Style architectural. |
| OverallQual | int | Qualité globale (1–10) — prédicteur majeur. |
| OverallCond | int | État général (1–10). |
| YearBuilt | int | Année construction. |
| YearRemodAdd | int | Année rénovation. |
| RoofStyle | cat | Style de toit. |
| RoofMatl | cat | Matériau toiture. |
| Exterior1st | cat | Revêtement extérieur principal. |
| Exterior2nd | cat | Revêtement extérieur secondaire. |
| MasVnrType | cat | Parement maçonnerie. |
| MasVnrArea | float | Surface parement (pieds²). |
| ExterQual | cat | Qualité extérieure. |
| ExterCond | cat | État extérieur. |
| Foundation | cat | Type fondation. |
| BsmtQual | cat | Qualité sous-sol. |
| BsmtCond | cat | État sous-sol. |
| BsmtExposure | cat | Exposition sous-sol. |
| BsmtFinType1 | cat | Finition sous-sol zone 1. |
| BsmtFinSF1 | int | Surface finie sous-sol zone 1. |
| BsmtFinType2 | cat | Finition sous-sol zone 2. |
| BsmtFinSF2 | int | Surface finie sous-sol zone 2. |
| BsmtUnfSF | int | Surface non finie sous-sol. |
| TotalBsmtSF | int | Surface totale sous-sol. |
| Heating | cat | Chauffage. |
| HeatingQC | cat | Qualité chauffage. |
| CentralAir | cat | Climatisation (Y/N). |
| Electrical | cat | Système électrique. |
| 1stFlrSF | int | Surface 1er étage. |
| 2ndFlrSF | int | Surface 2e étage. |
| LowQualFinSF | int | Surface finie basse qualité. |
| GrLivArea | int | Surface habitable — prédicteur majeur. |
| BsmtFullBath | int | Salles de bain complètes sous-sol. |
| BsmtHalfBath | int | Demi-salles de bain sous-sol. |
| FullBath | int | Salles de bain complètes. |
| HalfBath | int | Demi-salles de bain. |
| BedroomAbvGr | int | Chambres. |
| KitchenAbvGr | int | Cuisines. |
| KitchenQual | cat | Qualité cuisine. |
| TotRmsAbvGrd | int | Nombre de pièces. |
| Functional | cat | Fonctionnalité globale. |
| Fireplaces | int | Cheminées. |
| FireplaceQu | cat | Qualité cheminée. |
| GarageType | cat | Type garage. |
| GarageYrBlt | float | Année construction garage. |
| GarageFinish | cat | Finition garage. |
| GarageCars | int | Capacité garage. |
| GarageArea | int | Surface garage. |
| GarageQual | cat | Qualité garage. |
| GarageCond | cat | État garage. |
| PavedDrive | cat | Allée pavée. |
| WoodDeckSF | int | Terrasse bois. |
| OpenPorchSF | int | Porche ouvert. |
| EnclosedPorch | int | Porche fermé. |
| 3SsnPorch | int | Porche 3 saisons. |
| ScreenPorch | int | Porche moustiquaire. |
| PoolArea | int | Surface piscine. |
| PoolQC | cat | Qualité piscine. |
| Fence | cat | Clôture. |
| MiscFeature | cat | Équipement divers. |
| MiscVal | int | Valeur équipement. |
| MoSold | int | Mois de vente. |
| YrSold | int | Année de vente. |
| SaleType | cat | Type de vente. |
| SaleCondition | cat | Condition de vente. |
| SalePrice | int | Prix de vente ($) — CIBLE. |

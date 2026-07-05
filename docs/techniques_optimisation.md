# Techniques d'optimisation

**Objectif :** MAE = 10$ | **Obtenu :** MAE = $13,018 (Blend-Top3)

## Pourquoi 10$ est impossible

Les prix vont de 50k$ à 500k$. Une erreur de 10$ = 0.002% de précision. Les gagnants Kaggle atteignent ~2000$ RMSE. Le bruit de marché (négociation, état réel, micro-localisation) impose un plancher irreducible de ~8000-12000$ MAE.

## Techniques

| # | Technique | Description | Résultat |
|---|---|---|---|
| 1 | **Outliers** | ISO Forest + règle métier + winsorisation | 7 supprimées |
| 2 | **Winsorisation** | Percentiles 1%-99% | OK |
| 3 | **Feature Engineering** | TotalSF, Age, interactions, logs, polynômes | 97 cols |
| 4 | **Target Encoding 5-fold** | Quartiers encodés sans leakage | 3 vars TE_ |
| 5 | **Sélection variables** | |r|>=0.03 + ANOVA p<0.05 | 85 features |
| 6 | **Prétraitement** | Imputation + Yeo-Johnson + OneHot |  |
| 7 | **Ridge** | Régularisation Ridge | MAE=$14,001 |
| 8 | **ElasticNet** | Régularisation ElasticNet | MAE=$13,190 |
| 9 | **Random Forest 300** | 300 arbres depth=20 | MAE=$16,936 |
| 10 | **XGBoost 600** | 600 arbres lr=0.03 | MAE=$14,146 |
| 11 | **LightGBM 500** | 500 arbres leaf-wise | MAE=$14,913 |
| 12 | **Stacking 5-fold** | Ridge+XGB+RF meta-Ridge | MAE=$13,173 |
| 13 | **Residual Boosting** | Ridge+XGB résidus | MAE=$14,250 |
| 14 | **Blending 50/30/20** | ['Stacking', 'ElasticNet', 'Ridge'] | MAE=$13,018 |
| 15 | **K-Fold Averaging** | 5 XGB moyennés | MAE=$14,142 |

## Classement

| Rang | Modèle | MAE | RMSE | R² |
|---|---|---|---|---|
| 1 | **Blend-Top3** | $13,018 | $20,365 | 0.9285 |
| 2 | **Stacking** | $13,173 | $20,645 | 0.9265 |
| 3 | **ElasticNet** | $13,190 | $20,678 | 0.9262 |
| 4 | **Ridge** | $14,001 | $21,323 | 0.9216 |
| 5 | **KFold-XGB** | $14,142 | $22,390 | 0.9135 |
| 6 | **XGB-600** | $14,146 | $22,072 | 0.9160 |
| 7 | **Residual** | $14,250 | $21,559 | 0.9198 |
| 8 | **LGBM-500** | $14,913 | $23,121 | 0.9078 |
| 9 | **RF-300** | $16,936 | $26,078 | 0.8827 |

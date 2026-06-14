import warnings
import numpy as np
from sklearn.datasets import fetch_california_housing
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, KFold, LeaveOneOut, cross_val_score, cross_val_predict
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.exceptions import UndefinedMetricWarning

# hide R2 "undefined" warnings for single-sample folds
warnings.filterwarnings("ignore", category=UndefinedMetricWarning)

# load data & model
X, y = fetch_california_housing(return_X_y=True)
model = LinearRegression()

# 1) Validation set
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=0)
model.fit(X_tr, y_tr)
y_pred = model.predict(X_te)
print("Validation set:")
print(" RMSE:", np.sqrt(mean_squared_error(y_te, y_pred)))
print(" MAE :", mean_absolute_error(y_te, y_pred))
print(" R2  :", r2_score(y_te, y_pred))

# 2) LOOCV (R2 from overall predictions)
loo = LeaveOneOut()
mse_loo = -cross_val_score(model, X, y, cv=loo, scoring="neg_mean_squared_error", n_jobs=-1).mean()
mae_loo = -cross_val_score(model, X, y, cv=loo, scoring="neg_mean_absolute_error", n_jobs=-1).mean()
y_pred_loo = cross_val_predict(model, X, y, cv=loo, n_jobs=-1)
r2_loo = r2_score(y, y_pred_loo)
print("\nLOOCV :")
print(" RMSE:", np.sqrt(mse_loo))
print(" MAE :", mae_loo)
print(" R2  :", r2_loo)

# 3) 5-Fold CV
kf = KFold(n_splits=5, shuffle=True, random_state=0)
mse_k = -cross_val_score(model, X, y, cv=kf, scoring="neg_mean_squared_error", n_jobs=-1).mean()
mae_k = -cross_val_score(model, X, y, cv=kf, scoring="neg_mean_absolute_error", n_jobs=-1).mean()
r2_k  = cross_val_score(model, X, y, cv=kf, scoring="r2", n_jobs=-1).mean()
print("\nK-Fold Cross Validation:")
print(" RMSE:", np.sqrt(mse_k))
print(" MAE :", mae_k)
print(" R2  :", r2_k)
  
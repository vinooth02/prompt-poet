import warnings
from sklearn.model_selection import train_test_split, KFold, LeaveOneOut, cross_val_score, cross_val_predict
from sklearn.linear_model import LinearRegression
from sklearn.exceptions import UndefinedMetricWarning
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.datasets import fetch_california_housing
import numpy as np

X, y = fetch_california_housing(return_X_y=True)
model = LinearRegression()

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

print("Validation set:")
print("Root Mean Squared Error:", np.sqrt(mean_squared_error(y_test, y_pred)))
print("Mean Absolute Error:", mean_absolute_error(y_test, y_pred))
print("R2 score:", r2_score(y_test, y_pred))

loo = LeaveOneOut()
rmse = np.sqrt(-cross_val_score(model, X, y, cv=loo, scoring='neg_mean_squared_error').mean())
mae = -cross_val_score(model, X, y, cv=loo, scoring='neg_mean_absolute_error').mean()
y_pred_loo = cross_val_predict(model, X, y, cv=loo)
r2_overall = r2_score(y, y_pred_loo)

print("\nLOOCV:")
print("RMSE =", rmse)
print("MAE:", mae)
print("R2 =", r2_overall)
 
kfold = KFold(n_splits=5, shuffle=True, random_state=0)
rmse = np.sqrt(-cross_val_score(model, X, y, cv=kfold, scoring='neg_mean_squared_error').mean())
mae = -cross_val_score(model, X, y, cv=kfold, scoring='neg_mean_absolute_error').mean()

with warnings.catch_warnings():
    warnings.simplefilter("ignore", UndefinedMetricWarning)
    r2 = cross_val_score(model, X, y, cv=kfold, scoring='r2').mean()

print("\nK-Fold Cross-Validation:")
print("RMSE =", rmse)
print("MAE:", mae)
print("R2 =", r2)

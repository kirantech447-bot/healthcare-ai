import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

data = {
    'age':[25,45,30,50,23,60,35,40],
    'bp':[120,140,130,150,110,160,125,145],
    'sugar':[90,180,120,200,85,210,100,170],
    'heart_rate':[72,90,80,95,70,100,75,88],
    'risk':[0,1,0,1,0,1,0,1]
}

df = pd.DataFrame(data)

X = df[['age','bp','sugar','heart_rate']]
y = df['risk']

model = RandomForestClassifier()
model.fit(X,y)

pickle.dump(model,open('health_model.pkl','wb'))

print("Model Created Successfully")
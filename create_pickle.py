import pandas as pd
import pickle

# Step 1: Load your CSV file (make sure this file exists in your project folder)
df = pd.read_csv('movies.csv')

# Step 2: Convert to dictionary
movies_dict = df.to_dict()

# Step 3: Save to pickle
with open('movies_dict.pkl', 'wb') as f:
    pickle.dump(movies_dict, f)

print("Pickle file created successfully.")

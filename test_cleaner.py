import sys
sys.path.insert(0, '/home/sangeethsuresh/projects/chatbot/backend/ml/modules')
import pickle
with open('backend/ml/saved_pipeline/cleaner.pkl','rb') as f:
    obj = pickle.load(f)
print(type(obj))
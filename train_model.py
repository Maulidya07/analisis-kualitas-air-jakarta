import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
import joblib

# ================================
# LOAD DATA
# ================================
df = pd.read_excel("data-kualitas-air-sungai-tahun-2023-komponen-data.xlsx")

# ================================
# PREPROCESSING
# ================================
data = df.copy()
data.columns = data.columns.str.strip().str.lower().str.replace(" ", "_")

data["baku_mutu"] = pd.to_numeric(data["baku_mutu"], errors="coerce")
data["hasil_pengukuran"] = pd.to_numeric(data["hasil_pengukuran"], errors="coerce")

data = data.dropna(subset=["baku_mutu", "hasil_pengukuran"])

# ================================
# LABELING
# ================================
def buat_status(row):
    if row["hasil_pengukuran"] <= row["baku_mutu"]:
        return "Aman"
    elif row["hasil_pengukuran"] <= row["baku_mutu"] * 2:
        return "Cemar Ringan"
    elif row["hasil_pengukuran"] <= row["baku_mutu"] * 5:
        return "Cemar Sedang"
    else:
        return "Cemar Berat"

data["status_mutu_air"] = data.apply(buat_status, axis=1)

# ================================
# FITUR & TARGET
# ================================
X = data[
    [
        "bulan_sampling","nama_sungai","titik_sampel",
        "lintang_selatan","bujur_timur",
        "jenis_parameter","parameter",
        "baku_mutu","hasil_pengukuran"
    ]
]

y = data["status_mutu_air"]

# ================================
# ENCODING
# ================================
label_encoders = {}

for col in X.select_dtypes(include="object"):
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col].astype(str))
    label_encoders[col] = le

target_encoder = LabelEncoder()
y = target_encoder.fit_transform(y)

# ================================
# TRAIN MODEL
# ================================
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model = RandomForestClassifier()
model.fit(X_train, y_train)

# ================================
# SAVE
# ================================
joblib.dump(model, "model.pkl")
joblib.dump(label_encoders, "encoder.pkl")
joblib.dump(target_encoder, "target.pkl")

print("✅ Model berhasil dibuat!")


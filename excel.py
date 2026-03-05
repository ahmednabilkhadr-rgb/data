import pandas as pd
from deep_translator import GoogleTranslator
import os

# =============================
# 1️⃣ قراءة ملف Excel موجود
# =============================
input_excel = "medical_vector_ready.xlsx"
if not os.path.exists(input_excel):
    print("❌ الملف غير موجود")
    exit()

df = pd.read_excel(input_excel)

# =============================
# 2️⃣ ترجمة نص كامل لكل صف (أسرع)
# =============================
def translate_text(text):
    if isinstance(text, str) and text.strip():
        try:
            return GoogleTranslator(source='en', target='ar').translate(text)
        except:
            return text
    return text

# =============================
# 3️⃣ الترجمة مع تتبع التقدم
# =============================
total_rows = len(df)
print(f"🔹 بدء الترجمة على {total_rows} صفوف...")

for i, row in df.iterrows():
    for col in df.columns:
        df.at[i, col] = translate_text(row[col])
    if (i+1) % 10 == 0 or i+1 == total_rows:
        print(f"✅ ترجمة {i+1}/{total_rows} صفوف")

# =============================
# 4️⃣ حفظ نسخة Excel مترجمة بالكامل
# =============================
output_excel = "medical_vector_ready_ar.xlsx"
df.to_excel(output_excel, index=False)
print(f"🎉 تم إنشاء {output_excel} بالعربي بالكامل ✅")
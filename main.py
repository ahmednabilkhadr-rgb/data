import os
import csv
import json
import re
import wikipedia
import wikipediaapi
from argostranslate import package, translate
import pandas as pd

# =============================
# 1️⃣ إعداد الترجمة
# =============================
argos_model_file = "translate-en_ar-1_0.argosmodel"

if os.path.exists(argos_model_file):
    package.install_from_path(argos_model_file)

installed_languages = translate.get_installed_languages()
en_lang = next((l for l in installed_languages if l.code == "en"), None)
ar_lang = next((l for l in installed_languages if l.code == "ar"), None)

if not en_lang or not ar_lang:
    print("❌ Argos model مش متثبت")
    exit()

translator = en_lang.get_translation(ar_lang)

# =============================
# 2️⃣ إعداد ويكيبيديا
# =============================
wiki_api = wikipediaapi.Wikipedia(language="en", user_agent="medical-research-bot")
wikipedia.set_lang("en")

# =============================
# 3️⃣ تنظيف اسم المرض
# =============================
def clean_disease_name(name):
    return re.sub(r"\(.*?\)", "", name).strip()

# =============================
# 4️⃣ قراءة CSV الأساسي
# =============================
input_file = "final_symptoms_to_disease.csv"

if not os.path.exists(input_file):
    print("❌ الملف غير موجود")
    exit()

diseases = []
with open(input_file, newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)
    if "diseases" not in reader.fieldnames:
        print("❌ لازم عمود اسمه diseases")
        exit()
    for row in reader:
        disease_name = row["diseases"].strip()
        if disease_name:
            diseases.append(disease_name)

# إزالة التكرار
diseases = list(set(diseases))
print(f"📊 عدد الأمراض الأساسية: {len(diseases)}")

# =============================
# 5️⃣ البحث في Wikipedia وتوسيع نطاق الأمراض
# =============================
final_data = []

def extract_symptoms(text):
    # البحث عن كلمات بعد "أعراض" أو "symptom"
    matches = re.findall(r"(?:symptom[s]?|أعراض?)[:\-]?\s*([\w\s,؛،]+)", text, re.IGNORECASE)
    if matches:
        # نفصل كل عرض في عنصر منفصل
        all_symptoms = []
        for m in matches:
            parts = re.split(r"[،,;]", m)
            all_symptoms.extend([p.strip() for p in parts if p.strip()])
        return all_symptoms
    return []

for disease in diseases:
    clean_name = clean_disease_name(disease)
    print(f"🔍 البحث عن: {clean_name}")

    try:
        search_results = wikipedia.search(clean_name)
        if not search_results:
            print("⚠️ لا يوجد نتائج")
            continue

        best_match = search_results[0]
        page = wiki_api.page(best_match)
        if not page.exists():
            print("⚠️ الصفحة غير موجودة")
            continue

        summary_en = page.summary[:2000]  # نجمع معلومات أكثر
        try:
            summary_ar = translator.translate(summary_en)
        except:
            summary_ar = summary_en

        # نصائح إسعافات أولية مخصصة بسيطة
        first_aid_ar = "يفضل مراجعة الطبيب المختص. الراحة، شرب السوائل، ومتابعة الأعراض."

        # استخراج الأعراض
        symptoms_ar = extract_symptoms(summary_ar)

        final_data.append({
            "المرض (بالإنجليزية)": best_match,
            "المرض (الأصلي)": disease,
            "الوصف (بالعربي)": summary_ar,
            "الإسعافات الأولية": first_aid_ar,
            "الأعراض (بالعربي)": symptoms_ar,
            "الرابط": page.fullurl
        })

    except Exception as e:
        print("❌ خطأ:", e)

# =============================
# 6️⃣ حفظ JSON
# =============================
output_json = "medical_vector_ready.json"
with open(output_json, "w", encoding="utf-8") as f:
    json.dump(final_data, f, ensure_ascii=False, indent=4)
print(f"🎉 تم إنشاء {output_json} بنجاح!")

# =============================
# 7️⃣ تحويل JSON إلى Excel عربي مع الأعمدة المنفصلة للأعراض
# =============================
# تحديد أكبر عدد أعراض لأي مرض
max_symptoms = max(len(item["الأعراض (بالعربي)"]) for item in final_data) if final_data else 0

excel_rows = []
for item in final_data:
    row = {
        "المرض (بالإنجليزية)": item["المرض (بالإنجليزية)"],
        "المرض (الأصلي)": item["المرض (الأصلي)"],
        "الوصف (بالعربي)": item["الوصف (بالعربي)"],
        "الإسعافات الأولية": item["الإسعافات الأولية"],
        "الرابط": item["الرابط"]
    }
    # إضافة الأعمدة لكل عرض
    for i in range(max_symptoms):
        key = f"العرض {i+1}"  # العمود هيبقى: العرض 1، العرض 2، ...
        row[key] = item["الأعراض (بالعربي)"][i] if i < len(item["الأعراض (بالعربي)"]) else ""
    excel_rows.append(row)

df = pd.DataFrame(excel_rows)
output_excel = "medical_vector_ready.xlsx"
df.to_excel(output_excel, index=False)  # لا حاجة للـ encoding
print(f"🎉 تم إنشاء {output_excel} بالعربي مع الأعمدة المنفصلة للأعراض ✅")
import os
import time 
import re
import wikipedia
import wikipediaapi
from deep_translator import GoogleTranslator 
import pandas as pd

# 1. إعدادات الترجمة
translator = GoogleTranslator(source='en', target='ar')
wiki_api = wikipediaapi.Wikipedia(language="en", user_agent="medical-bot/1.0")
wikipedia.set_lang("en")

# 2. الملفات (تأكدي إن اسم الفولدر صح)
input_file = "data-main/Healthcare.csv" 
output_file = "Healthcare_جاهز_للدكتور.xlsx"

# 3. قراءة الملف
if not os.path.exists(input_file):
    print(f"❌ مش لاقي ملف {input_file}")
    exit()

df_input = pd.read_csv(input_file)

# --- التعديل اللي سألتي عليه (السطر 38) ---
# كدا هيقرأ العمود التاني (اللي فيه الاسم) مش الأولاني (الأرقام)
column_name = df_input.columns[1] 
diseases = df_input[column_name].dropna().unique().tolist()

print(f"📊 لقينا {len(diseases)} مرض. هبدأ أترجم أول 50...")

final_data = []

# --- التعديل اللي سألتي عليه (السطر 61) ---
# كدا هيجرب على أول 50 مرض بس
for disease in diseases[:50]: 
    try:
        clean_name = str(disease).strip()
        print(f"🔍 جاري البحث عن: {clean_name}...")

        search = wikipedia.search(clean_name)
        if not search: continue
        
        page = wiki_api.page(search[0])
        if not page.exists(): continue

        # ترجمة أول جزء من الوصف
        desc_ar = translator.translate(page.summary[:600])
        
        final_data.append({
            "اسم المرض الأصلي": disease,
            "الاسم المعتمد (EN)": search[0],
            "الوصف المترجم": desc_ar,
            "رابط المصدر": page.fullurl
        })

        time.sleep(1) # استراحة عشان جوجل

    except Exception as e:
        print(f"⚠️ خطأ بسيط في {disease}")

# 4. الحفظ
if final_data:
    pd.DataFrame(final_data).to_excel(output_file, index=False)
    print(f"✅ تم! افتحي دلوقتي ملف: {output_file}")
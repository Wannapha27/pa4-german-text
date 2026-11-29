# 🇩🇪 German Text Lab

Streamlit app ที่ใช้ Google Gemini วิเคราะห์บทอ่านภาษาเยอรมันสำหรับผู้เรียนชาวไทย
Programming for NLP — PA 4: LLM Application
ผู้พัฒนา: Wannapha Phimsan (KK)

## ฟีเจอร์
- รับข้อความภาษาเยอรมันจากการวางข้อความ หรืออัปโหลดไฟล์ CSV / Excel (ใช้ pandas อ่านไฟล์)
- สร้างผลลัพธ์ 4 ส่วนในการเรียก Gemini ครั้งเดียว
  1. สรุปเนื้อหาเป็นภาษาไทย
  2. ตารางคำศัพท์: คำในบท, รูปพจนานุกรม, ชนิดคำ, der/die/das + พหูพจน์ หรือการผันกริยา, คำแปลไทย/อังกฤษ, ระดับ CEFR, คำใกล้เคียง (synonyms), ตระกูลคำ, คำตรงข้าม, ประโยคตัวอย่าง (เรียงจากง่ายไปยาก)
  3. Cloze test พร้อมตัวเลือก เฉลย และคำอธิบาย (ซ่อน/แสดงเฉลยได้)
  4. จุดไวยากรณ์ที่พบในบท พร้อมคำอธิบายภาษาไทย
- แสดงผลด้วย pandas DataFrame และดาวน์โหลดเป็น CSV หรือ Excel
- ปรับระดับผู้เรียน (A1–B2) จำนวนคำศัพท์ และจำนวนข้อ cloze ได้

## โครงสร้าง
```
german-text-lab/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── secrets.toml.example
```

## รันในเครื่อง
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# แก้ไฟล์ secrets.toml ใส่ GEMINI_API_KEY (ขอได้ที่ Google AI Studio)
streamlit run app.py
```

## Deploy บน Streamlit Community Cloud
1. push โค้ดขึ้น GitHub (ไฟล์ `secrets.toml` จริงถูก ignore ไว้แล้ว ห้าม commit)
2. ไปที่ https://share.streamlit.io แล้วเลือก repo และไฟล์ `app.py`
3. ที่ Advanced settings > Secrets ใส่
   ```toml
   GEMINI_API_KEY = "your-key"
   ```
4. กด Deploy แล้วนำ URL ไปส่งพร้อมลิงก์ GitHub

## ตัวอย่างบทอ่านสำหรับทดสอบ
> Ich heiße Mali und komme aus Thailand. Seit August studiere ich Informationswissenschaft in Bangkok. Am Wochenende lerne ich Deutsch, weil ich später in Deutschland studieren möchte.

## หมายเหตุ
- ชื่อ model ตั้งค่าได้ที่แถบด้านข้าง (ค่าเริ่มต้น `gemini-2.5-flash`)
- ข้อความยาวเกิน 6,000 ตัวอักษรจะถูกตัด
- ผลจาก LLM อาจผิดพลาดได้ ควรตรวจเพศของคำนามและคำแปลกับพจนานุกรมอีกครั้ง

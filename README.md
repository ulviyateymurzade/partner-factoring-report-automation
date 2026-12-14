# Partnyor faktorinqi: avtomatlaşdırılmış aylıq hesabat

**Məqsəd:** hissə-hissə satışlarda partnyorların satış və yığım göstəricilərini bir komanda ilə hesabata çevirmək.

> Bütün məlumatlar sintetikdir (uydurma).

## Alətlər
Python (pandas, openpyxl, logging), SQL (SQLite), Excel, Oracle PL/SQL, DAX

## İşə salmaq
```
pip install -r requirements.txt
python run.py
```
Nəticə: `reports/partner_report_2026-11.xlsx`

## Axın
CSV → 4 keyfiyyət yoxlaması → SQLite → SQL → formatlı Excel (formul və qrafik) → log

## Əsas nəticələr (30.11.2026)
- Partnyor 09 (83.6%) və Partnyor 03 (87.2%) yığım faizinə görə geridədir; digərləri 93.7-96.7%
- 2+ müqaviləsi olan müştərilər satışın təxminən 81%-ni verir
- Son kohortların ödəmə tarixçəsi qısadır, köhnələrlə birbaşa müqayisə edilməməlidir

## PL/SQL
`plsql/monthly_report.sql` Oracle üçün avtomatlaşdırma nümunəsidir (Python axınından ayrıdır).

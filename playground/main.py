from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject


reader = PdfReader(r"C:\Users\Alessio\Documents\Projects\architetto-template\template\airbnb-backend\playground\Modello-CILA-Superbonus- editabile.pdf")
fields = reader.get_fields()
for name in fields:
    print(name, fields[name])

# write all fields to a new txt file

# with open(r"C:\Users\Alessio\Documents\Projects\architetto-template\template\airbnb-backend\playground\Modello-CILA-Superbonus- editabile.txt",'w') as f:
#     f.write('\n'.join(fields.keys()))
 

if reader.trailer.get("/Root").get("/AcroForm") is None:
    print("❌ No AcroForm — this is not a fillable form PDF.")
else:
    print("✅ AcroForm found — you're good to go.")
    
       

writer = PdfWriter()


for page in reader.pages:
    writer.add_page(page)

# ✅ COPY AcroForm dictionary
if "/AcroForm" in reader.trailer["/Root"]:
    writer._root_object.update({
        NameObject("/AcroForm"): reader.trailer["/Root"]["/AcroForm"]
    })
    
    
# Fill form fields
writer.update_page_form_field_values(
    writer.pages[0],    
    {
        "Al Comune di":'dsddssdds',
        'Pratica edilizia':'TESTING',
        'Protocollo':"PROTOCOLLO"
    }
)

with open(r"C:\Users\Alessio\Documents\Projects\architetto-template\template\airbnb-backend\playground\Modello-CILA-Superbonus- editabile-out.pdf", "wb") as f:
    writer.write(f)
    

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject
reader = PdfReader(r"C:\Users\Alessio\Downloads\Modello-CILA-Superbonus- editabile_unlocked.pdf")
writer = PdfWriter()
writer.clone_document_from_reader(reader)

# Access the root form fields
fields = reader.trailer['/Root']['/AcroForm']['/Fields']

# Loop through all fields
for field in fields:
    field_obj = field.get_object()
    if field_obj.get('/T') == 'pr2':
        kids = field_obj.get('/Kids', [])
        if kids:
            # Set value for each child (widget)
            kid1 = kids[0].get_object()
            kid2 = kids[1].get_object()

            kid1.update({
                NameObject("/T"): TextStringObject("pr_residenza")
            })

            kid2.update({
                NameObject("/T"): TextStringObject("pr_condominio")
            })

# Save to new file
with open(r"C:\Users\Alessio\Downloads\Modello-CILA-Superbonus- editabile_unlocked-updated.pdf", "wb") as f:
    writer.write(f)

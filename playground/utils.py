from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject
import json

def get_reader(file_path):
    """Returns a PdfReader object for the given file path."""
    return PdfReader(file_path)

def get_writer(reader):
    """Returns a new PdfWriter object."""
    writer = PdfWriter()
    writer.clone_reader_document_root(reader)
    return writer

def get_fields(writer):
    """Returns the fields from the PdfWriter object."""
    return writer.get_fields()
def write_fields(writer,fields):
    
    for index,page in enumerate(writer.pages):
        writer.update_page_form_field_values(
            writer.pages[index],    
            fields
        )
    return writer

def save_writer(file_path, writer):
    """Saves the PdfWriter object to the specified file path."""
    with open(file_path, "wb") as f:
        writer.write(f)
    print("File saved successfully to", file_path)
    
def summarize_fields(fields):
    structured_fields = []
    for field in fields.keys():
        field_obj = fields[field]
        new_field = {
            'id':field_obj.get('/T', ''),
            'type':'text' if not field_obj.get('/FT', '') =='/Btn' else 'checkox',
            'nome':field_obj.get('/TU', ''),
            'comment':''
        }
        structured_fields.append(new_field)
    print("Structured Fields:", structured_fields)
    with open(r"C:\Users\Alessio\Documents\Projects\architetto-template\template\airbnb-backend\playground\schema\Permesso di costruire.json", "w") as f:
        json.dump(structured_fields, f, indent=4)
        
        
reader = get_reader(r"C:\Users\Alessio\Downloads\Permesso_di_Costruire_updated.pdf")
writer = get_writer(reader)
fields = get_fields(writer)


update_fields = {
  "Nome e Cognome del Titolare": "Mario Rossi",
  "Codice Fiscale del Titolare": "RSSMRA80A01H501U",
  "Luogo di nascita": "Roma",
  "Prov_1": "RM",
  "Stato_1": "Italia",
  "Data di nascita": "01/01/1980",
  "Luogo di residenza": "Roma",
  "Prov_2": "RM",
  "Stato_2": "Italia",
  "Indirizzo del Titolare": "Via Nazionale",
  "Numero civico": "123",
  "CAP": "00184",
  "Posta Elettronica": "mario.rossi@email.it",
  "Telefono fisso/cellulare": "0612345678",
  "Mansione": "Amministratore unico",
  "Nome ditta/azienda": "Costruzioni Rossi S.r.l.",
  "IVA della ditta/azienda": "01234567890",
  "CCIAA": "Roma",
  "Prov_3": "RM",
  "Numero": "123456",
  "Sede ditta/azienda": "Roma",
  "Prov_4": "RM",
  "Indirizzo ditta/azienda": "Via Appia Nuova",
  "Pec/Posta Elettronica ditta": "pec@costruzionerossi.it",
  "Telefono fisso/cellulare ditta": "0644556677",
  "CAP_ditta": "00179",
  "Ubicazione immobile": "Via dei Glicini",
  "n_5": "45",
  "scala": "B",
  "piano": "2",
  "interno": "5B",
  "CAP_immobile": "00171",
  "numero foglio": "213",
  "mappa": "1234",
  "sub": "56",
  "sezione": "A",
  "sezione urbana": "U1",
  "Destinazione d'uso": "Residenziale",
  "Check Box_17": "Yes",
  "Check Box_18": "Off"
}
write_fields(writer, update_fields)
# writer = write_fields(writer,update_fields)
save_writer(r"C:\Users\Alessio\Downloads\Permesso_di_Costruire_updated_2.pdf", writer)

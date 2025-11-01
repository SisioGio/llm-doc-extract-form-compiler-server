import boto3
from pypdf import PdfReader,PdfWriter
from io import BytesIO
from pypdf.generic import NameObject, TextStringObject
s3 = boto3.client('s3')


def generate_presigned_url(bucket_name, object_key, expiration=3600):
    try:
        response = s3.generate_presigned_url('get_object',
                                              Params={'Bucket': bucket_name, 'Key': object_key},
                                              ExpiresIn=expiration)
        return response
    except Exception as e:
        print(f"Error generating presigned URL: {e}")
        return None
    
def get_file_from_bucket(bucket_name, object_key):
    try:
        content = s3.get_object(Bucket=bucket_name, Key=object_key)['Body'].read()
        
        print(f"File content downloaded successfully")
        return content
        
    except Exception as e:
        print(f"Error downloading file: {e}")

sample_data  = {
    "dati_del_titolare":{
        "undefined":{
            "nome":"Cognome e Nome",
            "type":"string",
            "value":'Alessio Giovannini'
        },
        "CF1":{
            "nome":"Codice Fiscale",
            "type":"string",
            "value":"GVNLSS88A01H501Z",
        },
        "undefined_2":{
            "nome":"Nato/a a",
            "type":"string",
            "value":'Bracciano'
        },
        "pr1":{
            "nome":"Provincia di nascita",
            "type":"string",
            "value":'RM',
            "length":2,
            "comment":"Provincia di nascita in formato ISO 3166-2"
        },
        "undefined_3":{
            "nome":"Stato di nascita",
            "type":"string",
            "value":'Italia'
        },
        "nato il 1":{
            "nome":"Data di nascita",
            "type":"date",
            "value":'17/03/1998',
            "format":"dd/mm/yyyy"
        },

        "residente in":{
            "nome":"Comune di residenza",
            "type":"string",
            "value":'Viterbo'
        }
        ,
        "pr2":{
            "nome":"Provincia di residenza",
            "type":"string",
            "value":'VT',
            "comment":"Provincia di nascita in formato ISO 3166-2"
        }
        ,
        "Stato":{
            "nome":"Stato di residenza",
            "type":"string",
            "value":'Italia',
            "comment":"Nome dello stato di residenza"
        },
        "undefined_4":{
            "nome":"Indirizzo di residenza",
            "type":"string",
            "value":'Via Sant Agostino',
            "comment":"Only street name without number"
        },
        "n":{
            "nome":"Numero civico",
            "type":"string",
            "value":'42'
        },
        "cap1":{
            "nome":"Codice Postale",
            "type":"string",
            "value":'01100',
            "format":"#####",
            "length":5
        },
        "elettronica":{
            "nome":"Indirizzo di posta elettronica",
            "type":"string",
            "value":'alessiogiovannini@finbotix.de'
            
        },
        "Telefono fisso":{
            "nome":"Telefono fisso",
            "type":"string",
            "value":'333 1234567',
            
        }

    },

    "dati_del_condomio":{
        "Amministratore Rappresentante legale etc":{
            "nome":"In Qualità di",
            "type":"string",
            "value":'Amministratore'
        },
        "undefined_5":{
            "nome":"Del conomio/ente/ONLUS/altro soggetto",
            "type":"string",
            "value":'Codice Condominio'
        },
        "CF2":{
            "nome":"Codice Fiscale/Partita IVA",
            "type":"string",
            "value":'GVNLSS88A01H501Z',
        },
        "undefined_6":{
            "nome":"Con sede in",
            "type":"string",
            "value":'Viterbo',
            "comment":"Comune di sede legale"
        },
        "pr2":{
            "nome":"Provincia di sede legale",
            "type":"string",
            "value":'VT',
            "comment":"Provincia di sede legale"
        },
        "indirizzo":{
            "nome":"Indirizzo sede legale",
            "type":"string",
            "value":'Via Santa Lucia 42',
            "comment":"Indirizzo di sede legale"
        },
        "undefined_7":{
            "nome":"PEC/Posta elettronica certificata",
            "type":"email",
            "value":'alessio@gmail.com'
        },
        "cap2":{
            "nome":"Codice Postale sede legale",
            "type":"string",
            "value":'01101'
        },
        "Telefono fisso  cellulare":{
            "nome":"Telefono sede legale",
            "type":"string",
            "value":'333 1234567',
            "comment":"Telefono sede legale"
        }


    }

,

      "dati_del_procuratore":{
        "Cognome":{
            "nome":"Cognome",
            "type":"string",
            "value":'Caliri'
        },
        "Nome":{
            "nome":"Nome",
            "type":"string",
            "value":'Manuel'
        }


    }
}


flattened = {
    inner_key: inner_value["value"]
    for outer in sample_data.values()
    for inner_key, inner_value in outer.items()
}

print(flattened)

bucket_name = 'moduli-edilizia'
object_key = 'Modello-CILA-Superbonus- editabile_unlocked.pdf'

template_file_content = get_file_from_bucket(bucket_name, object_key)

reader = PdfReader(BytesIO(template_file_content))
writer = PdfWriter()
writer.clone_reader_document_root(reader)


acroform = reader.trailer["/Root"].get("/AcroForm")
fields = acroform.get("/Fields", [])

print(fields)
def update_field_and_kids(field_obj, value):
    field_obj.update({
        NameObject("/V"): TextStringObject(value),
        NameObject("/DV"): TextStringObject(value)
    })

    for kid in field_obj.get("/Kids", []):
        kid_obj = kid.get_object()
        kid_obj.update({
            NameObject("/V"): TextStringObject(value),
            NameObject("/DV"): TextStringObject(value)
        })


# for field in fields:
#     field_obj = field.get_object()
#     field_name = field_obj.get("/T")

#     if field_name in flattened:
#         value = flattened[field_name]
#         if "/Kids" in field_obj:
#             update_field_and_kids(field_obj, value)
#         else:
#             # No kids: single widget
            
#             field_obj.update({
#                 NameObject("/V"): TextStringObject(value),
#                 NameObject("/DV"): TextStringObject(value)
#             })

writer.update_page_form_field_values(
    writer.pages[0],    
    flattened
)
writer.update_page_form_field_values(
    writer.pages[1],    
    flattened
)


with open(r"C:\Users\Alessio\Documents\Projects\architetto-template\template\airbnb-backend\playground\output-bucket.pdf", "wb") as f:
    writer.write(f)
    

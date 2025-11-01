import json
import os
import boto3



from datetime import datetime, timedelta
import secrets
ses_client = boto3.client('ses')
dynamodb = boto3.resource('dynamodb')


SECRET_KEY ="54353245345234534535tdfasdfadsfsdf2243252454t43adaf"
REFRESH_SECRET_KEY= "FSDNFJSANDFAJSDFURY34R5349856FDUNIDNSIFUHASFOIUSADFUIASYG!!!!\DF;DSF]S[GSG\DFG'D\FG]"
FRONTEND_BASE_URL = os.environ.get("FRONTEND_BASE_URL", "https://www.airbnb.finbotix.com")
JWT_EXPIRATION = int(os.environ.get('JWT_EXPIRATION', int(3600)))
ACCESS_TOKEN_EXPIRATION = int(os.environ.get('ACCESS_TOKEN_EXPIRATION',int(60*60*24*14)))



TABLE_NAME = "architetto-template-TemplatesTable-1KP4KGN0MDLSX"

table = dynamodb.Table(TABLE_NAME)


data = [
{
  "template_id": "Modello-CILA-Superbonus",
  "name": "Modello CILA Superbonus",
  "description": "Modello CILA Superbonus per la presentazione della pratica edilizia",
  "file_key": "Modello-CILA-Superbonus.pdf",
  "url": "https://moduli-edilizia.s3.us-east-1.amazonaws.com/Modello-CILA-Superbonus.pdf",
  "schema": [
    {
      "section": "Dati del Titolare",
      "order": 1,
      "fields": [
        {
          "id": "undefined",
          "nome": "Cognome e Nome",
          "type": "string",
          'comment':"Nome e cognome del titolare del documento",
          "value": None
        },
        {
          "id": "CF1",
          "nome": "Codice Fiscale",
          'comment':"Codice fiscale del titolare del documento",
          "type": "string",
          "value": None
        },
        {
          "id": "undefined_2",
          "nome": "Nato/a a",
          "type": "string",
          'comment':"Comune di nascita del titolare del documento",
          "value": None
        },
        {
          "id": "pr1",
          "nome": "Provincia di nascita",
          "type": "string",
          
          "value": None,
          "length": 2,
          "comment": "Provincia di nascita in formato ISO 3166-2"
        },
        {
          "id": "undefined_3",
          "nome": "Stato di nascita",
          "type": "string",
          'comment':"Stato di nascita del titolare del documento",
          "value": None
        },
        {
          "id": "nato il 1",
          "nome": "Data di nascita",
          "type": "date",
          'comment':"Data di nascita del titolare del documento",
          "value": None,
          "format": "dd/mm/yyyy"
        },
        {
          "id": "residente in",
          "nome": "Comune di residenza",
          "type": "string",
          'comment':"Comune di residenza del titolare del documento",
          "value": None
        },
        {
          "id": "pr2",
          "nome": "Provincia di residenza",
          "type": "string",
          'comment':"Provincia di residenza del titolare del documento",
          "length": 2,
          "value": None,
          "comment": "Provincia di nascita in formato ISO 3166-2"
        },
        {
          "id": "Stato",
          "nome": "Stato di residenza",
          "type": "string",
          'comment':"Stato di residenza del titolare del documento",
          "value": None,
          "comment": "Nome dello stato di residenza"
        },
        {
          "id": "undefined_4",
          "nome": "Indirizzo di residenza",
          "type": "string",
          'comment':"Indirizzo di residenza del titolare del documento",
          "value": None,
          "comment": "Only street name without number"
        },
        {
          "id": "n",
          "nome": "Numero civico",
          "type": "string",
          'comment':"Numero civico dell'indirizzo di residenza del titolare del documento",
          "value": None
        },
        {
          "id": "cap1",
          "nome": "Codice Postale",
          "type": "string",
          'comment':"Codice postale dell'indirizzo di residenza del titolare del documento",
          "value": None,
          "format": "#####",
          "length": 5
        },
        {
          "id": "elettronica",
          "nome": "Indirizzo di posta elettronica",
          "type": "string",
          'comment':"Indirizzo email del titolare del documento",
          "value": None
        },
        {
          "id": "Telefono fisso",
          "nome": "Telefono fisso",
          "type": "string",
          'comment':"Numero di telefono fisso del titolare del documento",
          "value": None
        }
      ]
    },
   
   
   
    {
      "section": "Dati del Condominio",
      "order": 2,
      "fields": [
        {
          "id": "Amministratore Rappresentante legale etc",
          "nome": "In Qualità di",
          "type": "string",
          'comment':"Ruolo del titolare del documento (es. Amministratore, Rappresentante legale, etc.)",
          "value": None
        },
        {
          "id": "undefined_5",
          "nome": "Del conomio/ente/ONLUS/altro soggetto",
          "type": "string",
          'comment':"Nome del condominio, ente, ONLUS o altro soggetto",
          "value": None
        },
        {
          "id": "CF2",
          "nome": "Codice Fiscale/Partita IVA",
          "type": "string",
          'comment':"Codice Fiscale o Partita IVA del condominio, ente, ONLUS o altro soggetto",
          "value": None
        },
        {
          "id": "undefined_6",
          'comment':"Comune di sede legale del condominio, ente, ONLUS o altro soggetto",
          "nome": "Con sede in",
          "type": "string",
          "value": None,
          "comment": "Comune di sede legale"
        },
        {
          "id": "pr2",
          "nome": "Provincia di sede legale",
          'comment':"Provincia di sede legale del condominio, ente, ONLUS o altro soggetto",
          "length": 2,
          "type": "string",
          "value": None,
          "comment": "Provincia di sede legale"
        },
        {
          "id": "indirizzo",
          "nome": "Indirizzo sede legale",
          'comment':"Indirizzo di sede legale del condominio, ente, ONLUS o altro soggetto",
          "type": "string",
          "value": None,
          "comment": "Indirizzo di sede legale"
        },
        {
          "id": "undefined_7",
          "nome": "PEC/Posta elettronica certificata",
          'comment':"Indirizzo PEC del condominio, ente, ONLUS o altro soggetto",
          "type": "email",
          "value": None
        },
        {
          "id": "cap2",
          "nome": "Codice Postale sede legale",
          "type": "string",
          'comment':"Codice postale della sede legale del condominio, ente, ONLUS o altro soggetto",
          "value": None
        },
        {
          "id": "Telefono fisso  cellulare",
          "nome": "Telefono sede legale",
          'comment':"Numero di telefono fisso o cellulare della sede legale del condominio, ente, ONLUS o altro soggetto",
          "type": "string",
          "value": None,
          "comment": "Telefono sede legale"
        }
      ]
    },
    
    
    
    {
      "section": "Dati del Procuratore",
      "order": 3,
      "fields": [
        {"id": "Cognome", "nome": "Cognome", "type": "string", "comment": "Cognome del procuratore", "value": None},
        {"id": "Nome", "nome": "Nome", "type": "string", "comment": "Nome del procuratore", "value": None},
        {"id": "CF3", "nome": "Codice Fiscale", "type": "string", "comment": "Codice fiscale del procuratore", "value": None},
        {"id": "Natoa a", "nome": "Comune di nascita", "type": "string", "comment": "Comune di nascita del procuratore", "value": None},
        {"id": "pr3", "nome": "Provincia di nascita", "type": "string",  "value": None, 'length': 2, "comment": "Provincia di nascita in formato ISO 3166-2"},
        {"id": "Stato_2", "nome": "Stato di nascita", "type": "string", "comment": "Stato di nascita del procuratore", "value": None},
        {"id": "nato il 2", "nome": "Data di nascita", "type": "date", "comment": "Data di nascita del procuratore", "format": "dd/mm/yyyy", "value": None},
        {"id": "residente in_2", "nome": "Comune di residenza", "type": "string", "comment": "Comune di residenza del procuratore", "value": None},
        {"id": "pr4", "nome": "Provincia di residenza", "type": "string",'length': 2, "comment": "Provincia di residenza del procuratore in formato ISO 3166-2", "value": None},
        {"id": "Stato_3", "nome": "Stato di residenza", "type": "string", "comment": "Stato di residenza del procuratore", "value": None},
        {"id": "indirizzo_2", "nome": "Indirizzo di residenza", "type": "string", "comment": "Indirizzo di residenza del procuratore senza numero civico", "value": None},
        {"id": "n_2", "nome": "Numero civico", "type": "string", "comment": "Numero civico del procuratore", "value": None},
        {"id": "cap3", "nome": "Codice Postale di  residenza", "type": "string", "comment": "Codice Postale di  residenza", "value": None},
        {"id": "PEC  posta elettronica", "nome": "PEC", "type": "string", "comment": "Indirizzo PEC del procuratore", "value": None},
         {"id": "Telefono fisso  cellulare_2", "nome": "Telefono fisso o cellulare", "type": "string", "comment": "Telefono fisso o cellulare", "value": None}

      ]
    },
    
     {
      "section": "Localizzazione dell'intervento",
      "order": 4,
      "fields": [
        {"id": "sito in via piazza ecc", "nome": "Via/Piazza", "type": "string", "comment": "Indirizzo dell'immobile", "value": None},
        {"id": "n_3", "nome": "Numero civico", "type": "string", "comment": "Numero civico dell'immobile", "value": None},
        {"id": "scala", "nome": "Scala", "type": "string", "comment": "Scala", "value": None},
        {"id": "piano", "nome": "Piano", "type": "string", "comment": "Piano", "value": None},
        {"id": "interno", "nome": "Interno", "type": "string", "comment": "Numero interno", "value": None},
        {"id": "cap3", "nome": "CAP", "type": "string", "length": 5, "comment": "Codice postale", "value": None},
        {"id": "foglio n", "nome": "Foglio catastale", "type": "string", "comment": "Foglio catastale", "value": None},
        {"id": "map", "nome": "Mappale", "type": "string", "comment": "Numero mappale (particella)", "value": None},
        {"id": "se presenti sub", "nome": "Subalterno", "type": "string", "comment": "Numero subalterno", "value": None},
        {"id": "sez", "nome": "Sezione", "type": "string", "comment": "Sezione catastale", "value": None},
        {"id": "sez urb", "nome": "Sezione urbana", "type": "string", "comment": "Sezione urbana", "value": None},
        {"id": "destinazione duso", "nome": "Destinazione d'uso", "type": "string", "comment": "Es. residenziale, commerciale", "value": None}
      ]
    }
    
  ]
}

,
{
  "template_id": "Permesso di costruire",
  "name": "Permesso di costruire",
  "description": "Modello per la richiesta di permesso di costruire",
  "file_key": "Permesso di Costruire.pdf",
  "url": "https://moduli-edilizia.s3.us-east-1.amazonaws.com/Permesso+di+Costruire.pdf",
  "schema": [
    {
      "section": "Dati del Titolare",
      "order": 1,
      "fields": [
        {
          "id": "Nome e Cognome del Titolare",
          "type": "text",
          "nome": "Nome e Cognome del Titolare",
          "comment": "Name and Surname of the Holder"
        },
        {
          "id": "Codice Fiscale del Titolare",
          "type": "text",
          "nome": "Codice Fiscale del Titolare",
          "comment": "Codice fiscale del Titolare"
        },
        {
          "id": "Luogo di nascita",
          "type": "text",
          "nome": "Luogo di nascita",
          "comment": "luogo di nascita del Titolare"
        },
        {
          "id": "Prov_1",
          "type": "text",
          "nome": "Provincia di nascita",
          "comment": "provincia di nascita del Titolare"
        },
        {
          "id": "Stato_1",
          "type": "text",
          "nome": "Stato_1",
          "comment": "stato di nascita del Titolare"
        },
        {
          "id": "Data di nascita",
          "type": "text",
          "nome": "Formato ggmmaaaa",
          "comment": "Data di nascita del Titolare"
        },
        {
          "id": "Luogo di residenza",
          "type": "text",
          "nome": "Luogo di residenza",
          "comment": "Comune di residenza del Titolare"
        },
        {
          "id": "Prov_2",
          "type": "text",
          "nome": "Provincia di residenza",
          "comment": "Provincia di residenza del titolare in formato ISO 3166-2"
        },
        {
          "id": "Stato_2",
          "type": "text",
          "nome": "Stato_2",
          "comment": "stato di nascita del Titolare"
        },

        {
          "id": "Indirizzo del Titolare",
          "type": "text",
          "nome": "Indirizzo del Titolare",
          "comment": "Indirizzo di residenza del Titolare senza numero civico"
        },
        {
          "id": "Numero civico",
          "type": "text",
          "nome": "Numero civico",
          "comment": "Numero civico dell'indirizzo di residenza del Titolare"
        },
        {
          "id": "CAP",
          "type": "text",
          "nome": "CAP",
          "comment": "Codice postale dell'indirizzo di residenza del Titolare",
          "length": 5
        },
        {
          "id": "Posta Elettronica",
          "type": "text",
          "nome": "PEC/Posta Elettronica",
          "comment": "Indirizzo di posta elettronica del Titolare"
        },

        {
          "id": "Telefono fisso/cellulare",
          "type": "text",
          "nome": "Telefono fisso/cellulare",
          "comment": "Numero di telefono fisso o cellulare del Titolare"
        }
      ]
    },
    {
      "section": "Dati della ditta/azienda",
      "order": 2,
      "fields": [
        {
          "id": "Mansione",
          "type": "text",
          "nome": "Specificare la mansione all'interno della ditta/azienda",
          "comment": "Mansione del Titolare all'interno della ditta/azienda"
        },
        {
          "id": "Nome ditta/azienda",
          "type": "text",
          "nome": "Nome ditta/azienda",
          "comment": "Nome della ditta o azienda"
        },
        {
          "id": "IVA della ditta/azienda",
          "type": "text",
          "nome": "C.F./P.IVA della ditta/azienda",
          "comment": "Codice Fiscale o Partita IVA della ditta o azienda"
        },
        {
          "id": "CCIAA",
          "type": "text",
          "nome": "specificare il luogo della C.C.I.A.A. cui la ditta/azienda \u00e8 iscritta",
          "comment": "Camera di Commercio, Industria, Artigianato e Agricoltura (CCIAA) della ditta/azienda"
        },
        {
          "id": "Prov_3",
          "type": "text",
          "nome": "",
          "comment": "Provincia della CCIAA"
        },
        {
          "id": "Numero",
          "type": "text",
          "nome": "",
          "comment": "Numero di iscrizione alla CCIAA della ditta/azienda"
        },
        {
          "id": "Sede ditta/azienda",
          "type": "text",
          "nome": "Sede ditta/azienda",
          "comment": "Sede legale della ditta o azienda"
        },

        {
          "id": "Prov_4",
          "type": "text",
          "nome": "",
          "comment": "Provincia della sede legale della ditta/azienda"
        },

        {
          "id": "Indirizzo ditta/azienda",
          "type": "text",
          "nome": "Indirizzo ditta/azienda",
          "comment": "Indirizzo della sede legale della ditta o azienda senza numero civico"
        },

        {
          "id": "Pec/Posta Elettronica ditta",
          "type": "text",
          "nome": "Pec/Posta Elettronica ditta",
          "comment": "Indirizzo di posta elettronica certificata (PEC) della ditta o azienda"
        },
        {
          "id": "Telefono fisso/cellulare ditta",
          "type": "text",
          "nome": "Telefono fisso/cellulare ditta",
          "comment": "Numero di telefono fisso o cellulare della ditta o azienda"
        },
        {
          "id": "CAP_ditta",
          "type": "text",
          "nome": "CAP",
          "comment": "Codice postale della sede legale della ditta o azienda",
          "length": 5
        }
      ]
    },

    {
      "section": "Dati dell'Immobile",
      "order": 3,
      "fields": [
        {
          "id": "Ubicazione immobile",
          "type": "text",
          "nome": "",
          "comment": "Ubicazione dell'immobile oggetto della pratica edilizia"
        },

        {
          "id": "n_5",
          "type": "text",
          "nome": "numero civico",
          "comment": "Numero civico dell'immobile"
        },
        {
          "id": "scala",
          "type": "text",
          "nome": "scala",
          "comment": "Scala dell'immobile, se presente"
        },
        {
          "id": "piano",
          "type": "text",
          "nome": "piano",
          "comment": "Piano dell'immobile, se presente"
        },
        {
          "id": "interno",
          "type": "text",
          "nome": "interno",
          "comment": "Interno dell'immobile, se presente"
        },

        {
          "id": "CAP_immobile",
          "type": "text",
          "nome": "CAP",
          "comment": "Codice postale dell'immobile",
          "length": 5
        },
        {
          "id": "numero foglio",
          "type": "text",
          "nome": "numero foglio",
          "comment": "Numero del foglio catastale dell'immobile"
        },
        {
          "id": "mappa",
          "type": "text",
          "nome": "mappa",
          "comment": "Mappa catastale dell'immobile"
        },
        {
          "id": "sub",
          "type": "text",
          "nome": "sub",
          "comment": "Subalterno catastale dell'immobile"
        },

        {
          "id": "sezione",
          "type": "text",
          "nome": "sezione",
          "comment": "Sezione catastale dell'immobile"
        },
        {
          "id": "sezione urbana",
          "type": "text",
          "nome": "sezione urbana",
          "comment": "Sezione urbana dell'immobile"
        },

        {
          "id": "Destinazione d'uso",
          "type": "text",
          "nome": "Destinazione d'uso",
          "comment": "Destinazione d'uso dell'immobile"
        },
        {
          "id": "Check Box_17",
          "type": "checkox",
          "nome": "Fabbricati",
          "comment": "True for buildings"
        },
        {
          "id": "Check Box_18",
          "type": "checkox",
          "nome": "Terreni",
          "comment": "True for land"
        }
      ]
    }
  ]
}

]


for item in data:
    try:
        response = table.put_item(
            Item=item
        )
        print(f"Item {item['template_id']} added successfully.")
    except Exception as e:
        print(f"Error adding item {item['template_id']}: {e}")


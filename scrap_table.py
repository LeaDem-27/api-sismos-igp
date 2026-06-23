import requests
from bs4 import BeautifulSoup
import boto3
import uuid
import json

def lambda_handler(event, context):
    # URL de sismos reportados del IGP
    url = "https://ultimosismo.igp.gob.pe/api/ultimo-sismo/sismos-reportados"
    
    headers = {
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=20)
        
        if response.status_code != 200:
            return {
                'statusCode': response.status_code,
                'body': f'Error al acceder a la API del IGP: {response.status_code}'
            }
        
        data = response.json()
        
        # Tomar solo los 10 últimos sismos
        sismos = data[:10] if isinstance(data, list) else []
        
        # Guardar en DynamoDB
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table('TablaSismosIGP')
        
        # Limpiar tabla antes de insertar
        scan = table.scan()
        with table.batch_writer() as batch:
            for each in scan['Items']:
                batch.delete_item(Key={'id': each['id']})
        
        # Insertar los 10 sismos
        for i, sismo in enumerate(sismos):
            item = {
                'id': str(uuid.uuid4()),
                'numero': i + 1,
                'fecha_hora': str(sismo.get('fecha_local', '')),
                'magnitud': str(sismo.get('magnitud', '')),
                'profundidad': str(sismo.get('profundidad', '')),
                'latitud': str(sismo.get('latitud', '')),
                'longitud': str(sismo.get('longitud', '')),
                'referencia': str(sismo.get('referencia', '')),
                'distrito': str(sismo.get('distrito', '')),
                'provincia': str(sismo.get('provincia', '')),
                'departamento': str(sismo.get('departamento', ''))
            }
            table.put_item(Item=item)
        
        return {
            'statusCode': 200,
            'body': sismos
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': f'Error: {str(e)}'
        }
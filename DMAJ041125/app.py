from flask import Flask, render_template, request, redirect, url_for, flash, session
import requests
import os
import json

app = Flask(__name__)
app.secret_key = '25092009'

# Configuración de la API Spoonacular
SPOONACULAR_API_KEY = "96ac465c7c454e4f942fd9f70ad78af2"  # Reemplaza con tu API Key
SPOONACULAR_BASE_URL = "https://api.spoonacular.com"

@app.route('/')
def index():
    return render_template('Base.html')

@app.route('/calculadora', methods=['GET', 'POST'])
def calculadora():
    if request.method == 'POST':
        # Cálculo de TMB (Mifflin-St Jeor Equation)
        peso = float(request.form.get('peso'))
        altura = float(request.form.get('altura'))
        edad = int(request.form.get('edad'))
        genero = request.form.get('genero')
        
        if genero == 'hombre':
            tmb = 10 * peso + 6.25 * altura - 5 * edad + 5
        else:
            tmb = 10 * peso + 6.25 * altura - 5 * edad - 161
        
        return render_template('resultado.html', tmb=round(tmb))
    
    return render_template('calculadora.html')

@app.route('/registro')
def registro():
    return render_template('registro.html')

@app.route('/sesion')
def sesion():
    return render_template('sesion.html') 

@app.route('/politicas de seguridad')
def politicas():
    return render_template('politicas.html')

# Análisis nutricional de ingredientes
@app.route('/analisis_nutricional', methods=['GET', 'POST'])
def analisis_nutricional():
    if request.method == 'POST':
        ingredientes = request.form.get('ingredientes')
        
        if not ingredientes:
            flash('Por favor, ingresa algunos ingredientes', 'error')
            return render_template('analisis_nutricional.html')
        
        # Llamar a la API de Spoonacular para análisis de ingredientes
        url = f"{SPOONACULAR_BASE_URL}/recipes/parseIngredients"
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'includeNutrition': True
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        data = {
            'ingredientList': ingredientes,
            'servings': 1
        }
        
        try:
            response = requests.post(url, params=params, headers=headers, data=data)
            
            if response.status_code == 200:
                datos_nutricionales = response.json()
                return render_template('analisis_nutricional.html', 
                                     datos=datos_nutricionales,
                                     ingredientes=ingredientes)
            else:
                flash('Error al analizar los ingredientes. Verifica el formato.', 'error')
                print(f"Error API: {response.status_code} - {response.text}")
                
        except Exception as e:
            flash(f'Error de conexión: {str(e)}', 'error')
    
    return render_template('analisis_nutricional.html')

# Buscar recetas por ingredientes
@app.route('/buscar_recetas', methods=['GET', 'POST'])
def buscar_recetas():
    if request.method == 'POST':
        ingredientes = request.form.get('ingredientes_recetas')
        tipo_dieta = request.form.get('dieta', '')
        tipo_comida = request.form.get('tipo_comida', '')
        
        if not ingredientes:
            flash('Por favor, ingresa algunos ingredientes', 'error')
            return render_template('buscar_recetas.html')
        
        # Llamar a la API de Spoonacular para buscar recetas
        url = f"{SPOONACULAR_BASE_URL}/recipes/findByIngredients"
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'ingredients': ingredientes,
            'number': 12,
            'ranking': 2,  # Maximizar ingredientes usados
            'ignorePantry': True
        }
        
        if tipo_dieta:
            params['diet'] = tipo_dieta
        
        try:
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                recetas = response.json()
                
                # Obtener información detallada de cada receta
                recetas_detalladas = []
                for receta in recetas[:6]:  # Limitar a 6 recetas para no exceder límites
                    detalle_url = f"{SPOONACULAR_BASE_URL}/recipes/{receta['id']}/information"
                    detalle_params = {
                        'apiKey': SPOONACULAR_API_KEY,
                        'includeNutrition': True
                    }
                    detalle_response = requests.get(detalle_url, params=detalle_params)
                    if detalle_response.status_code == 200:
                        receta_detalle = detalle_response.json()
                        recetas_detalladas.append(receta_detalle)
                
                return render_template('buscar_recetas.html', 
                                     recetas=recetas_detalladas,
                                     ingredientes=ingredientes)
            else:
                flash('Error al buscar recetas', 'error')
                print(f"Error API: {response.status_code} - {response.text}")
                
        except Exception as e:
            flash(f'Error de conexión: {str(e)}', 'error')
    
    return render_template('buscar_recetas.html')

# Recomendar recetas basadas en ingredientes
@app.route('/recomendar_recetas', methods=['GET', 'POST'])
def recomendar_recetas():
    if request.method == 'POST':
        ingredientes_disponibles = request.form.get('ingredientes_disponibles')
        
        if not ingredientes_disponibles:
            flash('Por favor, ingresa los ingredientes que tienes', 'error')
            return render_template('recomendar_recetas.html')
        
        # Buscar recetas por ingredientes
        url = f"{SPOONACULAR_BASE_URL}/recipes/findByIngredients"
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'ingredients': ingredientes_disponibles,
            'number': 9,
            'ranking': 1,  # Minimizar ingredientes faltantes
            'ignorePantry': True
        }
        
        try:
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                recetas = response.json()
                
                # Obtener información nutricional de cada receta
                recetas_completas = []
                for receta in recetas:
                    info_url = f"{SPOONACULAR_BASE_URL}/recipes/{receta['id']}/information"
                    info_params = {
                        'apiKey': SPOONACULAR_API_KEY,
                        'includeNutrition': True
                    }
                    info_response = requests.get(info_url, params=info_params)
                    if info_response.status_code == 200:
                        receta_completa = info_response.json()
                        recetas_completas.append(receta_completa)
                
                return render_template('recomendar_recetas.html', 
                                     recetas=recetas_completas,
                                     ingredientes=ingredientes_disponibles)
            else:
                flash('Error al buscar recetas recomendadas', 'error')
                
        except Exception as e:
            flash(f'Error de conexión: {str(e)}', 'error')
    
    return render_template('recomendar_recetas.html')

# Búsqueda avanzada de recetas
@app.route('/busqueda_avanzada', methods=['GET', 'POST'])
def busqueda_avanzada():
    if request.method == 'POST':
        query = request.form.get('query', '')
        dieta = request.form.get('dieta', '')
        intolerancias = request.form.get('intolerancias', '')
        tipo_comida = request.form.get('tipo_comida', '')
        max_preparacion = request.form.get('max_preparacion', '')
        
        # Llamar a la API de Spoonacular para búsqueda compleja
        url = f"{SPOONACULAR_BASE_URL}/recipes/complexSearch"
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'query': query,
            'number': 12,
            'addRecipeInformation': True,
            'fillIngredients': True
        }
        
        if dieta:
            params['diet'] = dieta
        if intolerancias:
            params['intolerances'] = intolerancias
        if tipo_comida:
            params['type'] = tipo_comida
        if max_preparacion:
            params['maxReadyTime'] = max_preparacion
        
        try:
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                datos = response.json()
                recetas = datos.get('results', [])
                return render_template('busqueda_avanzada.html', 
                                     recetas=recetas,
                                     query=query)
            else:
                flash('Error en la búsqueda avanzada', 'error')
                
        except Exception as e:
            flash(f'Error de conexión: {str(e)}', 'error')
    
    return render_template('busqueda_avanzada.html')

# Información de un alimento específico
@app.route('/info_alimento', methods=['GET', 'POST'])
def info_alimento():
    if request.method == 'POST':
        alimento = request.form.get('alimento')
        
        if not alimento:
            flash('Por favor, ingresa un alimento', 'error')
            return render_template('info_alimento.html')
        
        # Buscar información del alimento
        url = f"{SPOONACULAR_BASE_URL}/food/ingredients/search"
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'query': alimento,
            'number': 5
        }
        
        try:
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                datos = response.json()
                alimentos = datos.get('results', [])
                return render_template('info_alimento.html', 
                                     alimentos=alimentos,
                                     alimento_buscado=alimento)
            else:
                flash('Error al buscar información del alimento', 'error')
                
        except Exception as e:
            flash(f'Error de conexión: {str(e)}', 'error')
    
    return render_template('info_alimento.html')

if __name__ == '__main__':
    app.run(debug=True)
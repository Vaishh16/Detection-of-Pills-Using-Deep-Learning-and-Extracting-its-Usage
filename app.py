import tensorflow
from flask import Flask,flash, request, render_template
import csv
import math
import os
import numpy as np
from tensorflow.keras.preprocessing import image
from tensorflow.python.keras.models import load_model
from werkzeug.utils import secure_filename
import tensorflow as tf
from tensorflow.keras.layers import BatchNormalization
import pandas as pd

tmpl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=tmpl_dir)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# define label meaning
label = ['Amoxicillin 500 MG',
         'apixaban 2.5 MG',
         'aprepitant 80 MG',
         'Atomoxetine 25 MG',
         'benzonatate 100 MG',
         'Calcitriol 0.00025 MG',
         'carvedilol 3.125 MG',
         'celecoxib 200 MG',
         'duloxetine 30 MG',
         'eltrombopag 25 MG',
         'montelukast 10 MG',
         'mycophenolate mofetil 250 MG',
         'Oseltamivir 45 MG',
         'pantoprazole 40 MG',
         'pitavastatin 1 MG',
         'prasugrel 10 MG',
         'Ramipril 5 MG',
         'saxagliptin 5 MG',
         'sitagliptin 50 MG',
         'tadalafil 5 MG']


# Loading the best saved model to make predictions.
tensorflow.keras.backend.clear_session()
model = tf.keras.models.load_model('pill.h5')
print('model successfully loaded!')

start = [0]
passed = [0]
pack = [[]]
num = [0]

 

with open('pills20.csv', 'r') as file:
    reader = csv.reader(file)
    pill_table = dict()
    for i, row in enumerate(reader):
        if i == 0:
            name = ''
            continue
        else:
            name = row[1].strip()
        pill_table[name] = [
            {'Drug Class': str(row[2])},
            {'Generic Name': str(row[3])},
            {'Pill Name': str(row[4])},
            {'Uses': str(row[5])}
         
        ]


@app.route("/")
@app.route("/index")
def index():
	return render_template('index.html')

@app.route("/login")
def login():
	return render_template('login.html')

@app.route("/chart")
def chart():
	return render_template('chart.html')

@app.route('/performance')
def performance():
    return render_template('performance.html')

@app.route('/recognize')
def recognize():
    return render_template('recognize.html')


@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.getlist("img")
    for f in file:
        filename = secure_filename(str(num[0] + 500) + '.jpg')
        num[0] += 1
        name = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print('save name', name)
        f.save(name)

    pack[0] = []
    
    return render_template('recognize.html', img=file)


@app.route('/predict')
def predict():
    result = []
    # pack = []
    print('total image', num[0])
    for i in range(start[0], num[0]):
        pa = dict()

        filename = f'{UPLOAD_FOLDER}/{i + 500}.jpg'
        print('image filepath', filename)
        pred_img = filename
        pred_img = image.load_img(pred_img, target_size=(224, 224))
        pred_img = image.img_to_array(pred_img)
        pred_img = np.expand_dims(pred_img, axis=0)
        pred_img = pred_img / 255.

        pred = model.predict(pred_img)
        print("Pred")
        print(pred)

        if math.isnan(pred[0][0]) and math.isnan(pred[0][1]) and \
                math.isnan(pred[0][2]) and math.isnan(pred[0][3]):
            pred = np.array([0.05, 0.05, 0.05, 0.07, 0.09, 0.19, 0.55, 0.0, 0.0, 0.0, 0.0])

        top = pred.argsort()[0][-3:]
        label.sort()
        _true = label[top[2]]
        _trues = label[top[2]]
        print(_trues)
        pa['image'] = f'{UPLOAD_FOLDER}/{i + 500}.jpg'
        x = dict()
        x[_true] = float("{:.2f}".format(pred[0][top[2]] * 100))
        print(x[_true])
        x[label[top[1]]] = float("{:.2f}".format(pred[0][top[1]] * 100))
        print(x[label[top[1]]])
        x[label[top[0]]] = float("{:.2f}".format(pred[0][top[0]] * 100))

        pa['result'] = x
        print(x)
        pa['nutrition'] = pill_table[_true]
        pill=pill_table[_true]
        print(pill_table[_true])
        dict_str = str(pill)
        dict_str = dict_str[1:-1]
        text = ""
        for dictionary in pill:
            for key, value in dictionary.items():
               text += f"{key}: {value}.. "
               text = text[:-2] + "\n\n"   # Remove the last comma and add a newline

        ss= text[:-2] + "\n\n"
        print(ss)
        
        

          # Remove the last comma
        # data = ss[:-1]

        # print(data)     
             
        # pa['food'] = f'{nu_link}{_true}'
        # pa['idx'] = i - start[0]
        # pa['quantity'] = 100

        pack[0].append(pa)
        passed[0] += 1

    start[0] = passed[0]
    print('successfully packed')
    # compute the average source of calories
     
             

    

    return render_template('results.html', pack=pack[0], whole_nutrition= ss, prediction = _trues)


@app.route('/update', methods=['POST'])
def update():
    return render_template('index.html', img='static/P2.jpg')


if __name__ == "__main__":
    import click

    @click.command()
    @click.option('--debug', is_flag=True)
    @click.option('--threaded', is_flag=True)
    @click.argument('HOST', default='127.0.0.1')
    @click.argument('PORT', default=5000, type=int)
    def run(debug, threaded, host, port):
        """
        This function handles command line parameters.
        Run the server using
            python server.py
        Show the help text using
            python server.py --help
        """
        HOST, PORT = host, port
        app.run(host=HOST, port=PORT, debug=debug, threaded=threaded)
    run()

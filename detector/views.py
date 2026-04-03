import json

import pandas as pd
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

from .forms import MessageForm

dataset = pd.read_csv(r'F:\Spambot\#2\emails.csv')

vectroizer = CountVectorizer()
X = vectroizer.fit_transform(dataset['text'])

X_train, X_test, y_train, y_test = train_test_split(X, dataset['spam'], test_size=0.2)

model = MultinomialNB()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)


def predictMessage(message):
    messageVector = vectroizer.transform([message])
    prediction = model.predict(messageVector)
    return 'spam' if prediction[0] == 1 else 'Ham'


def home(request):
    result = None
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            result = predictMessage(message=text)
    else:
        form = MessageForm()

    return render(request, 'home.html', {'form': form, 'result': result})


@require_http_methods(['POST'])
def analyze_text_api(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'error': 'Invalid JSON payload.'}, status=400)

    text = str(payload.get('text', '')).strip()
    if not text:
        return JsonResponse({'error': 'Text is required.'}, status=400)

    prediction = predictMessage(text)

    if prediction == 'spam':
        score = 95
        flags = [
            {
                'severity': 'danger',
                'text': 'ML model classified this message as likely spam.',
            },
            {
                'severity': 'warn',
                'text': 'High threat signal raised by the trained model.',
            },
        ]
    else:
        score = 5
        flags = [
            {
                'severity': 'safe',
                'text': 'ML model found low spam likelihood for this message.',
            },
        ]

    return JsonResponse({'score': score, 'flags': flags, 'prediction': prediction})

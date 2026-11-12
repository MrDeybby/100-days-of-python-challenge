import json

from app import app

client = app.test_client()

response_index = client.get('/')
print('INDEX', response_index.status_code)

response_contact = client.post(
    '/contact',
    data={
        'name': 'Ana',
        'email': 'ana@test.com',
        'message': 'Me gusta mucho el proyecto.'
    },
    follow_redirects=True
)
print('CONTACT', response_contact.status_code)

with open('data/feedback.json', 'r', encoding='utf-8') as file:
    feedback = json.load(file)

print('FEEDBACK_LEN', len(feedback))
print('LAST_NAME', feedback[-1]['name'])
